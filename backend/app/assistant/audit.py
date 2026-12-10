"""Agent-level audit helper (isolated database)."""

from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.assistant.models import AgentAuditEvent
from app.assistant.security import TenantContext, redact_args


def record_event(db: Session, ctx: TenantContext | None, action: str, details: dict[str, Any] | None = None) -> None:
    event = AgentAuditEvent(
        user_id=ctx.user_id if ctx else None,
        role=ctx.role if ctx else None,
        college_id=ctx.college_id if ctx else None,
        action=action,
        details_json=redact_args(details or {}),
    )
    db.add(event)
    db.commit()
