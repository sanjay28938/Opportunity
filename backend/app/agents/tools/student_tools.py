"""Student-authorized tools (ownership locked strictly to current_user.id)."""

from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, Field
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from app.agents.tools.registry import ToolSpec, register_tool
from app.models.curriculum import Concept, CurriculumDay, CurriculumWeek, DayTask, StudentTaskAttempt
from app.models.curriculum_engine import StudentPath
from app.models.domain import Domain
from app.models.plan import Plan
from app.models.profile import Profile
from app.models.project import ProjectCredential, StudentProject
from app.models.understanding import (
    ConceptUnderstandingRecord,
    SpacedReviewItem,
    StudentUnderstandingFeedback,
)
from app.models.user import User
from app.services import activity_service, curriculum_service, recruitment_service, understanding_service
from app.services.adaptive_learning_service import AdaptiveLearningService

_STUDENT_OR_HEAD = frozenset({"student", "head_admin"})


class EmptyArgs(BaseModel):
    pass


class CurriculumDayArgs(BaseModel):
    week_number: int = Field(..., ge=1, le=52)
    day_number: int = Field(..., ge=1, le=7)


class ConceptIdArgs(BaseModel):
    concept_id: str = Field(..., min_length=2, max_length=120)


class ExplainTaskArgs(BaseModel):
    task_id: int | None = Field(default=None, ge=1)
    error_message: str | None = Field(default=None, max_length=600)


class ScheduleSpacedReviewArgs(BaseModel):
    concept_id: str = Field(..., min_length=2, max_length=120)
    recall_score: float = Field(default=0.75, ge=0.0, le=1.0)


class SubmitUnderstandingFeedbackArgs(BaseModel):
    concept_id: str = Field(..., min_length=2, max_length=120)
    clarity_rating: int = Field(..., ge=1, le=5)
    feedback_choice: Literal["clear", "too_fast", "too_basic", "need_example", "need_visual"] = "need_example"
    preferred_tier: Literal["beginner", "intermediate", "advanced", "master"] | None = None
    open_comment: str | None = Field(default=None, max_length=400)


def _handle_my_profile(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    prof = db.execute(select(Profile).where(Profile.user_id == user.id)).scalar_one_or_none()
    streak = activity_service.get_learning_streak(db, user.id)
    domain_name = None
    if prof and prof.domain_id:
        dom = db.get(Domain, prof.domain_id)
        domain_name = dom.name if dom else None
    return {
        "user_id": user.id,
        "full_name": user.full_name,
        "role": user.role,
        "college_id": user.college_id,
        "onboarding_completed": bool(prof.onboarding_completed) if prof else False,
        "course": prof.course if prof else None,
        "year_of_study": prof.year_of_study if prof else None,
        "current_semester": prof.current_semester if prof else None,
        "domain_id": prof.domain_id if prof else None,
        "domain_name": domain_name or (prof.target_role if prof else None),
        "duration_months": prof.duration_months if prof else None,
        "hours_per_week": prof.hours_per_week if prof else None,
        "skills": (prof.skills or [])[:15] if prof else [],
        "current_streak_days": streak.current_streak if streak else 0,
    }


def _handle_my_learning_path(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    path_summary = curriculum_service.get_student_path_summary(db, user.id)
    if path_summary:
        return path_summary
    latest_plan = db.execute(
        select(Plan).where(Plan.user_id == user.id).order_by(desc(Plan.created_at))
    ).scalars().first()
    if not latest_plan:
        return {"has_path": False, "message": "No active curriculum path or plan found yet. Complete /onboarding first."}
    return {
        "has_path": True,
        "plan_id": latest_plan.id,
        "target_role": latest_plan.target_role,
        "duration_months": latest_plan.duration_months,
        "starting_level": latest_plan.starting_level,
        "roadmap_pattern": latest_plan.roadmap_pattern,
    }


def _handle_my_today_drill(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    drill = curriculum_service.get_todays_drill_summary(db, user.id)
    return drill.model_dump(mode="json") if hasattr(drill, "model_dump") else dict(drill)


def _handle_curriculum_day_detail(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    parsed = CurriculumDayArgs.model_validate(args)
    prof = db.execute(select(Profile).where(Profile.user_id == user.id)).scalar_one_or_none()
    domain_id = prof.domain_id if prof and prof.domain_id else 2
    week = db.execute(
        select(CurriculumWeek).where(
            CurriculumWeek.domain_id == domain_id,
            CurriculumWeek.week_number == parsed.week_number,
        )
    ).scalar_one_or_none()
    if not week or (week.status != "published" and user.role != "head_admin"):
        return {"found": False, "message": f"Published Week {parsed.week_number} not available for domain {domain_id}."}
    day = db.execute(
        select(CurriculumDay).where(
            CurriculumDay.week_id == week.id,
            CurriculumDay.day_number == parsed.day_number,
        )
    ).scalar_one_or_none()
    if not day:
        return {"found": False, "message": f"Day {parsed.day_number} not found in Week {parsed.week_number}."}
    concepts = db.execute(
        select(Concept).where(Concept.day_id == day.id).order_by(Concept.order_index.asc())
    ).scalars().all()
    tasks = db.execute(
        select(DayTask).where(DayTask.day_id == day.id).order_by(DayTask.order_index.asc())
    ).scalars().all()
    return {
        "found": True,
        "domain_id": domain_id,
        "week_number": parsed.week_number,
        "day_number": parsed.day_number,
        "title": day.title,
        "goal": day.goal,
        "estimated_minutes": day.estimated_minutes,
        "concepts": [{"id": c.id, "title": c.title, "tier": c.tier, "difficulty": c.difficulty} for c in concepts],
        "tasks": [{"id": t.id, "task_key": t.task_key, "title": t.title, "task_type": t.task_type} for t in tasks],
    }


def _handle_concept_pedagogy(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    parsed = ConceptIdArgs.model_validate(args)
    concept = db.get(Concept, parsed.concept_id)
    if not concept or (concept.status != "published" and user.role != "head_admin"):
        return {"found": False, "message": f"Published concept '{parsed.concept_id}' not found."}
    pedagogy = understanding_service.get_concept_pedagogy_tiers(db, parsed.concept_id)
    return {
        "found": True,
        "concept_id": concept.id,
        "title": concept.title,
        "difficulty": concept.difficulty,
        "prerequisites": concept.prerequisites or [],
        "pedagogy": pedagogy,
    }


def _handle_mastery_and_reviews(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    records = db.execute(
        select(ConceptUnderstandingRecord).where(ConceptUnderstandingRecord.user_id == user.id)
    ).scalars().all()
    due_reviews = db.execute(
        select(SpacedReviewItem).where(
            SpacedReviewItem.user_id == user.id,
            SpacedReviewItem.status == "due",
        )
    ).scalars().all()
    remediation = AdaptiveLearningService.get_remediation_queue(db=db, user_id=user.id)
    return {
        "tracked_concepts": len(records),
        "mastered_count": sum(1 for r in records if r.mastery_status == "VERIFIED_MASTERED"),
        "struggling_concepts": [
            {"concept_id": r.concept_id, "cui": r.cui, "tier": r.active_pedagogy_tier}
            for r in records
            if r.mastery_status == "STRUGGLING"
        ][:10],
        "due_reviews_count": len(due_reviews),
        "due_reviews": [{"id": rv.id, "concept_id": rv.concept_id, "due_date": str(rv.due_date)} for rv in due_reviews[:8]],
        "remediation_queue": remediation.model_dump(mode="json") if hasattr(remediation, "model_dump") else {},
    }


def _handle_diagnose_prerequisites(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    parsed = ConceptIdArgs.model_validate(args)
    res = AdaptiveLearningService.diagnose_prerequisite_gaps(
        db=db, user_id=user.id, concept_id=parsed.concept_id
    )
    return res.model_dump(mode="json") if hasattr(res, "model_dump") else dict(res)


def _handle_explain_task_or_error(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    parsed = ExplainTaskArgs.model_validate(args)
    info: dict[str, Any] = {"error_guidance": []}
    if parsed.task_id:
        task = db.get(DayTask, parsed.task_id)
        if task:
            latest_attempt = db.execute(
                select(StudentTaskAttempt)
                .where(
                    StudentTaskAttempt.user_id == user.id,
                    StudentTaskAttempt.task_id == task.id,
                )
                .order_by(desc(StudentTaskAttempt.id))
            ).scalars().first()
            info["task"] = {
                "id": task.id,
                "task_key": task.task_key,
                "title": task.title,
                "task_type": task.task_type,
                "statement": (task.statement or "")[:500],
                "verification_criteria": (task.verification_criteria or "")[:300],
                "unlocked_hint_level": latest_attempt.unlocked_hint_level if latest_attempt else 0,
            }
    if parsed.error_message:
        low = parsed.error_message.lower()
        if "forbidden" in low or "security" in low or "import" in low:
            info["error_guidance"].append("Sandbox blocks OS/network/subprocess modules (os, sys, subprocess, socket, http) for safety.")
        elif "timeout" in low:
            info["error_guidance"].append("Daily runner enforces a 3.0s CPU timeout; check for infinite loops or unbounded recursion.")
        elif "syntaxerror" in low or "indentation" in low:
            info["error_guidance"].append("Check matching colons, parentheses, and consistent 4-space indentation before the reported line.")
        elif "401" in low or "403" in low:
            info["error_guidance"].append("Session expired or route restricted for your role; re-authenticate or check required role permissions.")
        else:
            info["error_guidance"].append("Reproduce with the minimal input case and verify data types against the task verification criteria.")
    return info


def _handle_my_projects_credentials(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    projects = db.execute(
        select(StudentProject).where(StudentProject.user_id == user.id)
    ).scalars().all()
    creds = db.execute(
        select(ProjectCredential)
        .join(StudentProject, ProjectCredential.student_project_id == StudentProject.id)
        .where(StudentProject.user_id == user.id)
    ).scalars().all()
    return {
        "projects": [
            {
                "id": p.id,
                "template_id": p.template_id,
                "status": p.status,
                "current_milestone_index": p.current_milestone_index,
                "rubric_scores": p.rubric_scores,
            }
            for p in projects
        ],
        "credentials": [
            {
                "credential_id": c.credential_id,
                "verification_tier": c.verification_tier,
                "issued_at": str(c.issued_at),
                "verify_route": f"/verify/{c.credential_id}",
            }
            for c in creds
        ],
    }


def _handle_my_recruitment_prep(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    return recruitment_service.get_student_recruitment_dashboard(db=db, student_user=user)


def _handle_schedule_spaced_review(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    parsed = ScheduleSpacedReviewArgs.model_validate(args)
    concept = db.get(Concept, parsed.concept_id)
    if not concept or concept.status != "published":
        raise ValueError(f"Published concept '{parsed.concept_id}' not found.")
    item = AdaptiveLearningService.schedule_spaced_review(
        db=db,
        user_id=user.id,
        concept_id=parsed.concept_id,
        recall_score=parsed.recall_score,
    )
    return {"scheduled": True, "concept_id": parsed.concept_id, "review_id": item.id, "due_date": str(item.due_date)}


def _handle_submit_understanding_feedback(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    parsed = SubmitUnderstandingFeedbackArgs.model_validate(args)
    concept = db.get(Concept, parsed.concept_id)
    if not concept or concept.status != "published":
        raise ValueError(f"Published concept '{parsed.concept_id}' not found.")
    fb = StudentUnderstandingFeedback(
        user_id=user.id,
        concept_id=parsed.concept_id,
        clarity_rating=parsed.clarity_rating,
        feedback_choice=parsed.feedback_choice,
        preferred_tier=parsed.preferred_tier,
        open_comment=parsed.open_comment,
    )
    db.add(fb)
    db.commit()
    db.refresh(fb)
    return {"recorded": True, "feedback_id": fb.id, "concept_id": parsed.concept_id}


def _handle_trigger_rollover(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    path = db.execute(
        select(StudentPath).where(StudentPath.student_id == user.id, StudentPath.status == "active")
    ).scalar_one_or_none()
    if not path:
        raise ValueError("No active multi-semester student path found to roll over.")
    return curriculum_service.rollover_student_path_semester(db, user.id)


register_tool(ToolSpec(
    name="get_my_profile_summary",
    description="Read the signed-in student's academic profile, domain, semester set, skills, and learning streak.",
    args_schema=EmptyArgs,
    allowed_roles=_STUDENT_OR_HEAD,
    agents=("academic", "data", "website"),
    read_or_write="read",
    requires_confirmation=False,
    timeout_seconds=2.0,
    handler=_handle_my_profile,
))

register_tool(ToolSpec(
    name="get_my_learning_path",
    description="Read the signed-in student's multi-semester learning path or active study plan summary.",
    args_schema=EmptyArgs,
    allowed_roles=_STUDENT_OR_HEAD,
    agents=("academic", "learning"),
    read_or_write="read",
    requires_confirmation=False,
    timeout_seconds=3.0,
    handler=_handle_my_learning_path,
))

register_tool(ToolSpec(
    name="get_my_today_drill",
    description="Get the student's current day drill summary (week/day number, concepts, tasks, status).",
    args_schema=EmptyArgs,
    allowed_roles=_STUDENT_OR_HEAD,
    agents=("learning", "website"),
    read_or_write="read",
    requires_confirmation=False,
    timeout_seconds=3.0,
    handler=_handle_my_today_drill,
))

register_tool(ToolSpec(
    name="get_curriculum_day_detail",
    description="Read published curriculum week/day goals, concepts, and task metadata for the student's domain.",
    args_schema=CurriculumDayArgs,
    allowed_roles=_STUDENT_OR_HEAD,
    agents=("learning", "academic"),
    read_or_write="read",
    requires_confirmation=False,
    timeout_seconds=3.0,
    handler=_handle_curriculum_day_detail,
))

register_tool(ToolSpec(
    name="get_concept_pedagogy_guide",
    description="Retrieve 4-tier concept explanations, analogies, misconceptions, and examples for a published concept.",
    args_schema=ConceptIdArgs,
    allowed_roles=_STUDENT_OR_HEAD,
    agents=("learning", "academic"),
    read_or_write="read",
    requires_confirmation=False,
    timeout_seconds=3.0,
    handler=_handle_concept_pedagogy,
))

register_tool(ToolSpec(
    name="get_my_mastery_and_reviews",
    description="Read the student's CUI mastery records, struggling concepts, due spaced reviews, and remediation queue.",
    args_schema=EmptyArgs,
    allowed_roles=_STUDENT_OR_HEAD,
    agents=("data", "academic", "learning", "automation"),
    read_or_write="read",
    requires_confirmation=False,
    timeout_seconds=3.0,
    handler=_handle_mastery_and_reviews,
))

register_tool(ToolSpec(
    name="diagnose_my_prerequisites",
    description="Diagnose missing prerequisite concepts blocking mastery of a target concept.",
    args_schema=ConceptIdArgs,
    allowed_roles=_STUDENT_OR_HEAD,
    agents=("academic", "learning"),
    read_or_write="read",
    requires_confirmation=False,
    timeout_seconds=3.0,
    handler=_handle_diagnose_prerequisites,
))

register_tool(ToolSpec(
    name="explain_my_task_or_error",
    description="Inspect student task criteria/attempt metadata and diagnose sandbox/runtime error messages without leaking hidden solutions.",
    args_schema=ExplainTaskArgs,
    allowed_roles=_STUDENT_OR_HEAD,
    agents=("learning", "developer"),
    read_or_write="read",
    requires_confirmation=False,
    timeout_seconds=3.0,
    handler=_handle_explain_task_or_error,
))

register_tool(ToolSpec(
    name="get_my_projects_and_credentials",
    description="Read the student's enrolled/completed practical projects and cryptographically verified credential links.",
    args_schema=EmptyArgs,
    allowed_roles=_STUDENT_OR_HEAD,
    agents=("data", "website"),
    read_or_write="read",
    requires_confirmation=False,
    timeout_seconds=3.0,
    handler=_handle_my_projects_credentials,
))

register_tool(ToolSpec(
    name="get_my_recruitment_prep_status",
    description="Read the student's shortlisted roles, upcoming assessments, and interviews in the Recruitment Hub.",
    args_schema=EmptyArgs,
    allowed_roles=_STUDENT_OR_HEAD,
    agents=("website", "data"),
    read_or_write="read",
    requires_confirmation=False,
    timeout_seconds=3.0,
    handler=_handle_my_recruitment_prep,
))

register_tool(ToolSpec(
    name="schedule_spaced_review_item",
    description="Schedule an Ebbinghaus spaced retrieval review session for a concept (requires student confirmation).",
    args_schema=ScheduleSpacedReviewArgs,
    allowed_roles=_STUDENT_OR_HEAD,
    agents=("learning", "automation"),
    read_or_write="write",
    requires_confirmation=True,
    timeout_seconds=3.0,
    rate_limit_hint="10/min",
    handler=_handle_schedule_spaced_review,
))

register_tool(ToolSpec(
    name="submit_concept_understanding_feedback",
    description="Record student clarity feedback and preferred pedagogy tier for a concept (requires confirmation).",
    args_schema=SubmitUnderstandingFeedbackArgs,
    allowed_roles=_STUDENT_OR_HEAD,
    agents=("learning", "website"),
    read_or_write="write",
    requires_confirmation=True,
    timeout_seconds=3.0,
    rate_limit_hint="10/min",
    handler=_handle_submit_understanding_feedback,
))

register_tool(ToolSpec(
    name="trigger_student_semester_rollover",
    description="Advance student's multi-semester path to the next eligible semester set (requires confirmation).",
    args_schema=EmptyArgs,
    allowed_roles=_STUDENT_OR_HEAD,
    agents=("academic", "automation"),
    read_or_write="write",
    requires_confirmation=True,
    timeout_seconds=5.0,
    rate_limit_hint="3/day",
    handler=_handle_trigger_rollover,
))
