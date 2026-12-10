"""Local, loopback-only language-model provider abstraction.

No hosted AI service is ever called. Providers are probed in order:
Ollama -> llama.cpp (OpenAI-compatible) -> deterministic fallback.
"""

from __future__ import annotations

import json
import logging
import re
import threading
import time
import urllib.error
import urllib.request
from dataclasses import dataclass

from app.assistant.settings import assistant_settings

logger = logging.getLogger("opportunity.assistant.llm")

_HEALTH_TTL_S = 30.0
_BREAKER_FAILURE_THRESHOLD = 3
_BREAKER_COOLDOWN_S = 60.0


@dataclass
class LLMResult:
    text: str
    provider: str
    model: str
    fallback: bool
    error: str | None = None
    latency_ms: int | None = None


class _HealthCache:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._checked_at = 0.0
        self._provider: str | None = None
        self._model_available = False
        self._detail: str | None = None
        self._failures = 0
        self._open_until = 0.0

    def should_skip(self) -> bool:
        with self._lock:
            return time.monotonic() < self._open_until

    def record_failure(self) -> None:
        with self._lock:
            self._failures += 1
            if self._failures >= _BREAKER_FAILURE_THRESHOLD:
                self._open_until = time.monotonic() + _BREAKER_COOLDOWN_S
                self._failures = 0

    def record_success(self) -> None:
        with self._lock:
            self._failures = 0
            self._open_until = 0.0

    def get(self) -> tuple[str | None, bool, str | None]:
        with self._lock:
            return self._provider, self._model_available, self._detail

    def set(self, provider: str | None, available: bool, detail: str | None) -> None:
        with self._lock:
            self._checked_at = time.monotonic()
            self._provider = provider
            self._model_available = available
            self._detail = detail

    def stale(self) -> bool:
        with self._lock:
            return (time.monotonic() - self._checked_at) > _HEALTH_TTL_S


_health = _HealthCache()


def _http_json(url: str, payload: dict | None = None, timeout: float | None = None) -> dict:
    timeout = timeout or assistant_settings.REQUEST_TIMEOUT_S
    data = None
    headers = {"Accept": "application/json"}
    method = "GET"
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
        method = "POST"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 - loopback validated
        body = resp.read().decode("utf-8", errors="replace")
    if not body.strip():
        return {}
    return json.loads(body)


def _model_matches(configured: str, available: str) -> bool:
    cfg = (configured or "").strip().lower()
    name = (available or "").strip().lower()
    if not cfg or not name:
        return False
    return name == cfg or name.startswith(cfg) or cfg in name or name.split(":")[0] == cfg.split(":")[0]


def _probe_ollama() -> tuple[bool, str | None]:
    try:
        data = _http_json(f"{assistant_settings.model_base_url}/api/tags", timeout=3.0)
    except Exception as exc:  # pragma: no cover - depends on host
        return False, f"Ollama unreachable: {type(exc).__name__}"
    models = [m.get("name", "") for m in (data.get("models") or []) if isinstance(m, dict)]
    if any(_model_matches(assistant_settings.MODEL_NAME, m) for m in models):
        return True, None
    return False, f"Ollama reachable but model '{assistant_settings.MODEL_NAME}' is not pulled"


def _probe_llamacpp() -> tuple[bool, str | None]:
    base = assistant_settings.model_base_url
    try:
        data = _http_json(f"{base}/v1/models", timeout=3.0)
    except Exception as exc:  # pragma: no cover - depends on host
        return False, f"llama.cpp unreachable: {type(exc).__name__}"
    models = data.get("data") or []
    return (len(models) > 0), None if models else "llama.cpp reachable but no model loaded"


def refresh_health(force: bool = False) -> tuple[str | None, bool, str | None]:
    """Probe local providers and cache the result."""
    if not force and not _health.stale():
        return _health.get()

    try:
        assistant_settings.validate_model_url()
    except ValueError as exc:
        _health.set(None, False, str(exc))
        return _health.get()
    provider_pref = (assistant_settings.MODEL_PROVIDER or "auto").strip().lower()
    if provider_pref == "deterministic":
        _health.set("deterministic", False, "Deterministic mode selected")
        return _health.get()

    if provider_pref in ("auto", "ollama"):
        ok, detail = _probe_ollama()
        if ok:
            _health.set("ollama", True, None)
            return _health.get()
        if provider_pref == "ollama":
            _health.set("ollama", False, detail)
            return _health.get()

    if provider_pref in ("auto", "llamacpp"):
        ok, detail = _probe_llamacpp()
        if ok:
            _health.set("llamacpp", True, None)
            return _health.get()
        if provider_pref == "llamacpp":
            _health.set("llamacpp", False, detail)
            return _health.get()

    _health.set(None, False, "No local model runtime detected")
    return _health.get()


def status() -> dict:
    provider, available, detail = refresh_health()
    return {
        "provider": provider or "deterministic",
        "model": assistant_settings.MODEL_NAME,
        "model_available": bool(available),
        "fallback_active": not bool(available),
        "detail": detail,
        "base_url": assistant_settings.model_base_url,
        "loopback": assistant_settings.is_loopback_model_url(),
    }


def _generate_ollama(system: str, prompt: str) -> str:
    payload = {
        "model": assistant_settings.MODEL_NAME,
        "prompt": prompt,
        "system": system,
        "stream": False,
        "options": {
            "temperature": assistant_settings.TEMPERATURE,
            "num_predict": assistant_settings.MAX_OUTPUT_TOKENS,
        },
    }
    data = _http_json(f"{assistant_settings.model_base_url}/api/generate", payload)
    return str(data.get("response") or "").strip()


def _generate_llamacpp(system: str, prompt: str) -> str:
    payload = {
        "model": assistant_settings.MODEL_NAME,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
        "temperature": assistant_settings.TEMPERATURE,
        "max_tokens": assistant_settings.MAX_OUTPUT_TOKENS,
        "stream": False,
    }
    data = _http_json(f"{assistant_settings.model_base_url}/v1/chat/completions", payload)
    choices = data.get("choices") or []
    if not choices:
        return ""
    return str((choices[0].get("message") or {}).get("content") or "").strip()


def generate(system: str, prompt: str) -> LLMResult:
    """Generate text locally. Returns a fallback result when no model is available."""
    if not assistant_settings.ENABLED:
        return LLMResult(text="", provider="disabled", model=assistant_settings.MODEL_NAME, fallback=True,
                         error="Assistant disabled")

    if _health.should_skip():
        return LLMResult(text="", provider="circuit_open", model=assistant_settings.MODEL_NAME, fallback=True,
                         error="Local model temporarily unavailable")

    provider, available, detail = refresh_health()
    if not available or provider not in ("ollama", "llamacpp"):
        return LLMResult(text="", provider="deterministic", model=assistant_settings.MODEL_NAME, fallback=True,
                         error=detail)

    started = time.monotonic()
    try:
        if provider == "ollama":
            text = _generate_ollama(system, prompt)
        else:
            text = _generate_llamacpp(system, prompt)
        latency = int((time.monotonic() - started) * 1000)
        if not text:
            _health.record_failure()
            return LLMResult(text="", provider=provider, model=assistant_settings.MODEL_NAME, fallback=True,
                             error="Empty model response", latency_ms=latency)
        _health.record_success()
        return LLMResult(text=text, provider=provider, model=assistant_settings.MODEL_NAME, fallback=False,
                         latency_ms=latency)
    except Exception as exc:  # pragma: no cover - depends on host
        _health.record_failure()
        logger.warning("Local model generation failed: %s", type(exc).__name__)
        return LLMResult(text="", provider=provider, model=assistant_settings.MODEL_NAME, fallback=True,
                         error=f"Model call failed ({type(exc).__name__})")


def sanitize_model_output(text: str) -> str:
    """Basic output hygiene: strip control characters and bound length."""
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text or "")
    return cleaned.strip()
