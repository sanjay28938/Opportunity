"""Controlled, Role-Gated, Schema-Validated Agent Tool Registry."""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Type

from pydantic import BaseModel, ValidationError
from sqlalchemy.orm import Session

from app.agents.safety import AGENT_ALLOWED_ROLES, scrub_dict
from app.models.agent import AgentToolExecution
from app.models.user import User

logger = logging.getLogger("opportunity.agents.tools")


class ToolPermissionError(PermissionError):
    """Raised when a user role or tenant check denies tool access."""


class ToolExecutionError(RuntimeError):
    """Raised when a tool invocation fails validation or execution."""


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    args_schema: Type[BaseModel]
    allowed_roles: frozenset[str]
    agents: tuple[str, ...]
    read_or_write: str  # "read" | "write"
    requires_confirmation: bool
    timeout_seconds: float
    handler: Callable[[Session, User, BaseModel], dict[str, Any]]
    rate_limit_hint: str = "20/min"


TOOL_REGISTRY: dict[str, ToolSpec] = {}


def register_tool(spec: ToolSpec) -> ToolSpec:
    TOOL_REGISTRY[spec.name] = spec
    return spec


def get_tools_for_role(role: str) -> list[ToolSpec]:
    if role not in AGENT_ALLOWED_ROLES:
        return []
    return [t for t in TOOL_REGISTRY.values() if role in t.allowed_roles]


def describe_tools_for_role(role: str, *, agent_name: str | None = None) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for t in get_tools_for_role(role):
        if agent_name and agent_name != "auto" and agent_name not in t.agents:
            continue
        items.append({
            "name": t.name,
            "description": t.description,
            "read_or_write": t.read_or_write,
            "requires_confirmation": t.requires_confirmation,
            "timeout_seconds": t.timeout_seconds,
            "agents": list(t.agents),
            "rate_limit": t.rate_limit_hint,
        })
    return items


def record_tool_audit(
    db: Session,
    *,
    conversation_id: str,
    message_id: int | None,
    user: User,
    agent_name: str,
    tool_name: str,
    read_or_write: str,
    arguments: dict[str, Any],
    status: str,
    idempotency_key: str | None = None,
    result_summary: dict[str, Any] | None = None,
    error_message: str | None = None,
    duration_ms: int = 0,
) -> AgentToolExecution:
    entry = AgentToolExecution(
        conversation_id=conversation_id,
        message_id=message_id,
        user_id=user.id,
        role=user.role,
        college_id=user.college_id,
        agent_name=agent_name,
        tool_name=tool_name,
        read_or_write=read_or_write,
        arguments_json=scrub_dict(arguments),
        status=status,
        idempotency_key=idempotency_key,
        result_summary_json=scrub_dict(result_summary or {}),
        error_message=(error_message[:290] if error_message else None),
        duration_ms=max(0, int(duration_ms)),
    )
    db.add(entry)
    db.flush()
    return entry


def execute_tool_guarded(
    db: Session,
    *,
    user: User,
    conversation_id: str,
    message_id: int | None,
    agent_name: str,
    tool_name: str,
    raw_arguments: dict[str, Any],
    approved: bool = False,
    idempotency_key: str | None = None,
) -> tuple[dict[str, Any], AgentToolExecution]:
    """Validates role, schema, confirmation gate, executes handler, scrubs output, and logs execution."""
    t0 = time.perf_counter()
    spec = TOOL_REGISTRY.get(tool_name)
    if spec is None:
        rec = record_tool_audit(
            db,
            conversation_id=conversation_id,
            message_id=message_id,
            user=user,
            agent_name=agent_name,
            tool_name=tool_name,
            read_or_write="read",
            arguments=raw_arguments,
            status="denied",
            error_message=f"Unknown or unallowlisted tool '{tool_name}'.",
        )
        db.commit()
        raise ToolPermissionError(f"Tool '{tool_name}' is not allowlisted.")

    if user.role not in AGENT_ALLOWED_ROLES or user.role not in spec.allowed_roles:
        rec = record_tool_audit(
            db,
            conversation_id=conversation_id,
            message_id=message_id,
            user=user,
            agent_name=agent_name,
            tool_name=tool_name,
            read_or_write=spec.read_or_write,
            arguments=raw_arguments,
            status="denied",
            error_message=f"Role '{user.role}' is not permitted to invoke '{tool_name}'.",
        )
        db.commit()
        raise ToolPermissionError(f"Role '{user.role}' is unauthorized for tool '{tool_name}'.")

    try:
        validated_args = spec.args_schema.model_validate(raw_arguments or {})
    except ValidationError as exc:
        rec = record_tool_audit(
            db,
            conversation_id=conversation_id,
            message_id=message_id,
            user=user,
            agent_name=agent_name,
            tool_name=tool_name,
            read_or_write=spec.read_or_write,
            arguments=raw_arguments,
            status="failed",
            error_message="Argument schema validation failed.",
        )
        db.commit()
        raise ToolExecutionError(f"Invalid arguments for '{tool_name}': {exc}") from exc

    if spec.requires_confirmation and not approved:
        rec = record_tool_audit(
            db,
            conversation_id=conversation_id,
            message_id=message_id,
            user=user,
            agent_name=agent_name,
            tool_name=tool_name,
            read_or_write=spec.read_or_write,
            arguments=validated_args.model_dump(mode="json"),
            status="denied",
            error_message="Write tool requires explicit user confirmation.",
        )
        db.commit()
        raise ToolPermissionError(f"Tool '{tool_name}' requires human confirmation before execution.")

    try:
        raw_result = spec.handler(db, user, validated_args)
        duration = int((time.perf_counter() - t0) * 1000)
        scrubbed = scrub_dict(raw_result)
        rec = record_tool_audit(
            db,
            conversation_id=conversation_id,
            message_id=message_id,
            user=user,
            agent_name=agent_name,
            tool_name=tool_name,
            read_or_write=spec.read_or_write,
            arguments=validated_args.model_dump(mode="json"),
            status="completed",
            idempotency_key=idempotency_key,
            result_summary=scrubbed if isinstance(scrubbed, dict) else {"value": scrubbed},
            duration_ms=duration,
        )
        db.commit()
        db.refresh(rec)
        return scrubbed, rec
    except ToolPermissionError as exc:
        duration = int((time.perf_counter() - t0) * 1000)
        record_tool_audit(
            db,
            conversation_id=conversation_id,
            message_id=message_id,
            user=user,
            agent_name=agent_name,
            tool_name=tool_name,
            read_or_write=spec.read_or_write,
            arguments=validated_args.model_dump(mode="json"),
            status="denied",
            idempotency_key=idempotency_key,
            error_message=str(exc),
            duration_ms=duration,
        )
        db.commit()
        raise
    except Exception as exc:
        duration = int((time.perf_counter() - t0) * 1000)
        safe_msg = scrub_dict(str(exc))
        record_tool_audit(
            db,
            conversation_id=conversation_id,
            message_id=message_id,
            user=user,
            agent_name=agent_name,
            tool_name=tool_name,
            read_or_write=spec.read_or_write,
            arguments=validated_args.model_dump(mode="json"),
            status="failed",
            idempotency_key=idempotency_key,
            error_message=str(safe_msg)[:290],
            duration_ms=duration,
        )
        db.commit()
        raise ToolExecutionError(f"Tool '{tool_name}' failed: {safe_msg}") from exc
