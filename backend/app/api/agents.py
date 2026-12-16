"""FastAPI Router for the OpportunityAI Multi-Agent System (/api/agents/*)."""

from __future__ import annotations

import logging
import time
from collections import defaultdict, deque
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from app.agents.knowledge.indexer import get_knowledge_chunk_count, reindex_platform_knowledge
from app.agents.orchestrator import (
    cancel_approval_request,
    confirm_approval_request,
    run_agent_turn,
)
from app.agents.safety import AGENT_ALLOWED_ROLES
from app.agents.schemas import (
    AgentCatalogItem,
    AgentChatRequest,
    AgentChatResponse,
    AgentConversationDetail,
    AgentConversationSummary,
    AgentHealthResponse,
    AgentMessageItem,
    ApprovalActionRequest,
    ApprovalDecisionResponse,
    PendingApprovalItem,
    ToolExecutionSummary,
)
from app.agents.specialists import get_catalog_for_role
from app.agents.tools import ToolExecutionError, ToolPermissionError
from app.ai.local_client import LocalAIClient
from app.api.deps import get_current_user, get_db, require_head_admin
from app.services.error_utils import safe_http_exception

logger = logging.getLogger(__name__)
from app.config import settings
from app.models.agent import (
    AgentApprovalRequest,
    AgentConversation,
    AgentMessage,
    AgentToolExecution,
)
from app.models.user import User

router = APIRouter(prefix="/api/agents", tags=["Multi-Agent System"])

_CHAT_RATE_BUCKETS: dict[int, deque[float]] = defaultdict(deque)


def _require_agent_role(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role not in AGENT_ALLOWED_ROLES:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Multi-agent workspace is reserved for students, college admins, and head admins.",
        )
    return current_user


def _enforce_agent_chat_rate_limit(user_id: int) -> None:
    now = time.monotonic()
    bucket = _CHAT_RATE_BUCKETS[user_id]
    while bucket and now - bucket[0] > 60.0:
        bucket.popleft()
    limit = max(1, int(settings.AGENT_RATE_LIMIT_PER_MINUTE))
    if len(bucket) >= limit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Agent rate limit exceeded ({limit} requests per minute).",
        )
    bucket.append(now)


@router.get("/health", response_model=AgentHealthResponse)
def get_agent_health(
    current_user: User = Depends(_require_agent_role),
    db: Session = Depends(get_db),
) -> AgentHealthResponse:
    st = LocalAIClient().probe_health(probe_timeout=1.5)
    chunk_count = get_knowledge_chunk_count(db)
    return AgentHealthResponse(
        status="healthy" if not st.degraded_mode else "degraded_fallback",
        enabled=st.enabled,
        provider=st.provider,
        base_url=st.base_url,
        reachable=st.reachable,
        active_model=st.active_model,
        fallback_model=st.fallback_model,
        embedding_model=st.embedding_model,
        models_installed=st.models_installed,
        embedding_available=st.embedding_available,
        degraded_mode=st.degraded_mode,
        circuit_open=st.circuit_open,
        latency_ms=st.latency_ms,
        reason=st.reason,
        indexed_chunks=chunk_count,
    )


@router.get("/catalog", response_model=list[AgentCatalogItem])
def get_agent_catalog(
    current_user: User = Depends(_require_agent_role),
) -> list[AgentCatalogItem]:
    return [AgentCatalogItem(**item) for item in get_catalog_for_role(current_user.role)]


@router.post("/chat", response_model=AgentChatResponse)
def agent_chat(
    payload: AgentChatRequest,
    current_user: User = Depends(_require_agent_role),
    db: Session = Depends(get_db),
) -> AgentChatResponse:
    _enforce_agent_chat_rate_limit(current_user.id)
    try:
        return run_agent_turn(db, current_user, payload)
    except ToolPermissionError as exc:
        raise safe_http_exception(status.HTTP_403_FORBIDDEN, "You do not have permission to perform this action.", exc, logger=logger, context="agent_tool_permission")
    except ToolExecutionError as exc:
        raise safe_http_exception(status.HTTP_400_BAD_REQUEST, "The agent request could not be completed. Please check your input and try again.", exc, logger=logger, context="agent_tool_execution")


@router.get("/conversations", response_model=list[AgentConversationSummary])
def list_conversations(
    limit: int = Query(default=20, ge=1, le=50),
    current_user: User = Depends(_require_agent_role),
    db: Session = Depends(get_db),
) -> list[AgentConversationSummary]:
    convs = db.execute(
        select(AgentConversation)
        .where(
            AgentConversation.user_id == current_user.id,
            AgentConversation.is_archived == False,  # noqa: E712
        )
        .order_by(desc(AgentConversation.updated_at))
        .limit(limit)
    ).scalars().all()
    if not convs:
        return []
    conv_ids = [c.id for c in convs]
    counts = dict(
        db.execute(
            select(AgentMessage.conversation_id, func.count(AgentMessage.id))
            .where(AgentMessage.conversation_id.in_(conv_ids))
            .group_by(AgentMessage.conversation_id)
        ).all()
    )
    return [
        AgentConversationSummary(
            id=c.id,
            title=c.title,
            active_agent=c.active_agent,
            role_snapshot=c.role_snapshot,
            created_at=c.created_at,
            updated_at=c.updated_at,
            message_count=int(counts.get(c.id, 0)),
        )
        for c in convs
    ]


@router.get("/conversations/{conversation_id}", response_model=AgentConversationDetail)
def get_conversation_detail(
    conversation_id: str,
    limit: int = Query(default=30, ge=1, le=100),
    current_user: User = Depends(_require_agent_role),
    db: Session = Depends(get_db),
) -> AgentConversationDetail:
    conv = db.get(AgentConversation, conversation_id)
    if not conv or conv.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found.")
    total_msgs = int(
        db.execute(
            select(func.count(AgentMessage.id)).where(AgentMessage.conversation_id == conv.id)
        ).scalar()
        or 0
    )
    msgs = list(
        db.execute(
            select(AgentMessage)
            .where(AgentMessage.conversation_id == conv.id)
            .order_by(desc(AgentMessage.id))
            .limit(limit)
        )
        .scalars()
        .all()
    )
    msgs.reverse()

    pending_aps = db.execute(
        select(AgentApprovalRequest)
        .where(
            AgentApprovalRequest.conversation_id == conv.id,
            AgentApprovalRequest.user_id == current_user.id,
            AgentApprovalRequest.status == "pending",
        )
        .order_by(desc(AgentApprovalRequest.created_at))
    ).scalars().all()

    return AgentConversationDetail(
        conversation=AgentConversationSummary(
            id=conv.id,
            title=conv.title,
            active_agent=conv.active_agent,
            role_snapshot=conv.role_snapshot,
            created_at=conv.created_at,
            updated_at=conv.updated_at,
            message_count=total_msgs,
        ),
        messages=[
            AgentMessageItem(
                id=m.id,
                sender=m.sender,
                agent_used=m.agent_used,
                intent=m.intent,
                mode=m.mode,
                content=m.content,
                sources=m.sources_json or [],
                plan_steps=m.plan_steps_json or [],
                metadata=m.metadata_json or {},
                created_at=m.created_at,
            )
            for m in msgs
        ],
        has_more=total_msgs > len(msgs),
        pending_approvals=[
            PendingApprovalItem(
                id=a.id,
                tool_name=a.tool_name,
                agent_name=a.agent_name,
                impact_summary=a.impact_summary,
                arguments=a.arguments_json,
                idempotency_key=a.idempotency_key,
                status=a.status,
                expires_at=a.expires_at,
            )
            for a in pending_aps
        ],
    )


@router.delete("/conversations/{conversation_id}", status_code=status.HTTP_200_OK)
def delete_conversation(
    conversation_id: str,
    current_user: User = Depends(_require_agent_role),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    conv = db.get(AgentConversation, conversation_id)
    if not conv or conv.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found.")
    db.delete(conv)
    db.commit()
    return {"status": "deleted", "id": conversation_id}


@router.post("/approvals/{approval_id}/confirm", response_model=ApprovalDecisionResponse)
def confirm_approval(
    approval_id: str,
    payload: ApprovalActionRequest | None = None,
    current_user: User = Depends(_require_agent_role),
    db: Session = Depends(get_db),
) -> ApprovalDecisionResponse:
    try:
        return confirm_approval_request(
            db,
            user=current_user,
            approval_id=approval_id,
            note=payload.note if payload else None,
        )
    except ToolPermissionError as exc:
        raise safe_http_exception(status.HTTP_403_FORBIDDEN, "You do not have permission to perform this action.", exc, logger=logger, context="agent_tool_permission")
    except ToolExecutionError as exc:
        raise safe_http_exception(status.HTTP_400_BAD_REQUEST, "The agent request could not be completed. Please check your input and try again.", exc, logger=logger, context="agent_tool_execution")


@router.post("/approvals/{approval_id}/cancel", response_model=ApprovalDecisionResponse)
def cancel_approval(
    approval_id: str,
    payload: ApprovalActionRequest | None = None,
    current_user: User = Depends(_require_agent_role),
    db: Session = Depends(get_db),
) -> ApprovalDecisionResponse:
    try:
        return cancel_approval_request(
            db,
            user=current_user,
            approval_id=approval_id,
            note=payload.note if payload else None,
        )
    except ToolPermissionError as exc:
        raise safe_http_exception(status.HTTP_403_FORBIDDEN, "You do not have permission to perform this action.", exc, logger=logger, context="agent_tool_permission")


@router.get("/executions", response_model=list[ToolExecutionSummary])
def list_tool_executions(
    limit: int = Query(default=25, ge=1, le=100),
    current_user: User = Depends(_require_agent_role),
    db: Session = Depends(get_db),
) -> list[ToolExecutionSummary]:
    stmt = select(AgentToolExecution).order_by(desc(AgentToolExecution.id)).limit(limit)
    if current_user.role != "head_admin":
        stmt = stmt.where(AgentToolExecution.user_id == current_user.id)
    rows = db.execute(stmt).scalars().all()
    return [
        ToolExecutionSummary(
            id=r.id,
            tool_name=r.tool_name,
            agent_name=r.agent_name,
            read_or_write=r.read_or_write,
            status=r.status,
            duration_ms=r.duration_ms,
            summary=r.result_summary_json or {},
            error_message=r.error_message,
            created_at=r.created_at,
        )
        for r in rows
    ]


@router.post("/knowledge/reindex")
def trigger_knowledge_reindex(
    compute_embeddings: bool = Query(default=False),
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    stats = reindex_platform_knowledge(db, compute_embeddings=compute_embeddings)
    return {"status": "reindexed", **stats}
