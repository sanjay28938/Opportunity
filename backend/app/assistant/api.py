"""FastAPI router for the integrated local assistant."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.assistant.agents import agents_for_role, get_agent
from app.assistant.approvals import approve, list_approvals, reject
from app.assistant.audit import record_event
from app.assistant.db import get_agent_db
from app.assistant.embeddings import embedding_status
from app.assistant.knowledge import ensure_indexed, knowledge_status
from app.assistant.llm import status as llm_status
from app.assistant.models import AgentConversation, AgentMessage, AgentRun
from app.assistant.orchestrator import handle_message
from app.assistant.security import TenantContext, ensure_agent_role
from app.assistant.settings import assistant_settings
from app.assistant.tools import list_tools
from app.models.user import User

router = APIRouter(prefix="/assistant", tags=["Assistant"])


class AssistantBody(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ConversationCreate(AssistantBody):
    title: str = Field(default="New conversation", max_length=200)
    mode: str = Field(default="explain", pattern="^(explain|execute)$")
    agent_id: str | None = Field(default=None, max_length=40)


class MessageCreate(AssistantBody):
    content: str = Field(min_length=1, max_length=4000)
    agent_id: str | None = Field(default=None, max_length=40)
    mode: str = Field(default="explain", pattern="^(explain|execute)$")


def current_agent_user(user: User = Depends(get_current_user)) -> User:
    if not assistant_settings.ENABLED:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="The assistant is currently disabled.")
    ensure_agent_role(user)
    return user


def _iso(value: datetime | None) -> str | None:
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.isoformat()


def _conversation_dict(conversation: AgentConversation) -> dict[str, Any]:
    return {
        "id": conversation.id,
        "title": conversation.title,
        "mode": conversation.mode,
        "agent_id": conversation.agent_id,
        "created_at": _iso(conversation.created_at),
        "updated_at": _iso(conversation.updated_at),
    }


def _message_dict(message: AgentMessage) -> dict[str, Any]:
    return {
        "id": message.id,
        "role": message.role,
        "content": message.content,
        "metadata": message.metadata_json or {},
        "created_at": _iso(message.created_at),
    }


def _hydrate_message(agent_db: Session, message: AgentMessage) -> dict[str, Any]:
    """Refresh approval statuses in stored message metadata so the UI is accurate."""
    from app.assistant.models import AgentApproval

    data = _message_dict(message)
    metadata = dict(message.metadata_json or {})
    approvals = metadata.get("approvals") or []
    ids = [a.get("id") for a in approvals if isinstance(a, dict) and a.get("id")]
    if ids:
        rows = agent_db.execute(select(AgentApproval).where(AgentApproval.id.in_(ids))).scalars().all()
        current = {row.id: row for row in rows}
        metadata["approvals"] = [
            {
                **a,
                "status": current[a["id"]].status if a.get("id") in current else a.get("status"),
                "result": current[a["id"]].result_json if a.get("id") in current else a.get("result"),
                "error": current[a["id"]].error if a.get("id") in current else a.get("error"),
            }
            for a in approvals
            if isinstance(a, dict)
        ]
        data["metadata"] = metadata
    return data


def _get_owned_conversation(agent_db: Session, conversation_id: int, user_id: int) -> AgentConversation:
    conversation = agent_db.get(AgentConversation, conversation_id)
    if not conversation or conversation.user_id != user_id or conversation.deleted_at is not None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found.")
    return conversation


@router.get("/health")
def assistant_health(
    user: User = Depends(current_agent_user),
    agent_db: Session = Depends(get_agent_db),
) -> dict[str, Any]:
    ctx = TenantContext.from_user(user)
    counts = knowledge_status(agent_db)
    return {
        "enabled": assistant_settings.ENABLED,
        "role": ctx.role,
        "model": llm_status(),
        "embedding": embedding_status(),
        "knowledge": counts,
        "tools": len(list_tools(ctx.role)),
    }


@router.get("/agents")
def assistant_agents(user: User = Depends(current_agent_user)) -> dict[str, Any]:
    ctx = TenantContext.from_user(user)
    return {"agents": [agent.to_public() for agent in agents_for_role(ctx.role)]}


@router.get("/tools")
def assistant_tools(user: User = Depends(current_agent_user)) -> dict[str, Any]:
    ctx = TenantContext.from_user(user)
    return {"tools": list_tools(ctx.role)}


@router.get("/conversations")
def list_conversations(
    limit: int = Query(default=30, ge=1, le=100),
    user: User = Depends(current_agent_user),
    agent_db: Session = Depends(get_agent_db),
) -> dict[str, Any]:
    rows = agent_db.execute(
        select(AgentConversation)
        .where(AgentConversation.user_id == user.id, AgentConversation.deleted_at.is_(None))
        .order_by(AgentConversation.updated_at.desc())
        .limit(limit)
    ).scalars().all()
    return {"conversations": [_conversation_dict(c) for c in rows]}


@router.post("/conversations", status_code=status.HTTP_201_CREATED)
def create_conversation(
    payload: ConversationCreate,
    user: User = Depends(current_agent_user),
    agent_db: Session = Depends(get_agent_db),
) -> dict[str, Any]:
    ctx = ensure_agent_role(user)
    agent = get_agent(payload.agent_id)
    if agent and ctx.role not in agent.roles:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Agent not available for your role.")
    conversation = AgentConversation(
        user_id=ctx.user_id,
        role=ctx.role,
        college_id=ctx.college_id,
        title=payload.title.strip() or "New conversation",
        mode=payload.mode,
        agent_id=agent.id if agent else None,
    )
    agent_db.add(conversation)
    agent_db.commit()
    agent_db.refresh(conversation)
    record_event(agent_db, ctx, "conversation_created", {"conversation_id": conversation.id})
    return _conversation_dict(conversation)


@router.get("/conversations/{conversation_id}")
def get_conversation(
    conversation_id: int,
    user: User = Depends(current_agent_user),
    agent_db: Session = Depends(get_agent_db),
) -> dict[str, Any]:
    conversation = _get_owned_conversation(agent_db, conversation_id, user.id)
    messages = agent_db.execute(
        select(AgentMessage).where(AgentMessage.conversation_id == conversation.id).order_by(AgentMessage.id)
    ).scalars().all()
    runs = agent_db.execute(
        select(AgentRun).where(AgentRun.conversation_id == conversation.id).order_by(AgentRun.id)
    ).scalars().all()
    return {
        "conversation": _conversation_dict(conversation),
        "messages": [_hydrate_message(agent_db, m) for m in messages],
        "runs": [
            {
                "id": r.id,
                "agent_id": r.agent_id,
                "mode": r.mode,
                "status": r.status,
                "created_at": _iso(r.created_at),
            }
            for r in runs
        ],
    }


@router.delete("/conversations/{conversation_id}")
def delete_conversation(
    conversation_id: int,
    user: User = Depends(current_agent_user),
    agent_db: Session = Depends(get_agent_db),
) -> dict[str, Any]:
    ctx = TenantContext.from_user(user)
    conversation = _get_owned_conversation(agent_db, conversation_id, user.id)
    conversation.deleted_at = datetime.now(timezone.utc)
    agent_db.commit()
    record_event(agent_db, ctx, "conversation_deleted", {"conversation_id": conversation.id})
    return {"status": "deleted", "id": conversation.id}


@router.post("/conversations/{conversation_id}/messages")
def post_message(
    conversation_id: int,
    payload: MessageCreate,
    user: User = Depends(current_agent_user),
    main_db: Session = Depends(get_db),
    agent_db: Session = Depends(get_agent_db),
) -> dict[str, Any]:
    ctx = ensure_agent_role(user)
    conversation = _get_owned_conversation(agent_db, conversation_id, user.id)
    if payload.agent_id and get_agent(payload.agent_id) is None:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Unknown agent.")
    try:
        return handle_message(
            agent_db=agent_db,
            main_db=main_db,
            ctx=ctx,
            conversation=conversation,
            message=payload.content,
            requested_agent=payload.agent_id,
            mode=payload.mode,
        )
    except HTTPException:
        raise
    except Exception as exc:  # keep the API contract stable without leaking internals
        record_event(agent_db, ctx, "agent_turn_error", {"conversation_id": conversation.id, "error": type(exc).__name__})
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="The assistant could not complete this turn.")


@router.get("/approvals")
def get_approvals(
    status_filter: str | None = Query(default=None, pattern="^(pending|approved|rejected|expired|failed)$"),
    user: User = Depends(current_agent_user),
    agent_db: Session = Depends(get_agent_db),
) -> dict[str, Any]:
    rows = list_approvals(agent_db, user.id, status_filter)
    return {
        "approvals": [
            {
                "id": a.id,
                "tool": a.tool_name,
                "args": a.args_json,
                "status": a.status,
                "result": a.result_json,
                "error": a.error,
                "expires_at": _iso(a.expires_at),
                "created_at": _iso(a.created_at),
            }
            for a in rows
        ]
    }


@router.post("/approvals/{approval_id}/approve")
def approve_action(
    approval_id: int,
    user: User = Depends(current_agent_user),
    main_db: Session = Depends(get_db),
    agent_db: Session = Depends(get_agent_db),
) -> dict[str, Any]:
    ctx = ensure_agent_role(user)
    approval = approve(agent_db, main_db, ctx, approval_id)
    return {
        "id": approval.id,
        "tool": approval.tool_name,
        "status": approval.status,
        "result": approval.result_json,
    }


@router.post("/approvals/{approval_id}/reject")
def reject_action(
    approval_id: int,
    user: User = Depends(current_agent_user),
    agent_db: Session = Depends(get_agent_db),
) -> dict[str, Any]:
    ctx = ensure_agent_role(user)
    approval = reject(agent_db, ctx, approval_id)
    return {"id": approval.id, "tool": approval.tool_name, "status": approval.status}


@router.get("/knowledge/status")
def get_knowledge_status(
    user: User = Depends(current_agent_user),
    agent_db: Session = Depends(get_agent_db),
) -> dict[str, Any]:
    ensure_agent_role(user)
    if user.role != "head_admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Knowledge administration requires head_admin.")
    return knowledge_status(agent_db)


@router.post("/knowledge/reindex")
def reindex_knowledge(
    user: User = Depends(current_agent_user),
    agent_db: Session = Depends(get_agent_db),
) -> dict[str, Any]:
    ctx = ensure_agent_role(user)
    if ctx.role != "head_admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Knowledge administration requires head_admin.")
    result = ensure_indexed(agent_db, force=True)
    record_event(agent_db, ctx, "knowledge_reindexed", {"result": result})
    return result


def warmup() -> None:
    """Best-effort startup initialisation. Never blocks application startup on failure."""
    import sys

    if "pytest" in sys.modules:
        # Tests provide their own isolated agent DB; never touch the real one.
        return
    try:
        from app.assistant.db import get_agent_session_factory

        factory = get_agent_session_factory()
        with factory() as db:
            ensure_indexed(db)
    except Exception:
        return
