"""Local Open-Source AI Inference & Embedding Client (Ollama / OpenAI-Compat Loopback Only).

Guarantees:
- Zero calls to paid external LLM APIs (enforces loopback URLs 127.0.0.1 / localhost / ::1).
- Extends BaseAIClient for structured Pydantic generation with JSON extraction repair.
- Includes circuit breaker & probe_health() so offline / overloaded local models degrade
  cleanly to deterministic orchestration without crashing OpportunityAI.
"""

from __future__ import annotations

import json
import logging
import math
import re
import time
from dataclasses import dataclass, field
from typing import Any, Type, TypeVar
from urllib.parse import urlsplit

import httpx
from pydantic import BaseModel, ValidationError

from app.ai.base import AIServiceError, AIValidationError, BaseAIClient
from app.config import settings

logger = logging.getLogger("opportunity.ai.local")

T = TypeVar("T", bound=BaseModel)

_LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})
_JSON_BLOCK_RE = re.compile(r"```(?:json)?\s*([\s\S]*?)```", re.IGNORECASE)


def validate_loopback_url(url: str) -> str:
    """Rejects non-loopback local AI URLs so no user/student data leaves the host."""
    cleaned = (url or "").strip().rstrip("/")
    parsed = urlsplit(cleaned)
    host = (parsed.hostname or "").lower()
    if parsed.scheme not in ("http", "https") or host not in _LOOPBACK_HOSTS:
        raise AIServiceError(
            "Local AI endpoint rejected: host must be loopback (127.0.0.1, localhost, or ::1)."
        )
    return cleaned


def _extract_json_payload(raw_text: str) -> Any:
    text = (raw_text or "").strip()
    if not text:
        raise ValueError("Empty model response")
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    match = _JSON_BLOCK_RE.search(text)
    if match:
        candidate = match.group(1).strip()
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            pass
    first = text.find("{")
    last = text.rfind("}")
    if first != -1 and last > first:
        return json.loads(text[first : last + 1])
    raise ValueError("No valid JSON object found in model output")


@dataclass
class LocalRuntimeStatus:
    enabled: bool
    provider: str
    base_url: str
    reachable: bool
    active_model: str
    fallback_model: str
    embedding_model: str
    models_installed: list[str] = field(default_factory=list)
    embedding_available: bool = False
    degraded_mode: bool = True
    circuit_open: bool = False
    latency_ms: float | None = None
    reason: str = ""


class LocalAIClient(BaseAIClient):
    """HTTPX-based local runtime client supporting Ollama & loopback OpenAI-compatible servers."""

    _circuit_open_until: float = 0.0
    _consecutive_failures: int = 0
    _last_latency_ms: float | None = None

    def __init__(
        self,
        base_url: str | None = None,
        provider: str | None = None,
        model: str | None = None,
        fallback_model: str | None = None,
        embedding_model: str | None = None,
        timeout: float | None = None,
        num_ctx: int | None = None,
    ):
        self.enabled = bool(settings.LOCAL_AI_ENABLED)
        self.provider = (provider or settings.LOCAL_AI_PROVIDER or "ollama").strip().lower()
        raw_url = base_url if base_url is not None else settings.LOCAL_AI_BASE_URL
        self.base_url = validate_loopback_url(raw_url)
        self.model = (model or settings.LOCAL_AI_MODEL or "qwen2.5:3b-instruct").strip()
        self.fallback_model = (
            fallback_model or settings.LOCAL_AI_FALLBACK_MODEL or self.model
        ).strip()
        self.embedding_model = (
            embedding_model or settings.LOCAL_EMBEDDING_MODEL or "nomic-embed-text:latest"
        ).strip()
        self.timeout = float(timeout if timeout is not None else settings.LOCAL_AI_TIMEOUT_SECONDS)
        self.num_ctx = int(num_ctx if num_ctx is not None else settings.LOCAL_AI_NUM_CTX)

    @classmethod
    def reset_circuit(cls) -> None:
        cls._circuit_open_until = 0.0
        cls._consecutive_failures = 0
        cls._last_latency_ms = None

    @classmethod
    def is_circuit_open(cls) -> bool:
        return time.monotonic() < cls._circuit_open_until

    @classmethod
    def _record_success(cls, latency_ms: float) -> None:
        cls._consecutive_failures = 0
        cls._circuit_open_until = 0.0
        cls._last_latency_ms = round(latency_ms, 1)

    @classmethod
    def _record_failure(cls) -> None:
        cls._consecutive_failures += 1
        if cls._consecutive_failures >= 2:
            cls._circuit_open_until = time.monotonic() + 30.0

    def probe_health(self, probe_timeout: float = 2.0) -> LocalRuntimeStatus:
        """Inspects loopback local inference availability without raising."""
        if not self.enabled or self.provider == "disabled":
            return LocalRuntimeStatus(
                enabled=False,
                provider="disabled",
                base_url=self.base_url,
                reachable=False,
                active_model=self.model,
                fallback_model=self.fallback_model,
                embedding_model=self.embedding_model,
                degraded_mode=True,
                circuit_open=self.is_circuit_open(),
                latency_ms=self._last_latency_ms,
                reason="Local AI disabled by configuration; using deterministic fallback.",
            )

        t0 = time.perf_counter()
        try:
            with httpx.Client(timeout=probe_timeout) as client:
                if self.provider == "ollama":
                    resp = client.get(f"{self.base_url}/api/tags")
                    resp.raise_for_status()
                    models = [
                        str(m.get("name", ""))
                        for m in resp.json().get("models", [])
                        if m.get("name")
                    ]
                else:
                    resp = client.get(f"{self.base_url}/v1/models")
                    resp.raise_for_status()
                    models = [
                        str(m.get("id", ""))
                        for m in resp.json().get("data", [])
                        if m.get("id")
                    ]
            latency = round((time.perf_counter() - t0) * 1000, 1)
            emb_base = self.embedding_model.split(":")[0]
            emb_avail = any(m == self.embedding_model or m.startswith(f"{emb_base}:") or m == emb_base for m in models)
            chat_base = self.model.split(":")[0]
            chat_avail = any(m == self.model or m.startswith(f"{chat_base}:") or m == chat_base for m in models)
            circuit = self.is_circuit_open()
            return LocalRuntimeStatus(
                enabled=True,
                provider=self.provider,
                base_url=self.base_url,
                reachable=True,
                active_model=self.model,
                fallback_model=self.fallback_model,
                embedding_model=self.embedding_model,
                models_installed=models,
                embedding_available=emb_avail,
                degraded_mode=(not chat_avail) or circuit,
                circuit_open=circuit,
                latency_ms=latency,
                reason=(
                    "Circuit breaker open after recent timeouts; deterministic fallback active."
                    if circuit
                    else ("Ready" if chat_avail else f"Model '{self.model}' not pulled yet.")
                ),
            )
        except Exception as exc:
            return LocalRuntimeStatus(
                enabled=True,
                provider=self.provider,
                base_url=self.base_url,
                reachable=False,
                active_model=self.model,
                fallback_model=self.fallback_model,
                embedding_model=self.embedding_model,
                degraded_mode=True,
                circuit_open=self.is_circuit_open(),
                latency_ms=self._last_latency_ms,
                reason=f"Local runtime unreachable ({type(exc).__name__}); deterministic fallback active.",
            )

    def _call_chat(
        self,
        model_name: str,
        system_prompt: str,
        user_prompt: str,
        *,
        json_mode: bool = False,
        max_tokens: int = 700,
    ) -> tuple[str, dict[str, Any]]:
        if not self.enabled or self.provider == "disabled":
            raise AIServiceError("Local AI runtime is disabled.")
        if self.is_circuit_open():
            raise AIServiceError("Local AI circuit breaker is temporarily open.")

        t0 = time.perf_counter()
        try:
            with httpx.Client(timeout=self.timeout) as client:
                if self.provider == "ollama":
                    payload: dict[str, Any] = {
                        "model": model_name,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt},
                        ],
                        "stream": False,
                        "options": {
                            "temperature": 0.15 if json_mode else 0.25,
                            "num_ctx": self.num_ctx,
                            "num_predict": max_tokens,
                        },
                    }
                    if json_mode:
                        payload["format"] = "json"
                    resp = client.post(f"{self.base_url}/api/chat", json=payload)
                    resp.raise_for_status()
                    data = resp.json()
                    content = (data.get("message") or {}).get("content", "")
                    usage = {
                        "model": model_name,
                        "prompt_eval_count": data.get("prompt_eval_count"),
                        "eval_count": data.get("eval_count"),
                        "latency_ms": round((time.perf_counter() - t0) * 1000, 1),
                    }
                else:
                    payload = {
                        "model": model_name,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt},
                        ],
                        "temperature": 0.15 if json_mode else 0.25,
                        "max_tokens": max_tokens,
                    }
                    if json_mode:
                        payload["response_format"] = {"type": "json_object"}
                    resp = client.post(f"{self.base_url}/v1/chat/completions", json=payload)
                    resp.raise_for_status()
                    data = resp.json()
                    choices = data.get("choices") or []
                    content = ((choices[0].get("message") or {}).get("content", "")) if choices else ""
                    usage = {
                        "model": model_name,
                        "latency_ms": round((time.perf_counter() - t0) * 1000, 1),
                    }

            if not content or not content.strip():
                raise AIServiceError("Local AI returned an empty response.")
            self._record_success((time.perf_counter() - t0) * 1000)
            return content.strip(), usage
        except AIServiceError:
            self._record_failure()
            raise
        except Exception as exc:
            self._record_failure()
            raise AIServiceError(f"Local AI call failed: {type(exc).__name__}") from exc

    def generate_text(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int = 700,
    ) -> tuple[str, dict[str, Any]]:
        """Generates conversational text with optional fallback-model retry."""
        try:
            return self._call_chat(
                self.model, system_prompt, user_prompt, json_mode=False, max_tokens=max_tokens
            )
        except AIServiceError:
            if self.fallback_model and self.fallback_model != self.model and not self.is_circuit_open():
                return self._call_chat(
                    self.fallback_model, system_prompt, user_prompt, json_mode=False, max_tokens=max_tokens
                )
            raise

    def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_schema: Type[T],
    ) -> T:
        """Generates strict Pydantic-validated JSON using local open-source inference."""
        schema_json = json.dumps(response_schema.model_json_schema())
        augmented_system = (
            f"{system_prompt}\n\nRespond ONLY with valid JSON conforming to schema:\n{schema_json}"
        )
        models_to_try = [self.model]
        if self.fallback_model and self.fallback_model != self.model:
            models_to_try.append(self.fallback_model)

        last_exc: Exception | None = None
        for m in models_to_try:
            try:
                raw_text, _ = self._call_chat(
                    m, augmented_system, user_prompt, json_mode=True, max_tokens=700
                )
                parsed = _extract_json_payload(raw_text)
                return response_schema.model_validate(parsed)
            except (ValueError, json.JSONDecodeError, ValidationError) as exc:
                last_exc = exc
                logger.warning("Local structured validation failed on %s: %s", m, exc)
            except AIServiceError as exc:
                last_exc = exc
                if self.is_circuit_open():
                    break
        if isinstance(last_exc, (ValueError, json.JSONDecodeError, ValidationError)):
            raise AIValidationError(f"Structured output validation failed: {last_exc}") from last_exc
        raise AIServiceError(str(last_exc or "Local AI unavailable"))

    def embed_text(self, text: str, timeout: float = 10.0) -> list[float] | None:
        """Generates L2-normalized local embedding vector or None cleanly when offline."""
        cleaned = (text or "").strip()
        if not cleaned or not self.enabled or self.provider != "ollama" or self.is_circuit_open():
            return None
        try:
            with httpx.Client(timeout=timeout) as client:
                resp = client.post(
                    f"{self.base_url}/api/embeddings",
                    json={"model": self.embedding_model, "prompt": cleaned[:2000]},
                )
                resp.raise_for_status()
                vec = resp.json().get("embedding")
                if not isinstance(vec, list) or not vec:
                    return None
                norm = math.sqrt(sum(float(x) * float(x) for x in vec))
                if norm <= 0.0:
                    return None
                return [round(float(x) / norm, 6) for x in vec]
        except Exception as exc:
            logger.debug("Local embedding unavailable (%s); falling back to FTS5 lexical.", type(exc).__name__)
            return None
