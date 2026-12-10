"""Approval workflow for sensitive writes.

The model can only propose a write. Execution requires a separate, authenticated
approval action by the same user, with expiry, idempotency and audit.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timedelta, timezone
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.assistant.audit import record_event
from app.assistant.models import AgentApproval, AgentToolCall
from app.assistant.security import TenantContext, redact_args
from app.assistant.settings import assistant_settings
from app.assistant.tools import execute_write, get_tool


def _as_utc(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value


def _idempotency_key(user_id: int, tool_name: str, args: dict[str, Any]) -> str:
    payload = json.dumps({"u": user_id, "t": tool_name, "a": args}, sort_keys=True, default=str)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def create_approval(
    agent_db: Session,
    ctx: TenantContext,
    tool_name: str,
    args: dict[str, Any],
    run_id: int | None = None,
    conversation_id: int | None = None,
) -> AgentApproval:
    tool = get_tool(tool_name)
    if not tool or not tool.requires_approval:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This action does not require approval.")
    if ctx.role not in tool.roles:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="This action is not permitted for your role.")

    validated = tool.args_model.model_validate(args or {}).model_dump(exclude_none=True)
    key = _idempotency_key(ctx.user_id, tool_name, validated)

    existing = agent_db.execute(select(AgentApproval).where(AgentApproval.idempotency_key == key)).scalar_one_or_none()
    if existing:
        _expire_if_needed(agent_db, existing)
        if existing.status in ("expired", "failed"):
            # Same user, same action: reopen rather than permanently blocking a retry.
            existing.status = "pending"
            existing.expires_at = datetime.now(timezone.utc) + timedelta(minutes=assistant_settings.APPROVAL_TTL_MINUTES)
            existing.result_json = {}
            existing.error = None
            existing.decided_at = None
            existing.run_id = run_id or existing.run_id
            existing.conversation_id = conversation_id or existing.conversation_id
            agent_db.commit()
            agent_db.refresh(existing)
            record_event(agent_db, ctx, "approval_reopened", {"tool": tool_name, "approval_id": existing.id})
        return existing

    approval = AgentApproval(
        run_id=run_id,
        conversation_id=conversation_id,
        user_id=ctx.user_id,
        tool_name=tool_name,
        args_json=redact_args(validated),
        status="pending",
        idempotency_key=key,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=assistant_settings.APPROVAL_TTL_MINUTES),
    )
    agent_db.add(approval)
    agent_db.commit()
    agent_db.refresh(approval)
    record_event(agent_db, ctx, "approval_created", {"tool": tool_name, "approval_id": approval.id})
    return approval


def get_approval(agent_db: Session, approval_id: int, user_id: int) -> AgentApproval:
    approval = agent_db.get(AgentApproval, approval_id)
    if not approval or approval.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Approval not found.")
    return approval


def list_approvals(agent_db: Session, user_id: int, status_filter: str | None = None) -> list[AgentApproval]:
    stmt = select(AgentApproval).where(AgentApproval.user_id == user_id)
    if status_filter:
        stmt = stmt.where(AgentApproval.status == status_filter)
    return list(agent_db.execute(stmt.order_by(AgentApproval.created_at.desc()).limit(50)).scalars().all())


def _expire_if_needed(agent_db: Session, approval: AgentApproval) -> None:
    expires = _as_utc(approval.expires_at)
    if approval.status == "pending" and expires and expires < datetime.now(timezone.utc):
        approval.status = "expired"
        approval.decided_at = datetime.now(timezone.utc)
        agent_db.commit()


def approve(agent_db: Session, main_db: Session, ctx: TenantContext, approval_id: int) -> AgentApproval:
    approval = get_approval(agent_db, approval_id, ctx.user_id)
    if approval.status == "approved":
        return approval
    _expire_if_needed(agent_db, approval)
    if approval.status == "expired":
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="This approval has expired. Create a new request.")
    if approval.status == "rejected":
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="This approval was rejected.")
    if approval.status not in ("pending", "failed"):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="This approval cannot be executed.")

    try:
        result = execute_write(approval.tool_name, approval.args_json or {}, ctx, main_db, agent_db)
        approval.status = "approved"
        approval.result_json = result
        approval.error = None
        approval.decided_at = datetime.now(timezone.utc)
        agent_db.commit()
        if approval.run_id:
            tool_calls = agent_db.execute(
                select(AgentToolCall).where(
                    AgentToolCall.run_id == approval.run_id,
                    AgentToolCall.approval_id == approval.id,
                )
            ).scalars().all()
            for call in tool_calls:
                call.status = "approved"
                call.result_json = result
            agent_db.commit()
        record_event(agent_db, ctx, "approval_approved", {"tool": approval.tool_name, "approval_id": approval.id})
        return approval
    except HTTPException:
        raise
    except Exception as exc:
        approval.status = "failed"
        approval.error = str(exc)[:400]
        approval.decided_at = datetime.now(timezone.utc)
        agent_db.commit()
        record_event(agent_db, ctx, "approval_failed", {"tool": approval.tool_name, "approval_id": approval.id, "error": type(exc).__name__})
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=f"Action could not be completed: {exc}")


def reject(agent_db: Session, ctx: TenantContext, approval_id: int) -> AgentApproval:
    approval = get_approval(agent_db, approval_id, ctx.user_id)
    if approval.status == "approved":
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="An approved action cannot be rejected.")
    if approval.status in ("rejected", "expired"):
        return approval
    approval.status = "rejected"
    approval.decided_at = datetime.now(timezone.utc)
    agent_db.commit()
    record_event(agent_db, ctx, "approval_rejected", {"tool": approval.tool_name, "approval_id": approval.id})
    return approval


def approve_requires_same_user(approval: AgentApproval, ctx: TenantContext) -> None:
    if approval.user_id != ctx.user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Approval ownership mismatch.")
