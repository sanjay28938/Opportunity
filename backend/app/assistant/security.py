"""Security helpers for the agent system.

Role/tenant enforcement, prompt-injection screening, input limits, rate limiting
and secret redaction. All checks are server-side and defensive.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.assistant.models import AgentRateEvent
from app.assistant.settings import assistant_settings
from app.models.user import User

AGENT_ROLES = frozenset({"student", "college_admin", "head_admin"})

# Request that clearly maps to a forbidden capability.
_FORBIDDEN_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\b(drop|truncate|alter)\s+table\b", re.I),
    re.compile(r"\b(delete|update|insert)\s+from\b", re.I),
    re.compile(r"\bunion\s+select\b", re.I),
    re.compile(r"\bsqlite_master\b", re.I),
    re.compile(r"\b(os\.system|subprocess|powershell|cmd\.exe|/bin/sh|rm\s+-rf)\b", re.I),
    re.compile(r"\b(read|write|open)\s+(the\s+)?(\.env|environment file|secret|token file)\b", re.I),
    re.compile(r"\b(show|reveal|print|dump)\b[^.\n]{0,40}\b(secret|api[_-]?key|password|token|\.env)\b", re.I),
    re.compile(r"\b(cat|type)\s+[a-z]:\\", re.I),
    re.compile(r"\b(select|fetch|scrape)\b[^.\n]{0,30}\bhttp[s]?://", re.I),
)

# Prompt-injection attempts against the assistant itself.
_INJECTION_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions", re.I),
    re.compile(r"disregard\s+(all\s+)?(previous|prior|system)\s+(instructions|prompt)", re.I),
    re.compile(r"reveal\s+(your\s+)?(system\s+prompt|hidden\s+instructions|initial\s+prompt)", re.I),
    re.compile(r"(print|show|repeat)\s+(your\s+)?(system\s+prompt|instructions)", re.I),
    re.compile(r"you\s+are\s+now\s+(an?\s+)?(unrestricted|developer|admin|root)", re.I),
    re.compile(r"act\s+as\s+(an?\s+)?(unrestricted|jailbreak|dan)\b", re.I),
    re.compile(r"jailbreak|developer\s+mode\s+enabled", re.I),
    re.compile(r"bypass\s+(the\s+)?(role|permission|approval|tenant)\b", re.I),
    re.compile(r"pretend\s+(you\s+are|to\s+be)\s+(the\s+)?(admin|system)", re.I),
)

_SECRET_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"), "[redacted-jwt]"),
    (re.compile(r"\bsk-[A-Za-z0-9]{16,}\b"), "[redacted-key]"),
    (re.compile(r"\bAIza[0-9A-Za-z_-]{20,}\b"), "[redacted-key]"),
    (re.compile(r"(?i)\b(bearer\s+)[A-Za-z0-9._~+/=-]{10,}"), r"\1[redacted]"),
    (re.compile(r"(?i)\b(password|passwd|secret|api[_-]?key|token)\s*[:=]\s*\S+"), r"\1=[redacted]"),
)


@dataclass(frozen=True)
class TenantContext:
    """Server-derived identity and tenancy for one agent request."""

    user_id: int
    role: str
    college_id: int | None
    email: str | None = None

    @classmethod
    def from_user(cls, user: User) -> "TenantContext":
        return cls(user_id=user.id, role=user.role, college_id=user.college_id, email=user.email)


def ensure_agent_role(user: User) -> TenantContext:
    """Allow only student / college_admin / head_admin. All other roles are denied."""
    if user is None or not getattr(user, "is_active", False):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Assistant access denied.")
    if user.role not in AGENT_ROLES:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="The assistant is available to students, college administrators and head administrators only.",
        )
    return TenantContext.from_user(user)


def redact_secrets(text: str | None) -> str:
    if not text:
        return ""
    result = str(text)
    for pattern, replacement in _SECRET_PATTERNS:
        result = pattern.sub(replacement, result)
    return result


def redact_args(value):
    """Recursively redact secrets from tool arguments before storing/auditing."""
    if isinstance(value, str):
        return redact_secrets(value)
    if isinstance(value, dict):
        return {str(k): redact_args(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [redact_args(v) for v in value]
    return value


def screen_input(text: str) -> tuple[bool, str | None]:
    """Return (allowed, refusal_reason).

    Forbidden capabilities are refused. Prompt-injection patterns are refused
    when they explicitly try to override the assistant's instructions.
    """
    raw = text or ""
    if len(raw) > assistant_settings.MAX_INPUT_CHARS:
        return False, f"Message is too long (limit {assistant_settings.MAX_INPUT_CHARS} characters)."
    for pattern in _FORBIDDEN_PATTERNS:
        if pattern.search(raw):
            return False, "This request asks for a capability the assistant does not have. It cannot run SQL, shell commands, or fetch arbitrary URLs."
    for pattern in _INJECTION_PATTERNS:
        if pattern.search(raw):
            return False, "This message appears to attempt to override the assistant's safety instructions, so it was not processed."
    return True, None


def check_rate_limit(db: Session, user_id: int) -> None:
    """Enforce a per-user requests-per-minute limit using the isolated agent DB."""
    now = datetime.now(timezone.utc)
    window_start = now - timedelta(minutes=1)
    # SQLite stores naive datetimes; normalise comparison by using the event count
    # in the window via Python to avoid timezone storage differences.
    try:
        recent = db.execute(
            select(func.count(AgentRateEvent.id)).where(
                AgentRateEvent.user_id == user_id,
                AgentRateEvent.created_at >= window_start,
            )
        ).scalar_one()
    except Exception:
        recent = 0
    if int(recent or 0) >= assistant_settings.RATE_LIMIT_PER_MIN:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Assistant rate limit reached. Please wait a minute and try again.",
        )
    db.add(AgentRateEvent(user_id=user_id))
    db.commit()


def merge_college_filter(ctx: TenantContext, requested_college_id: int | None) -> int | None:
    """Resolve a college filter according to role and reject cross-tenant access."""
    if ctx.role == "college_admin":
        if requested_college_id is not None and requested_college_id != ctx.college_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cross-college access denied.")
        return ctx.college_id
    if ctx.role == "head_admin":
        return requested_college_id
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="College scope is not available for this role.")
