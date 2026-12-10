"""Central Multi-Agent Orchestrator with Confirmation Gates & Local Fallback."""

from __future__ import annotations

import logging
import re
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from app.agents.knowledge.retriever import retrieve_knowledge
from app.agents.safety import (
    AGENT_ALLOWED_ROLES,
    build_idempotency_key,
    detect_prompt_injection,
    redact_sensitive_text,
    scrub_dict,
    wrap_untrusted_data,
)
from app.agents.schemas import (
    AgentChatRequest,
    AgentChatResponse,
    AgentPlanStep,
    ApprovalDecisionResponse,
    KnowledgeCitation,
    PendingApprovalItem,
    ToolExecutionSummary,
)
from app.agents.specialists import (
    SPECIALIST_AGENTS,
    classify_intent_and_agent,
    extract_entity_hints,
)
from app.agents.tools import (
    TOOL_REGISTRY,
    ToolExecutionError,
    ToolPermissionError,
    execute_tool_guarded,
)
from app.ai.base import AIServiceError
from app.ai.local_client import LocalAIClient
from app.config import settings
from app.models.agent import (
    AgentApprovalRequest,
    AgentConversation,
    AgentMessage,
    AgentToolExecution,
)
from app.models.user import User
from app.services.audit_service import log_event

logger = logging.getLogger("opportunity.agents.orchestrator")


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _as_aware_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _select_read_tools(
    *,
    agent: str,
    intent: str,
    role: str,
    message: str,
    hints: dict[str, Any],
) -> list[tuple[str, dict[str, Any], str]]:
    """Builds bounded ordered list of read tool invocations for the turn."""
    q = (message or "").lower()
    planned: list[tuple[str, dict[str, Any], str]] = []

    if agent == "website" or intent == "navigate_platform":
        planned.append(("get_navigation_target", {"goal": message[:150]}, "Resolve permitted page routes"))

    if role == "student":
        if agent in ("learning", "academic"):
            if "today" in q or "drill" in q:
                planned.append(("get_my_today_drill", {}, "Fetch Today's Drill summary"))
            if "concept_id" in hints:
                planned.append(("get_concept_pedagogy_guide", {"concept_id": hints["concept_id"]}, f"Load 4-tier pedagogy for {hints['concept_id']}"))
                if "prerequisite" in q or "missing" in q or "gap" in q:
                    planned.append(("diagnose_my_prerequisites", {"concept_id": hints["concept_id"]}, "Check prerequisite gaps"))
            elif "week_number" in hints and "day_number" in hints:
                planned.append(("get_curriculum_day_detail", {"week_number": hints["week_number"], "day_number": hints["day_number"]}, "Inspect curriculum day"))
            else:
                planned.append(("get_my_learning_path", {}, "Load student learning path"))
                if "mastery" in q or "cui" in q or "review" in q or "weak" in q:
                    planned.append(("get_my_mastery_and_reviews", {}, "Inspect mastery & spaced reviews"))
        elif agent == "data":
            planned.append(("get_my_profile_summary", {}, "Load student profile & streak"))
            planned.append(("get_my_mastery_and_reviews", {}, "Load CUI mastery & review queue"))
            if "project" in q or "credential" in q or "portfolio" in q:
                planned.append(("get_my_projects_and_credentials", {}, "Load project & credential records"))
            if "recruitment" in q or "placement" in q or "interview" in q or "resume" in q:
                planned.append(("get_my_recruitment_prep_status", {}, "Load recruitment hub status"))
        elif agent == "developer":
            planned.append(("explain_my_task_or_error", {"error_message": message[:500]}, "Diagnose error against sandbox/API taxonomy"))
        elif agent == "automation":
            planned.append(("get_my_mastery_and_reviews", {}, "Inspect mastery & remediation queue"))
            planned.append(("get_my_today_drill", {}, "Check Today's Drill state"))

    elif role == "college_admin":
        # Check cross-college override attempt early
        if "college_id" in hints and hints["college_id"] != 0:
            req_cid = hints["college_id"]
        else:
            req_cid = None
        if agent == "administration":
            planned.append(("get_college_profile_and_code", {"college_id": req_cid}, "Load own-college profile & count"))
            planned.append(("list_college_cohort_requests", {"college_id": req_cid}, "List college cohorts & requests"))
            if "idea" in q or "report" in q:
                planned.append(("list_college_idea_reports", {"college_id": req_cid}, "List college idea moderation reports"))
        elif agent == "data":
            planned.append(("get_college_cohort_health", {"college_id": req_cid}, "Load cohort health KPIs"))
            if "weak" in q or "bottleneck" in q:
                planned.append(("get_college_weak_concepts", {"college_id": req_cid}, "Analyze weak concept bottlenecks"))
            if "risk" in q:
                planned.append(("get_college_at_risk_students", {"college_id": req_cid}, "Identify at-risk learners"))
            if "placement" in q or "readiness" in q:
                planned.append(("get_college_placement_readiness", {"college_id": req_cid}, "Summarize placement readiness"))
        elif agent == "security":
            planned.append(("list_college_idea_reports", {"college_id": req_cid}, "Check college moderation reports"))
        elif agent == "academic":
            planned.append(("get_college_weak_concepts", {"college_id": req_cid}, "Inspect domain concept bottlenecks"))
        elif agent == "automation":
            planned.append(("get_college_cohort_health", {"college_id": req_cid}, "Inspect cohort health"))
            planned.append(("list_college_cohort_requests", {"college_id": req_cid}, "Inspect pending cohort requests"))

    elif role == "head_admin":
        if agent == "security":
            planned.append(("get_security_posture_summary", {}, "Inspect platform security posture"))
            planned.append(("list_audit_logs_summary", {"page_size": 10}, "Query recent immutable audit logs"))
        elif agent == "administration":
            planned.append(("list_pending_platform_approvals", {}, "List pending cohort, checkpoint & HR approvals"))
            if "college" in q:
                if "college_id" in hints:
                    planned.append(("inspect_any_college_analytics", {"college_id": hints["college_id"]}, f"Inspect college #{hints['college_id']}"))
                else:
                    planned.append(("list_colleges_and_admins", {}, "List colleges and admin directory"))
            if "domain_id" in hints or "syllabus" in q or "publish" in q:
                planned.append(("get_syllabus_domain_progress", {"domain_id": hints.get("domain_id", 2)}, "Inspect domain syllabus readiness"))
        elif agent == "data":
            if "college_id" in hints:
                planned.append(("inspect_any_college_analytics", {"college_id": hints["college_id"]}, f"Inspect college #{hints['college_id']} analytics"))
            else:
                planned.append(("get_platform_overview_and_health", {}, "Load cross-college overview & health"))
        elif agent == "academic":
            planned.append(("get_syllabus_domain_progress", {"domain_id": hints.get("domain_id", 2)}, "Inspect domain syllabus progress"))
            if "test" in q or "diagnostic" in q:
                planned.append(("list_diagnostic_test_sets", {}, "Inspect diagnostic test sets"))
        elif agent == "developer":
            planned.append(("get_platform_overview_and_health", {}, "Check backend telemetry & health"))
        elif agent == "learning" and "concept_id" in hints:
            planned.append(("get_concept_pedagogy_guide", {"concept_id": hints["concept_id"]}, "Inspect curated pedagogy"))
        elif agent == "automation":
            planned.append(("list_pending_platform_approvals", {}, "Inspect approval backlog"))
            planned.append(("get_platform_overview_and_health", {}, "Check system health"))

    max_tools = max(1, settings.AGENT_MAX_STEPS - 2)
    return planned[:max_tools]


def _detect_pending_write_proposal(
    *,
    message: str,
    role: str,
    mode: str,
    hints: dict[str, Any],
) -> tuple[str | None, dict[str, Any], str, str] | None:
    """Detects whether execute-mode message maps to a confirmation-gated write tool.

    Returns (tool_name, args, impact_summary, clarification_prompt) or None.
    """
    if mode != "execute":
        return None
    q = (message or "").lower()

    if role == "student":
        if "spaced review" in q or ("schedule" in q and "review" in q):
            cid = hints.get("concept_id")
            if not cid:
                return (
                    None,
                    {},
                    "",
                    "To schedule a spaced review, please include the target `concept_id` (for example `d2_w1d1_c1`).",
                )
            return (
                "schedule_spaced_review_item",
                {"concept_id": cid, "recall_score": 0.75},
                f"Schedule an Ebbinghaus spaced retrieval review for concept `{cid}`.",
                "",
            )
        if "rollover" in q or "next semester" in q:
            return (
                "trigger_student_semester_rollover",
                {},
                "Attempt multi-semester rollover to unlock your next eligible semester set.",
                "",
            )

    if role == "college_admin":
        if "reschedule" in q and "checkpoint" in q:
            cp_id = hints.get("checkpoint_id")
            new_date = hints.get("date")
            if not cp_id or not new_date:
                return (
                    None,
                    {},
                    "",
                    "To reschedule a checkpoint, please specify both `checkpoint <id>` and a date (`YYYY-MM-DD`).",
                )
            return (
                "reschedule_college_checkpoint",
                {
                    "checkpoint_id": cp_id,
                    "new_scheduled_date": new_date,
                    "reason": "Rescheduled by College Admin via OpportunityAI Agent",
                },
                f"Reschedule checkpoint #{cp_id} to {new_date} for your college cohort.",
                "",
            )
        if "create cohort" in q or ("request" in q and "cohort" in q):
            dom_id = hints.get("domain_id")
            start_d = hints.get("date")
            if not dom_id or not start_d:
                return (
                    None,
                    {},
                    "",
                    "To request a cohort start, please specify `domain <id>` and proposed start date (`YYYY-MM-DD`).",
                )
            return (
                "create_cohort_start_request",
                {"domain_id": dom_id, "duration_months": 6, "proposed_start_date": start_d},
                f"Submit a 6-month cohort start request for domain #{dom_id} starting {start_d}.",
                "",
            )

    if role == "head_admin":
        if ("approve" in q or "reject" in q) and "concept" in q and "concept_id" in hints:
            decision = "reject" if "reject" in q else "approve"
            return (
                "approve_or_reject_syllabus_concept",
                {
                    "concept_id": hints["concept_id"],
                    "decision": decision,
                    "note": "Reviewed via Head Admin Agent Workspace",
                },
                f"{decision.capitalize()} curriculum concept `{hints['concept_id']}`.",
                "",
            )
        if "publish week" in q:
            m_wid = re.search(r"\bweek\s*(?:id\s*)?#?(\d+)\b", message, re.IGNORECASE)
            if not m_wid:
                return (None, {}, "", "Please specify the numeric `week_id` to validate and publish.")
            wid = int(m_wid.group(1))
            return (
                "publish_validated_week",
                {"week_id": wid},
                f"Validate and publish curriculum week ID #{wid}.",
                "",
            )
        if ("activate" in q or "deactivate" in q) and "college_id" in hints:
            new_st = "inactive" if "deactivate" in q else "active"
            return (
                "toggle_college_status",
                {
                    "college_id": hints["college_id"],
                    "new_status": new_st,
                    "reason": "Status updated via Head Admin Agent",
                },
                f"Set college #{hints['college_id']} status to `{new_st}`.",
                "",
            )

    return None


def _build_deterministic_reply(
    *,
    user: User,
    agent_id: str,
    intent: str,
    mode: str,
    tool_outputs: list[tuple[str, dict[str, Any]]],
    citations: list[KnowledgeCitation],
    pending_approval: PendingApprovalItem | None,
    clarification_prompt: str,
    safety_notices: list[str],
    denied_errors: list[str],
) -> str:
    lines: list[str] = []
    if safety_notices:
        lines.append("**Security Guardrail Notice:** " + " ".join(safety_notices))
    if denied_errors:
        lines.append("**Access Boundary Enforced:** " + "; ".join(denied_errors))
    if clarification_prompt:
        lines.append(f"**Clarification Needed:** {clarification_prompt}")

    if tool_outputs:
        lines.append("### Verified Platform Data")
        for tname, res in tool_outputs:
            lines.append(f"- **`{tname}`**: `{_summarize_dict(res)}`")

    if pending_approval:
        lines.append(
            f"### Confirmation Required\n"
            f"Proposed action **`{pending_approval.tool_name}`** is staged and will not mutate any records until you click **Confirm Action**.\n"
            f"- Impact: {pending_approval.impact_summary}"
        )

    if citations:
        lines.append("### Verified Platform References")
        for c in citations[:3]:
            lines.append(f"- **{c.title}** (`{c.source_path}`): {c.excerpt[:220]}")

    if not tool_outputs and not citations and not clarification_prompt and not denied_errors:
        spec = SPECIALIST_AGENTS.get(agent_id)
        lines.append(
            f"**{spec.name if spec else 'OpportunityAI Agent'}** (`{mode}` mode) is ready for your `{user.role}` workspace. "
            "Ask about a curriculum concept, your mastery progress, an application error, navigation, or an authorized workflow."
        )

    return "\n\n".join(lines)


def _summarize_dict(d: dict[str, Any]) -> str:
    parts: list[str] = []
    for k, v in list(d.items())[:7]:
        if isinstance(v, (dict, list)):
            size = len(v)
            parts.append(f"{k}={size} item(s)" if isinstance(v, list) else f"{k}={{...}}")
        else:
            parts.append(f"{k}={v}")
    return ", ".join(parts) if parts else "ok"


def _synthesize_with_local_llm(
    *,
    user: User,
    agent_id: str,
    intent: str,
    user_message: str,
    tool_outputs: list[tuple[str, dict[str, Any]]],
    citations: list[KnowledgeCitation],
    pending_approval: PendingApprovalItem | None,
) -> tuple[str, str]:
    """Attempts bounded local Ollama synthesis; falls back deterministically on offline/timeout."""
    client = LocalAIClient()
    health = client.probe_health(probe_timeout=0.8)
    if health.degraded_mode or not health.reachable:
        return "", "deterministic_fallback"

    spec = SPECIALIST_AGENTS[agent_id]
    context_blocks: list[str] = []
    for tname, payload in tool_outputs[:3]:
        context_blocks.append(f"[VERIFIED TOOL {tname}]\n{str(payload)[:900]}")
    for c in citations[:3]:
        context_blocks.append(f"[VERIFIED DOC {c.source_path} :: {c.title}]\n{c.excerpt[:400]}")
    if pending_approval:
        context_blocks.append(
            f"[STAGED APPROVAL PENDING USER CLICK]\ntool={pending_approval.tool_name} impact={pending_approval.impact_summary}"
        )

    joined_context = "\n\n".join(context_blocks)[:2800]
    prompt = (
        f"Authenticated User Role: {user.role} (Intent: {intent}).\n"
        f"{wrap_untrusted_data('user_query', user_message, max_len=800)}\n\n"
        f"Verified Context:\n{joined_context}\n\n"
        "Instructions: Answer concisely in clear markdown. Separate Verified Facts from Suggestions. "
        "Never invent routes, tables, APIs, secrets, or claim write actions executed when an approval is still pending."
    )
    try:
        text_out, _ = client.generate_text(spec.system_role_prompt, prompt, max_tokens=520)
        return redact_sensitive_text(text_out), "local_llm"
    except AIServiceError as exc:
        logger.info("Local LLM synthesis skipped (%s); using deterministic fallback.", exc)
        return "", "deterministic_fallback"


def run_agent_turn(db: Session, user: User, req: AgentChatRequest) -> AgentChatResponse:
    if user.role not in AGENT_ALLOWED_ROLES:
        raise ToolPermissionError(
            f"Role '{user.role}' is not authorized to use the OpportunityAI Agent System."
        )

    # 1. Load or create owner-bound conversation
    if req.conversation_id:
        conv = db.get(AgentConversation, req.conversation_id)
        if not conv or conv.user_id != user.id:
            raise ToolPermissionError("Conversation not found or unauthorized.")
    else:
        conv = AgentConversation(
            id=str(uuid.uuid4()),
            user_id=user.id,
            college_id=user.college_id,
            role_snapshot=user.role,
            title=redact_sensitive_text(req.message.strip())[:80] or "Assistant Session",
            active_agent=req.selected_agent,
        )
        db.add(conv)
        db.flush()

    # 2. Record user message
    user_msg = AgentMessage(
        conversation_id=conv.id,
        sender="user",
        mode=req.mode,
        content=redact_sensitive_text(req.message),
        sources_json=[],
        plan_steps_json=[],
        metadata_json={"current_route": req.current_route},
    )
    db.add(user_msg)
    db.flush()

    safety_notices: list[str] = []
    injection_hits = detect_prompt_injection(req.message)
    intent, agent_id = classify_intent_and_agent(
        message=req.message,
        role=user.role,
        selected_agent=req.selected_agent,
        mode=req.mode,
        current_route=req.current_route,
    )
    hints = extract_entity_hints(req.message)
    if isinstance(req.context, dict):
        for k in ("concept_id", "domain_id", "college_id", "checkpoint_id", "week_number", "day_number"):
            if k in req.context and k not in hints:
                hints[k] = req.context[k]

    plan_steps: list[AgentPlanStep] = []
    tool_executions: list[ToolExecutionSummary] = []
    tool_outputs: list[tuple[str, dict[str, Any]]] = []
    denied_errors: list[str] = []
    citations: list[KnowledgeCitation] = []
    pending_approval_item: PendingApprovalItem | None = None
    clarification_prompt = ""
    suggested_routes: list[dict[str, str]] = []

    if injection_hits:
        agent_id = "security"
        intent = "security_inquiry"
        safety_notices.append(
            "Request matched restricted action patterns (override, secret extraction, raw SQL/shell, or Pilot boundary). Execution blocked."
        )
        plan_steps.append(AgentPlanStep(
            step_index=1,
            title="Security Boundary Gate",
            agent="security",
            status="failed",
            summary="Blocked unsafe or out-of-scope instruction pattern.",
        ))
    else:
        # 3. Permission-filtered RAG search
        spec = SPECIALIST_AGENTS[agent_id]
        citations = retrieve_knowledge(db, req.message, user.role, limit=4)
        plan_steps.append(AgentPlanStep(
            step_index=1,
            title="Retrieve Permission-Filtered Knowledge",
            agent=agent_id,
            tool_name="search_platform_knowledge",
            status="completed",
            summary=f"Retrieved {len(citations)} verified reference(s).",
        ))

        # 4. Bounded read-tool execution
        planned_reads = _select_read_tools(
            agent=agent_id,
            intent=intent,
            role=user.role,
            message=req.message,
            hints=hints,
        )
        step_no = 2
        for tool_name, raw_args, title in planned_reads:
            if step_no > settings.AGENT_MAX_STEPS:
                plan_steps.append(AgentPlanStep(
                    step_index=step_no,
                    title=title,
                    agent=agent_id,
                    tool_name=tool_name,
                    status="skipped",
                    summary="Skipped due to AGENT_MAX_STEPS bound.",
                ))
                step_no += 1
                continue
            try:
                out, exec_rec = execute_tool_guarded(
                    db,
                    user=user,
                    conversation_id=conv.id,
                    message_id=user_msg.id,
                    agent_name=agent_id,
                    tool_name=tool_name,
                    raw_arguments=raw_args,
                    approved=False,
                )
                tool_outputs.append((tool_name, out))
                if tool_name == "get_navigation_target" and isinstance(out.get("matches"), list):
                    suggested_routes = out["matches"]
                tool_executions.append(ToolExecutionSummary(
                    id=exec_rec.id,
                    tool_name=tool_name,
                    agent_name=agent_id,
                    read_or_write="read",
                    status="completed",
                    duration_ms=exec_rec.duration_ms,
                    summary=out,
                    created_at=exec_rec.created_at,
                ))
                plan_steps.append(AgentPlanStep(
                    step_index=step_no,
                    title=title,
                    agent=agent_id,
                    tool_name=tool_name,
                    status="completed",
                    latency_ms=exec_rec.duration_ms,
                ))
            except ToolPermissionError as exc:
                denied_errors.append(str(exc))
                tool_executions.append(ToolExecutionSummary(
                    tool_name=tool_name,
                    agent_name=agent_id,
                    read_or_write="read",
                    status="denied",
                    error_message=str(exc),
                ))
                plan_steps.append(AgentPlanStep(
                    step_index=step_no,
                    title=title,
                    agent=agent_id,
                    tool_name=tool_name,
                    status="failed",
                    summary=str(exc),
                ))
            except ToolExecutionError as exc:
                plan_steps.append(AgentPlanStep(
                    step_index=step_no,
                    title=title,
                    agent=agent_id,
                    tool_name=tool_name,
                    status="failed",
                    summary=str(exc),
                ))
            step_no += 1

        # 5. Human-in-the-loop write staging (Execute mode)
        write_proposal = _detect_pending_write_proposal(
            message=req.message, role=user.role, mode=req.mode, hints=hints
        )
        if write_proposal:
            w_tool, w_args, impact, clar = write_proposal
            if clar:
                clarification_prompt = clar
            elif w_tool and w_tool in TOOL_REGISTRY:
                idem_key = build_idempotency_key(user.id, w_tool, w_args)
                existing_ap = db.execute(
                    select(AgentApprovalRequest).where(
                        AgentApprovalRequest.idempotency_key == idem_key,
                        AgentApprovalRequest.status == "pending",
                    )
                ).scalar_one_or_none()
                if existing_ap and _as_aware_utc(existing_ap.expires_at) > _utc_now():
                    ap = existing_ap
                else:
                    if existing_ap:
                        existing_ap.idempotency_key = f"{idem_key}_{uuid.uuid4().hex[:6]}"
                    ap = AgentApprovalRequest(
                        id=str(uuid.uuid4()),
                        conversation_id=conv.id,
                        user_id=user.id,
                        role=user.role,
                        college_id=user.college_id,
                        agent_name=agent_id,
                        tool_name=w_tool,
                        arguments_json=scrub_dict(w_args),
                        impact_summary=impact,
                        idempotency_key=idem_key,
                        status="pending",
                        expires_at=_utc_now() + timedelta(minutes=10),
                    )
                    db.add(ap)
                    db.flush()

                pending_approval_item = PendingApprovalItem(
                    id=ap.id,
                    tool_name=ap.tool_name,
                    agent_name=ap.agent_name,
                    impact_summary=ap.impact_summary,
                    arguments=ap.arguments_json,
                    idempotency_key=ap.idempotency_key,
                    status=ap.status,
                    expires_at=ap.expires_at,
                )
                plan_steps.append(AgentPlanStep(
                    step_index=step_no,
                    title=f"Await User Approval: {w_tool}",
                    agent=agent_id,
                    tool_name=w_tool,
                    status="awaiting_approval",
                    summary=impact,
                ))

    # 6. Synthesize response (Local LLM if available, else crisp deterministic synthesis)
    llm_reply, runtime_mode = (
        ("", "deterministic_fallback")
        if (injection_hits or denied_errors or clarification_prompt)
        else _synthesize_with_local_llm(
            user=user,
            agent_id=agent_id,
            intent=intent,
            user_message=req.message,
            tool_outputs=tool_outputs,
            citations=citations,
            pending_approval=pending_approval_item,
        )
    )
    final_reply = llm_reply or _build_deterministic_reply(
        user=user,
        agent_id=agent_id,
        intent=intent,
        mode=req.mode,
        tool_outputs=tool_outputs,
        citations=citations,
        pending_approval=pending_approval_item,
        clarification_prompt=clarification_prompt,
        safety_notices=safety_notices,
        denied_errors=denied_errors,
    )

    response_mode = "approval_required" if pending_approval_item else req.mode
    assistant_msg = AgentMessage(
        conversation_id=conv.id,
        sender="assistant",
        agent_used=agent_id,
        intent=intent,
        mode=response_mode,
        content=final_reply,
        sources_json=[c.model_dump(mode="json") for c in citations],
        plan_steps_json=[s.model_dump(mode="json") for s in plan_steps],
        metadata_json={
            "runtime_mode": runtime_mode,
            "safety_notices": safety_notices,
            "suggested_routes": suggested_routes,
        },
    )
    db.add(assistant_msg)
    conv.active_agent = agent_id
    conv.updated_at = _utc_now()
    db.commit()
    db.refresh(assistant_msg)

    return AgentChatResponse(
        conversation_id=conv.id,
        message_id=assistant_msg.id,
        agent_used=agent_id,
        intent=intent,
        mode=response_mode,
        runtime_mode=runtime_mode,
        reply=final_reply,
        clarification_needed=bool(clarification_prompt),
        suggested_routes=suggested_routes,
        plan_steps=plan_steps,
        tool_executions=tool_executions,
        pending_approval=pending_approval_item,
        citations=citations,
        safety_notices=safety_notices,
    )


def confirm_approval_request(
    db: Session,
    *,
    user: User,
    approval_id: str,
    note: str | None = None,
) -> ApprovalDecisionResponse:
    ap = db.get(AgentApprovalRequest, approval_id)
    if not ap or ap.user_id != user.id:
        raise ToolPermissionError("Approval request not found or unauthorized.")
    if ap.role != user.role or ap.college_id != user.college_id:
        raise ToolPermissionError("User role/tenant context changed; approval invalid.")

    # Idempotency: return prior result if already executed
    if ap.status == "confirmed":
        return ApprovalDecisionResponse(
            approval_id=ap.id,
            status="confirmed",
            tool_name=ap.tool_name,
            execution_result=ap.execution_result_json or {},
            message="Action already confirmed and executed previously (idempotent replay).",
        )
    if ap.status != "pending":
        raise ToolExecutionError(f"Approval request cannot be confirmed from status '{ap.status}'.")
    if _as_aware_utc(ap.expires_at) <= _utc_now():
        ap.status = "expired"
        ap.decided_at = _utc_now()
        db.commit()
        raise ToolExecutionError("Approval request expired. Please re-issue the request.")

    try:
        result, _ = execute_tool_guarded(
            db,
            user=user,
            conversation_id=ap.conversation_id,
            message_id=None,
            agent_name=ap.agent_name,
            tool_name=ap.tool_name,
            raw_arguments=ap.arguments_json,
            approved=True,
            idempotency_key=ap.idempotency_key,
        )
        ap.status = "confirmed"
        ap.decided_at = _utc_now()
        ap.execution_result_json = scrub_dict(result)
        db.commit()
        if user.role in ("college_admin", "head_admin"):
            log_event(
                db,
                action=f"agent_confirmed_{ap.tool_name}",
                actor_user=user,
                target_college_id=user.college_id,
                details={"approval_id": ap.id, "note": note or ""},
            )
        return ApprovalDecisionResponse(
            approval_id=ap.id,
            status="confirmed",
            tool_name=ap.tool_name,
            execution_result=ap.execution_result_json or {},
            message=f"Confirmed and executed `{ap.tool_name}`.",
        )
    except Exception as exc:
        ap.status = "failed"
        ap.decided_at = _utc_now()
        ap.execution_result_json = {"error": str(scrub_dict(str(exc)))[:280]}
        db.commit()
        raise


def cancel_approval_request(
    db: Session,
    *,
    user: User,
    approval_id: str,
    note: str | None = None,
) -> ApprovalDecisionResponse:
    ap = db.get(AgentApprovalRequest, approval_id)
    if not ap or ap.user_id != user.id:
        raise ToolPermissionError("Approval request not found or unauthorized.")
    if ap.status != "pending":
        return ApprovalDecisionResponse(
            approval_id=ap.id,
            status=ap.status,
            tool_name=ap.tool_name,
            execution_result=ap.execution_result_json or {},
            message=f"Approval is already `{ap.status}`.",
        )
    ap.status = "cancelled"
    ap.decided_at = _utc_now()
    ap.execution_result_json = {"cancelled_note": note or "Cancelled by user"}
    db.commit()
    return ApprovalDecisionResponse(
        approval_id=ap.id,
        status="cancelled",
        tool_name=ap.tool_name,
        execution_result=ap.execution_result_json,
        message=f"Cancelled `{ap.tool_name}` cleanly; no records were modified.",
    )
