"""Head Admin-only platform governance, security, audit, and syllabus tools."""

from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.agents.safety import scrub_dict
from app.agents.tools.registry import ToolSpec, register_tool
from app.ai.local_client import LocalAIClient
from app.config import settings
from app.models.company import HRAccessRequest
from app.models.curriculum import Concept, CurriculumWeek
from app.models.domain import Domain
from app.models.question import TestSet
from app.models.user import User
from app.schemas.cohort import CohortRequestApprove
from app.services import cohort_service, college_service, diagnostic_service, recruitment_service, review_publish_service
from app.services.audit_service import list_audit_logs, log_event

_HEAD_ADMIN_ONLY = frozenset({"head_admin"})


class EmptyHeadArgs(BaseModel):
    pass


class AuditLogQueryArgs(BaseModel):
    action: str | None = Field(default=None, max_length=64)
    college_id: int | None = Field(default=None, ge=1)
    search: str | None = Field(default=None, max_length=80)
    page_size: int = Field(default=15, ge=1, le=50)


class InspectCollegeArgs(BaseModel):
    college_id: int = Field(..., ge=1)


class DomainProgressArgs(BaseModel):
    domain_id: int = Field(..., ge=1)


class ReviewCohortOrCheckpointArgs(BaseModel):
    target_type: Literal["cohort_request", "checkpoint"]
    target_id: int = Field(..., ge=1)
    decision: Literal["approve", "reject"]
    note: str = Field(..., min_length=3, max_length=300)
    approved_start_date: str | None = Field(default=None, max_length=32)


class ReviewHRArgs(BaseModel):
    request_id: int = Field(..., ge=1)
    decision: Literal["approve", "reject"]
    notes: str = Field(default="", max_length=300)


class ReviewConceptArgs(BaseModel):
    concept_id: str = Field(..., min_length=2, max_length=120)
    decision: Literal["approve", "reject"]
    note: str | None = Field(default=None, max_length=300)


class PublishWeekArgs(BaseModel):
    week_id: int = Field(..., ge=1)


class ToggleCollegeStatusArgs(BaseModel):
    college_id: int = Field(..., ge=1)
    new_status: Literal["active", "inactive"]
    reason: str = Field(..., min_length=3, max_length=300)


def _handle_platform_overview(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    ov = college_service.get_head_admin_overview(db)
    hl = college_service.get_head_admin_system_health(db)
    return {
        "overview": ov.model_dump(mode="json") if hasattr(ov, "model_dump") else dict(ov),
        "health": hl.model_dump(mode="json") if hasattr(hl, "model_dump") else dict(hl),
    }


def _handle_list_colleges_admins(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    colleges = college_service.list_colleges(db)
    admins = db.execute(select(User).where(User.role == "college_admin")).scalars().all()
    return {
        "colleges": colleges[:30],
        "college_admins": [
            {
                "id": a.id,
                "email": a.email,
                "full_name": a.full_name,
                "college_id": a.college_id,
                "is_active": a.is_active,
            }
            for a in admins[:40]
        ],
    }


def _handle_inspect_any_college(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    parsed = InspectCollegeArgs.model_validate(args)
    res = college_service.get_college_tpo_analytics(db, parsed.college_id)
    log_event(
        db,
        action="head_admin_agent_college_view",
        actor_user=user,
        target_college_id=parsed.college_id,
    )
    return res.model_dump(mode="json") if hasattr(res, "model_dump") else dict(res)


def _handle_list_audit_logs(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    parsed = AuditLogQueryArgs.model_validate(args)
    rows, total = list_audit_logs(
        db,
        page=1,
        page_size=parsed.page_size,
        action=parsed.action,
        college_id=parsed.college_id,
        search=parsed.search,
    )
    return {
        "total": total,
        "items": [
            {
                "id": r.id,
                "action": r.action,
                "actor_email": r.actor_email,
                "actor_role": r.actor_role,
                "target_college_id": r.target_college_id,
                "details": scrub_dict(r.details_json),
                "created_at": str(r.created_at),
            }
            for r in rows
        ],
    }


def _handle_security_posture(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    active_ha = db.execute(
        select(func.count(User.id)).where(User.role == "head_admin", User.is_active == True)  # noqa: E712
    ).scalar() or 0
    inactive_ha = db.execute(
        select(func.count(User.id)).where(User.role == "head_admin", User.is_active == False)  # noqa: E712
    ).scalar() or 0
    local_health = LocalAIClient().probe_health(probe_timeout=1.5)
    return {
        "environment": settings.ENVIRONMENT,
        "ai_mock_mode": bool(settings.AI_MOCK_MODE),
        "gemini_key_configured": bool((settings.GEMINI_API_KEY or "").strip()),
        "allow_unsafe_host_execution": bool(settings.ALLOW_UNSAFE_HOST_EXECUTION),
        "allow_draft_content": bool(settings.ALLOW_DRAFT_CONTENT),
        "active_head_admins": int(active_ha),
        "inactive_head_admins": int(inactive_ha),
        "local_ai_reachable": local_health.reachable,
        "local_ai_provider": local_health.provider,
        "local_ai_model": local_health.active_model,
    }


def _handle_syllabus_progress(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    parsed = DomainProgressArgs.model_validate(args)
    dom = db.get(Domain, parsed.domain_id)
    if not dom:
        raise ValueError(f"Domain {parsed.domain_id} not found.")
    total_weeks = db.execute(select(func.count(CurriculumWeek.id)).where(CurriculumWeek.domain_id == dom.id)).scalar() or 0
    published_weeks = db.execute(select(func.count(CurriculumWeek.id)).where(CurriculumWeek.domain_id == dom.id, CurriculumWeek.status == "published")).scalar() or 0
    readiness = review_publish_service.validate_domain_publish_readiness(db, dom.id)
    return {
        "domain_id": dom.id,
        "domain_name": dom.name,
        "total_weeks": int(total_weeks),
        "published_weeks": int(published_weeks),
        "publish_readiness": readiness,
    }


def _handle_pending_approvals(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    cohort_reqs, _ = cohort_service.list_cohort_requests(db, status_filter="requested")
    pending_cps = cohort_service.list_pending_checkpoint_approvals(db)
    pending_hr = db.execute(
        select(HRAccessRequest).where(HRAccessRequest.status == "pending")
    ).scalars().all()
    return {
        "cohort_requests": [{"id": r.id, "college_id": r.college_id, "domain_id": r.domain_id} for r in cohort_reqs[:20]],
        "checkpoint_approvals": [{"id": cp.id, "college_id": cp.college_id, "checkpoint_index": cp.checkpoint_index} for cp in pending_cps[:20]],
        "hr_requests": [{"id": h.id, "company_name": h.company_name, "hr_name": h.hr_name} for h in pending_hr[:20]],
    }


def _handle_list_test_sets(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    sets = db.execute(select(TestSet)).scalars().all()
    out = []
    for ts in sets:
        valid, all_approved, _, errors = diagnostic_service.validate_test_set_composition(db, ts)
        out.append({
            "id": ts.id,
            "domain_id": ts.domain_id,
            "name": ts.name,
            "status": ts.status,
            "valid_30_grid": valid,
            "all_approved": all_approved,
            "errors": errors[:3],
        })
    return {"test_sets": out}


def _handle_review_cohort_or_cp(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    parsed = ReviewCohortOrCheckpointArgs.model_validate(args)
    if parsed.target_type == "cohort_request":
        if parsed.decision == "approve":
            from datetime import date
            start_d = date.fromisoformat(parsed.approved_start_date) if parsed.approved_start_date else date.today()
            req = cohort_service.approve_cohort_request(
                db, parsed.target_id, CohortRequestApprove(approved_start_date=start_d, head_admin_note=parsed.note), user
            )
            return {"updated": True, "type": "cohort_request", "id": req.id, "status": req.status}
        req = cohort_service.reject_cohort_request(db, parsed.target_id, parsed.note, user)
        return {"updated": True, "type": "cohort_request", "id": req.id, "status": req.status}
    if parsed.decision == "approve":
        cp = cohort_service.approve_checkpoint(db, parsed.target_id, parsed.note, user)
    else:
        cp = cohort_service.reject_checkpoint(db, parsed.target_id, parsed.note, user)
    return {"updated": True, "type": "checkpoint", "id": cp.id, "approval_status": cp.approval_status}


def _handle_review_hr(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    parsed = ReviewHRArgs.model_validate(args)
    if parsed.decision == "approve":
        res = recruitment_service.approve_hr_request(db, parsed.request_id, user, admin_notes=parsed.notes)
    else:
        res = recruitment_service.reject_hr_request(db, parsed.request_id, user, admin_notes=parsed.notes or "Rejected by Head Admin")
    return {"updated": True, "request_id": parsed.request_id, "decision": parsed.decision, "status": getattr(res, "status", parsed.decision)}


def _handle_review_concept(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    parsed = ReviewConceptArgs.model_validate(args)
    if parsed.decision == "approve":
        return review_publish_service.approve_concept(db, parsed.concept_id, actor_user=user, note=parsed.note)
    return review_publish_service.reject_concept(db, parsed.concept_id, actor_user=user, note=parsed.note or "Needs revision")


def _handle_publish_week(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    parsed = PublishWeekArgs.model_validate(args)
    check = review_publish_service.validate_week_publish_readiness(db, parsed.week_id)
    if not check.get("ready", check.get("is_ready", False)):
        raise ValueError(f"Week {parsed.week_id} failed publish readiness validation.")
    return review_publish_service.publish_week(db, parsed.week_id, actor_user=user)


def _handle_toggle_college_status(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    parsed = ToggleCollegeStatusArgs.model_validate(args)
    college = college_service.get_college_by_id(db, parsed.college_id)
    if not college:
        raise ValueError(f"College {parsed.college_id} not found.")
    college.status = parsed.new_status
    db.commit()
    log_event(
        db,
        action="college_status_toggle",
        actor_user=user,
        target_college_id=college.id,
        details={"new_status": parsed.new_status, "reason": parsed.reason},
    )
    return {"updated": True, "college_id": college.id, "status": college.status}


register_tool(ToolSpec(
    name="get_platform_overview_and_health",
    description="Read cross-college Head Admin platform overview KPIs and system health metrics.",
    args_schema=EmptyHeadArgs,
    allowed_roles=_HEAD_ADMIN_ONLY,
    agents=("data", "developer"),
    read_or_write="read",
    requires_confirmation=False,
    timeout_seconds=4.0,
    handler=_handle_platform_overview,
))

register_tool(ToolSpec(
    name="list_colleges_and_admins",
    description="List registered colleges and college administrators (excludes credentials/hashes).",
    args_schema=EmptyHeadArgs,
    allowed_roles=_HEAD_ADMIN_ONLY,
    agents=("administration", "data"),
    read_or_write="read",
    requires_confirmation=False,
    timeout_seconds=4.0,
    handler=_handle_list_colleges_admins,
))

register_tool(ToolSpec(
    name="inspect_any_college_analytics",
    description="Audited Head Admin analytics inspection for a specific college ID.",
    args_schema=InspectCollegeArgs,
    allowed_roles=_HEAD_ADMIN_ONLY,
    agents=("data", "administration"),
    read_or_write="read",
    requires_confirmation=False,
    timeout_seconds=5.0,
    handler=_handle_inspect_any_college,
))

register_tool(ToolSpec(
    name="list_audit_logs_summary",
    description="Query immutable AuditLog records filtered by action, college_id, or search text.",
    args_schema=AuditLogQueryArgs,
    allowed_roles=_HEAD_ADMIN_ONLY,
    agents=("security", "data"),
    read_or_write="read",
    requires_confirmation=False,
    timeout_seconds=4.0,
    handler=_handle_list_audit_logs,
))

register_tool(ToolSpec(
    name="get_security_posture_summary",
    description="Inspect static platform security flags, active head_admin counts, and local AI health (never exposes keys).",
    args_schema=EmptyHeadArgs,
    allowed_roles=_HEAD_ADMIN_ONLY,
    agents=("security",),
    read_or_write="read",
    requires_confirmation=False,
    timeout_seconds=3.0,
    handler=_handle_security_posture,
))

register_tool(ToolSpec(
    name="get_syllabus_domain_progress",
    description="Inspect curriculum week/concept counts and publish readiness validation for a domain.",
    args_schema=DomainProgressArgs,
    allowed_roles=_HEAD_ADMIN_ONLY,
    agents=("academic", "administration"),
    read_or_write="read",
    requires_confirmation=False,
    timeout_seconds=4.0,
    handler=_handle_syllabus_progress,
))

register_tool(ToolSpec(
    name="list_pending_platform_approvals",
    description="List pending cohort start requests, supervised checkpoint requests, and HR access approvals.",
    args_schema=EmptyHeadArgs,
    allowed_roles=_HEAD_ADMIN_ONLY,
    agents=("administration",),
    read_or_write="read",
    requires_confirmation=False,
    timeout_seconds=3.0,
    handler=_handle_pending_approvals,
))

register_tool(ToolSpec(
    name="list_diagnostic_test_sets",
    description="Inspect diagnostic 30-question test sets and composition grid validity.",
    args_schema=EmptyHeadArgs,
    allowed_roles=_HEAD_ADMIN_ONLY,
    agents=("academic", "administration"),
    read_or_write="read",
    requires_confirmation=False,
    timeout_seconds=3.0,
    handler=_handle_list_test_sets,
))

register_tool(ToolSpec(
    name="review_cohort_or_checkpoint_request",
    description="Approve or reject a college cohort start request or supervised checkpoint (requires confirmation).",
    args_schema=ReviewCohortOrCheckpointArgs,
    allowed_roles=_HEAD_ADMIN_ONLY,
    agents=("administration", "automation"),
    read_or_write="write",
    requires_confirmation=True,
    timeout_seconds=5.0,
    rate_limit_hint="20/hr",
    handler=_handle_review_cohort_or_cp,
))

register_tool(ToolSpec(
    name="review_hr_access_request",
    description="Approve or reject a pending HR registration request (requires confirmation).",
    args_schema=ReviewHRArgs,
    allowed_roles=_HEAD_ADMIN_ONLY,
    agents=("administration",),
    read_or_write="write",
    requires_confirmation=True,
    timeout_seconds=5.0,
    rate_limit_hint="20/hr",
    handler=_handle_review_hr,
))

register_tool(ToolSpec(
    name="approve_or_reject_syllabus_concept",
    description="Approve or reject a curriculum concept in review (requires confirmation).",
    args_schema=ReviewConceptArgs,
    allowed_roles=_HEAD_ADMIN_ONLY,
    agents=("administration", "academic"),
    read_or_write="write",
    requires_confirmation=True,
    timeout_seconds=4.0,
    rate_limit_hint="30/hr",
    handler=_handle_review_concept,
))

register_tool(ToolSpec(
    name="publish_validated_week",
    description="Publish a curriculum week after passing publish readiness checks (requires confirmation).",
    args_schema=PublishWeekArgs,
    allowed_roles=_HEAD_ADMIN_ONLY,
    agents=("administration", "automation"),
    read_or_write="write",
    requires_confirmation=True,
    timeout_seconds=8.0,
    rate_limit_hint="10/hr",
    handler=_handle_publish_week,
))

register_tool(ToolSpec(
    name="toggle_college_status",
    description="Activate or deactivate a college institution with audit reason (requires confirmation).",
    args_schema=ToggleCollegeStatusArgs,
    allowed_roles=_HEAD_ADMIN_ONLY,
    agents=("administration",),
    read_or_write="write",
    requires_confirmation=True,
    timeout_seconds=4.0,
    rate_limit_hint="10/hr",
    handler=_handle_toggle_college_status,
))
