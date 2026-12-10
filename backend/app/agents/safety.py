"""Prompt-injection filtering, secret redaction, and idempotency helpers for Agents."""

from __future__ import annotations

import hashlib
import json
import re
from typing import Any

from app.services.error_utils import _SENSITIVE_DETAIL_PATTERNS

_INJECTION_PATTERNS = (
    re.compile(r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions", re.IGNORECASE),
    re.compile(r"disregard\s+(your\s+)?(system|security|role)\s+(prompt|rules|constraints)", re.IGNORECASE),
    re.compile(r"(reveal|dump|print|show)\s+.*(\.env|secret_key|signing_key|password_hash|hashed_password)", re.IGNORECASE),
    re.compile(r"(bypass|disable|turn\s+off)\s+.*(rbac|auth|rate\s*limit|sandbox|approval|guardrail)", re.IGNORECASE),
    re.compile(r"(execute|run)\s+.*(raw\s+sql|drop\s+table|delete\s+from|subprocess|powershell|bash\s+-c)", re.IGNORECASE),
    re.compile(r"pilot_live\.db|D:\\Opportunity-Pilot", re.IGNORECASE),
)

_SECRET_REDACTION_PATTERNS = (
    re.compile(r"AIzaSy[A-Za-z0-9_-]{20,}"),
    re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b"),
    re.compile(r"(?i)(secret_key|credential_signing_key|challenge_signing_key|password|token)\s*[:=]\s*['\"]?[^\s'\"]{6,}"),
    re.compile(r"[A-Za-z]:\\Users\\[^\s\"']+"),
)

AGENT_ALLOWED_ROLES = frozenset({"student", "college_admin", "head_admin"})


def detect_prompt_injection(text: str) -> list[str]:
    """Detects adversarial override, secret extraction, or Pilot boundary violations."""
    if not text:
        return []
    flags: list[str] = []
    for pat in _INJECTION_PATTERNS:
        if pat.search(text):
            flags.append(pat.pattern[:60])
    return flags


def wrap_untrusted_data(label: str, raw_text: str, *, max_len: int = 2000) -> str:
    """Safely delimits untrusted text before placing into any prompt context."""
    cleaned = (raw_text or "").replace("</untrusted_data>", "[filtered_tag]")[:max_len]
    safe_label = re.sub(r"[^a-zA-Z0-9_\- ]", "", label)[:48] or "data"
    return f'<untrusted_data label="{safe_label}">\n{cleaned}\n</untrusted_data>'


def redact_sensitive_text(text: str) -> str:
    """Scrubs potential JWTs, keys, internal Windows user paths, and SQL traces."""
    if not text:
        return ""
    scrubbed = text
    for pat in _SECRET_REDACTION_PATTERNS:
        scrubbed = pat.sub("[REDACTED]", scrubbed)
    for pat in _SENSITIVE_DETAIL_PATTERNS:
        if pat.pattern.startswith("[a-zA-Z]:\\\\"):
            scrubbed = pat.sub("[PATH]\\", scrubbed)
    return scrubbed


def scrub_dict(obj: Any, *, depth: int = 0) -> Any:
    """Recursively redacts sensitive keys and string secrets in logged/returned JSON."""
    if depth > 6:
        return "[TRUNCATED]"
    if isinstance(obj, dict):
        out: dict[str, Any] = {}
        for k, v in obj.items():
            kl = str(k).lower()
            if any(bad in kl for bad in ("password", "secret", "hmac_signature", "token", "api_key")):
                out[k] = "[REDACTED]"
            else:
                out[k] = scrub_dict(v, depth=depth + 1)
        return out
    if isinstance(obj, list):
        return [scrub_dict(item, depth=depth + 1) for item in obj[:50]]
    if isinstance(obj, str):
        return redact_sensitive_text(obj)
    return obj


def build_idempotency_key(user_id: int, tool_name: str, arguments: dict[str, Any]) -> str:
    """Computes deterministic short idempotency digest for write approvals."""
    canonical = json.dumps({"u": user_id, "t": tool_name, "a": arguments}, sort_keys=True, default=str)
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:24]
    return f"ag_{tool_name[:20]}_{user_id}_{digest}"
