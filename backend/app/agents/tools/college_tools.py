"""College Admin-authorized tools (strictly scoped to current_user.college_id)."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agents.tools.registry import ToolPermissionError, ToolSpec, register_tool
from app.models.idea_board import BoardIdea, Report
from app.models.user import User
from app.schemas.cohort import CohortRequestCreate
from app.services import cohort_service, college_service
from app.services.academic_intelligence_service import AcademicIntelligenceService
from app.services.audit_service import log_event

_COLLEGE_OR_HEAD = frozenset({"college_admin", "head_admin"})


def _resolve_authorized_college_id(user: User, requested_college_id: int | None) -> int:
    if user.role == "college_admin":
        if not user.college_id:
            raise ToolPermissionError("College Admin is not assigned to a college.")
        if requested_college_id is not None and requested_college_id != user.college_id:
            raise ToolPermissionError("Cross-college access is strictly forbidden.")
        return user.college_id
    if user.role == "head_admin":
        if requested_college_id is not None:
            return requested_college_id
        if user.college_id:
            return user.college_id
        raise ValueError("Head Admin must specify a target college_id.")
    raise ToolPermissionError("College administrative permissions required.")


class OptionalCollegeArgs(BaseModel):
    college_id: int | None = Field(default=None, ge=1)


class InspectCollegeStudentArgs(BaseModel):
    student_id: int = Field(..., ge=1)


class CreateCohortRequestArgs(BaseModel):
    domain_id: int = Field(..., ge=1)
    duration_months: int = Field(..., ge=3, le=12)
    proposed_start_date: str = Field(..., min_length=8, max_length=32)
    note: str | None = Field(default=None, max_length=300)


class RescheduleCheckpointArgs(BaseModel):
    checkpoint_id: int = Field(..., ge=1)
    new_scheduled_date: str = Field(..., min_length=8, max_length=32)
    reason: str = Field(..., min_length=5, max_length=300)


class ModerateCollegeIdeaArgs(BaseModel):
    idea_id: int = Field(..., ge=1)
    action: Literal["feature", "unfeature", "hide", "restore"]
    reason: str = Field(default="College admin moderation", max_length=300)


def _handle_college_profile(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    parsed = OptionalCollegeArgs.model_validate(args)
    cid = _resolve_authorized_college_id(user, parsed.college_id)
    college = college_service.get_college_by_id(db, cid)
    if not college:
        raise ValueError(f"College {cid} not found.")
    students = college_service.list_college_students(db, cid)
    return {
        "id": college.id,
        "name": college.name,
        "city": college.city,
        "college_code": college.college_code,
        "status": college.status,
        "student_count": len(students),
    }


def _handle_college_cohort_health(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    parsed = OptionalCollegeArgs.model_validate(args)
    cid = _resolve_authorized_college_id(user, parsed.college_id)
    res = AcademicIntelligenceService.get_cohort_health_summary(db=db, college_id=cid)
    return res.model_dump(mode="json")


def _handle_college_weak_concepts(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    parsed = OptionalCollegeArgs.model_validate(args)
    cid = _resolve_authorized_college_id(user, parsed.college_id)
    res = AcademicIntelligenceService.get_concept_bottlenecks(db=db, college_id=cid)
    return res.model_dump(mode="json")


def _handle_college_at_risk(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    parsed = OptionalCollegeArgs.model_validate(args)
    cid = _resolve_authorized_college_id(user, parsed.college_id)
    res = AcademicIntelligenceService.get_at_risk_students(db=db, college_id=cid)
    data = res.model_dump(mode="json")
    if isinstance(data.get("students"), list):
        data["students"] = data["students"][:25]
    return data


def _handle_college_placement_readiness(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    parsed = OptionalCollegeArgs.model_validate(args)
    cid = _resolve_authorized_college_id(user, parsed.college_id)
    res = AcademicIntelligenceService.get_placement_readiness(db=db, college_id=cid)
    data = res.model_dump(mode="json")
    if isinstance(data.get("candidates"), list):
        data["candidates"] = data["candidates"][:25]
    return data


def _handle_inspect_student_detail(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    parsed = InspectCollegeStudentArgs.model_validate(args)
    detail = college_service.get_enriched_student_detail(db, parsed.student_id, user)
    return detail.model_dump(mode="json") if hasattr(detail, "model_dump") else dict(detail)


def _handle_list_college_cohorts(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    parsed = OptionalCollegeArgs.model_validate(args)
    cid = _resolve_authorized_college_id(user, parsed.college_id)
    groupings = cohort_service.get_college_cohort_groupings(db, cid)
    requests, total = cohort_service.list_cohort_requests(db, college_id=cid)
    return {
        "groupings": groupings.model_dump(mode="json"),
        "requests_total": total,
        "requests": [{"id": r.id, "domain_id": r.domain_id, "status": r.status, "student_count": r.student_count} for r in requests[:20]],
    }


def _handle_list_college_idea_reports(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    parsed = OptionalCollegeArgs.model_validate(args)
    cid = _resolve_authorized_college_id(user, parsed.college_id)
    reports = db.execute(select(Report).where(Report.college_id == cid)).scalars().all()
    ideas = db.execute(select(BoardIdea).where(BoardIdea.college_id == cid)).scalars().all()
    return {
        "college_id": cid,
        "total_ideas": len(ideas),
        "open_reports": sum(1 for r in reports if r.status == "pending"),
        "reports": [{"id": r.id, "target_type": r.target_type, "reason": r.reason, "status": r.status} for r in reports[:20]],
    }


def _handle_create_cohort_request(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    parsed = CreateCohortRequestArgs.model_validate(args)
    cid = _resolve_authorized_college_id(user, None)
    payload = CohortRequestCreate(
        domain_id=parsed.domain_id,
        duration_months=parsed.duration_months,
        proposed_start_date=datetime.fromisoformat(parsed.proposed_start_date).date(),
        note=parsed.note,
    )
    req = cohort_service.create_cohort_request(db, cid, payload, user)
    return {"created": True, "request_id": req.id, "status": req.status, "college_id": cid}


def _handle_reschedule_checkpoint(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    parsed = RescheduleCheckpointArgs.model_validate(args)
    cp = cohort_service.reschedule_checkpoint(
        db=db,
        checkpoint_id=parsed.checkpoint_id,
        new_scheduled_date=datetime.fromisoformat(parsed.new_scheduled_date).date(),
        reason=parsed.reason,
        current_user=user,
    )
    return {"rescheduled": True, "checkpoint_id": cp.id, "scheduled_date": str(cp.scheduled_date)}


def _handle_moderate_college_idea(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    parsed = ModerateCollegeIdeaArgs.model_validate(args)
    cid = _resolve_authorized_college_id(user, None)
    idea = db.get(BoardIdea, parsed.idea_id)
    if not idea or idea.college_id != cid:
        raise ToolPermissionError("Idea not found inside your college boundary.")
    if parsed.action == "feature":
        idea.is_featured = True
    elif parsed.action == "unfeature":
        idea.is_featured = False
    elif parsed.action == "hide":
        idea.status = "hidden"
    elif parsed.action == "restore":
        idea.status = "active"
    db.commit()
    log_event(
        db,
        action=f"college_idea_{parsed.action}",
        actor_user=user,
        target_college_id=cid,
        details={"idea_id": idea.id, "reason": parsed.reason},
    )
    return {"updated": True, "idea_id": idea.id, "status": idea.status, "is_featured": idea.is_featured}


register_tool(ToolSpec(
    name="get_college_profile_and_code",
    description="Read college details, invite code, and student count strictly within authorized college scope.",
    args_schema=OptionalCollegeArgs,
    allowed_roles=_COLLEGE_OR_HEAD,
    agents=("administration", "website"),
    read_or_write="read",
    requires_confirmation=False,
    timeout_seconds=2.0,
    handler=_handle_college_profile,
))

register_tool(ToolSpec(
    name="get_college_cohort_health",
    description="Read cohort health summary, 7-day active learners, average CUI, and completed projects for own college.",
    args_schema=OptionalCollegeArgs,
    allowed_roles=_COLLEGE_OR_HEAD,
    agents=("data", "administration"),
    read_or_write="read",
    requires_confirmation=False,
    timeout_seconds=5.0,
    handler=_handle_college_cohort_health,
))

register_tool(ToolSpec(
    name="get_college_weak_concepts",
    description="Identify top concept bottlenecks and struggling rates across the authorized college.",
    args_schema=OptionalCollegeArgs,
    allowed_roles=_COLLEGE_OR_HEAD,
    agents=("data", "academic"),
    read_or_write="read",
    requires_confirmation=False,
    timeout_seconds=5.0,
    handler=_handle_college_weak_concepts,
))

register_tool(ToolSpec(
    name="get_college_at_risk_students",
    description="List at-risk students and recommended interventions within the authorized college.",
    args_schema=OptionalCollegeArgs,
    allowed_roles=_COLLEGE_OR_HEAD,
    agents=("data", "administration"),
    read_or_write="read",
    requires_confirmation=False,
    timeout_seconds=5.0,
    handler=_handle_college_at_risk,
))

register_tool(ToolSpec(
    name="get_college_placement_readiness",
    description="Summarize multidimensional placement readiness rankings for own college.",
    args_schema=OptionalCollegeArgs,
    allowed_roles=_COLLEGE_OR_HEAD,
    agents=("data",),
    read_or_write="read",
    requires_confirmation=False,
    timeout_seconds=5.0,
    handler=_handle_college_placement_readiness,
))

register_tool(ToolSpec(
    name="inspect_college_student_detail",
    description="Audited inspection of a single student's scores and progress inside own college.",
    args_schema=InspectCollegeStudentArgs,
    allowed_roles=_COLLEGE_OR_HEAD,
    agents=("data", "administration"),
    read_or_write="read",
    requires_confirmation=False,
    timeout_seconds=4.0,
    handler=_handle_inspect_student_detail,
))

register_tool(ToolSpec(
    name="list_college_cohort_requests",
    description="List domain cohort groupings and pending/approved cohort start requests for own college.",
    args_schema=OptionalCollegeArgs,
    allowed_roles=_COLLEGE_OR_HEAD,
    agents=("administration",),
    read_or_write="read",
    requires_confirmation=False,
    timeout_seconds=3.0,
    handler=_handle_list_college_cohorts,
))

register_tool(ToolSpec(
    name="list_college_idea_reports",
    description="List college Idea Board activity and moderation reports for own college.",
    args_schema=OptionalCollegeArgs,
    allowed_roles=_COLLEGE_OR_HEAD,
    agents=("administration", "security"),
    read_or_write="read",
    requires_confirmation=False,
    timeout_seconds=3.0,
    handler=_handle_list_college_idea_reports,
))

register_tool(ToolSpec(
    name="create_cohort_start_request",
    description="Submit a cohort start request (requires min 5 qualified students and College Admin confirmation).",
    args_schema=CreateCohortRequestArgs,
    allowed_roles=frozenset({"college_admin"}),
    agents=("administration", "automation"),
    read_or_write="write",
    requires_confirmation=True,
    timeout_seconds=5.0,
    rate_limit_hint="5/hr",
    handler=_handle_create_cohort_request,
))

register_tool(ToolSpec(
    name="reschedule_college_checkpoint",
    description="Reschedule a college cohort checkpoint date with mandatory audit reason (requires confirmation).",
    args_schema=RescheduleCheckpointArgs,
    allowed_roles=_COLLEGE_OR_HEAD,
    agents=("administration", "automation"),
    read_or_write="write",
    requires_confirmation=True,
    timeout_seconds=5.0,
    rate_limit_hint="10/hr",
    handler=_handle_reschedule_checkpoint,
))

register_tool(ToolSpec(
    name="moderate_or_feature_college_idea",
    description="Feature, unfeature, hide, or restore a campus idea inside own college (requires confirmation).",
    args_schema=ModerateCollegeIdeaArgs,
    allowed_roles=_COLLEGE_OR_HEAD,
    agents=("administration",),
    read_or_write="write",
    requires_confirmation=True,
    timeout_seconds=4.0,
    rate_limit_hint="15/hr",
    handler=_handle_moderate_college_idea,
))
