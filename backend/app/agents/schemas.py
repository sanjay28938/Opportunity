"""Pydantic v2 schemas for the OpportunityAI Multi-Agent System."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal
from pydantic import BaseModel, Field

AgentId = Literal[
    "auto",
    "learning",
    "website",
    "developer",
    "academic",
    "security",
    "data",
    "administration",
    "automation",
]
AgentMode = Literal["explain", "execute"]
StepStatus = Literal["pending", "running", "completed", "failed", "skipped", "awaiting_approval"]


class KnowledgeCitation(BaseModel):
    doc_key: str
    title: str
    source_path: str
    category: str
    excerpt: str
    verified_fact: bool = True
    score: float = 0.0


class AgentPlanStep(BaseModel):
    step_index: int
    title: str
    agent: str
    tool_name: str | None = None
    status: StepStatus
    summary: str = ""
    latency_ms: int = 0


class PendingApprovalItem(BaseModel):
    id: str
    tool_name: str
    agent_name: str
    impact_summary: str
    arguments: dict[str, Any] = Field(default_factory=dict)
    idempotency_key: str
    status: str
    expires_at: datetime


class ToolExecutionSummary(BaseModel):
    id: int | None = None
    tool_name: str
    agent_name: str
    read_or_write: str
    status: str
    duration_ms: int = 0
    summary: dict[str, Any] = Field(default_factory=dict)
    error_message: str | None = None
    created_at: datetime | None = None


class AgentChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    conversation_id: str | None = Field(default=None, max_length=36)
    selected_agent: AgentId = "auto"
    mode: AgentMode = "explain"
    current_route: str | None = Field(default=None, max_length=200)
    context: dict[str, Any] = Field(default_factory=dict)


class AgentChatResponse(BaseModel):
    conversation_id: str
    message_id: int
    agent_used: str
    intent: str
    mode: str
    runtime_mode: str  # "local_llm" | "deterministic_fallback"
    reply: str
    clarification_needed: bool = False
    suggested_routes: list[dict[str, str]] = Field(default_factory=list)
    plan_steps: list[AgentPlanStep] = Field(default_factory=list)
    tool_executions: list[ToolExecutionSummary] = Field(default_factory=list)
    pending_approval: PendingApprovalItem | None = None
    citations: list[KnowledgeCitation] = Field(default_factory=list)
    safety_notices: list[str] = Field(default_factory=list)


class AgentMessageItem(BaseModel):
    id: int
    sender: str
    agent_used: str | None = None
    intent: str | None = None
    mode: str
    content: str
    sources: list[dict[str, Any]] = Field(default_factory=list)
    plan_steps: list[dict[str, Any]] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime


class AgentConversationSummary(BaseModel):
    id: str
    title: str
    active_agent: str
    role_snapshot: str
    created_at: datetime
    updated_at: datetime
    message_count: int = 0


class AgentConversationDetail(BaseModel):
    conversation: AgentConversationSummary
    messages: list[AgentMessageItem]
    has_more: bool = False
    pending_approvals: list[PendingApprovalItem] = Field(default_factory=list)


class ApprovalActionRequest(BaseModel):
    note: str | None = Field(default=None, max_length=300)


class ApprovalDecisionResponse(BaseModel):
    approval_id: str
    status: str
    tool_name: str
    execution_result: dict[str, Any] = Field(default_factory=dict)
    message: str


class AgentCatalogItem(BaseModel):
    id: str
    name: str
    description: str
    available_tools: list[dict[str, Any]] = Field(default_factory=list)


class AgentHealthResponse(BaseModel):
    status: str
    enabled: bool
    provider: str
    base_url: str
    reachable: bool
    active_model: str
    fallback_model: str
    embedding_model: str
    models_installed: list[str] = Field(default_factory=list)
    embedding_available: bool = False
    degraded_mode: bool = True
    circuit_open: bool = False
    latency_ms: float | None = None
    reason: str = ""
    indexed_chunks: int = 0
