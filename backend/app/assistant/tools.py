"""Typed, allowlisted tool registry.

Tools are the only way the assistant can touch platform data. Each tool declares
its input schema, allowed roles, read/write class and whether approval is needed.
Handlers re-apply ownership and tenant filters defensively.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Callable

from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.assistant.llm import status as llm_status
from app.assistant.embeddings import embedding_status
from app.assistant.security import TenantContext
from app.models.audit_log import AuditLog
from app.models.college import College
from app.models.curriculum import Concept, CurriculumDay, CurriculumWeek, DayTask, StudentConceptProgress, StudentDayProgress, StudentTaskAttempt
from app.models.notification import Notification
from app.models.plan import Plan
from app.models.profile import Profile
from app.models.project import ProjectTemplate, StudentProject
from app.models.user import User

Handler = Callable[[TenantContext, Session, Session, BaseModel], dict[str, Any]]


class _ToolArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")


class EmptyArgs(_ToolArgs):
    pass


class KnowledgeSearchArgs(_ToolArgs):
    query: str = Field(min_length=2, max_length=500)
    top_k: int = Field(default=5, ge=1, le=8)


class NavigationArgs(_ToolArgs):
    topic: str = Field(default="", max_length=300)


class CurriculumSearchArgs(_ToolArgs):
    query: str = Field(default="", max_length=200)
    domain_id: int | None = Field(default=None, ge=1)
    week_number: int | None = Field(default=None, ge=1, le=60)


class TaskInstructionsArgs(_ToolArgs):
    task_id: int | None = Field(default=None, ge=1)
    query: str = Field(default="", max_length=200)


class LimitArgs(_ToolArgs):
    limit: int = Field(default=5, ge=1, le=20)


class NotificationsArgs(_ToolArgs):
    unread_only: bool = False
    limit: int = Field(default=10, ge=1, le=30)


class CollegeStudentArgs(_ToolArgs):
    student_id: int = Field(ge=1)


class ErrorExplanationArgs(_ToolArgs):
    status_code: int | None = Field(default=None, ge=100, le=599)
    message: str = Field(default="", max_length=500)


class UpdateLearningGoalArgs(_ToolArgs):
    hours_per_week: int | None = Field(default=None, ge=1, le=80)
    short_goal: str | None = Field(default=None, max_length=300)


class MarkNotificationReadArgs(_ToolArgs):
    notification_id: int = Field(ge=1)


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    args_model: type[BaseModel]
    roles: frozenset[str]
    write: bool
    handler: Handler
    requires_approval: bool = False
    audit_action: str = ""

    def to_public(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "write": self.write,
            "requires_approval": self.requires_approval,
            "roles": sorted(self.roles),
            "schema": self.args_model.model_json_schema(),
        }


# --------------------------------------------------------------------------- handlers


def _knowledge_search(ctx: TenantContext, main_db: Session, agent_db: Session, args: KnowledgeSearchArgs) -> dict:
    from app.assistant.knowledge import search

    hits = search(agent_db, args.query, ctx.role, ctx.college_id, top_k=args.top_k)
    return {
        "summary": f"Found {len(hits)} verified knowledge chunk(s)." if hits else "No matching verified knowledge found.",
        "sources": [
            {"title": h["title"], "source_path": h["source_path"], "version": h["version"], "score": h["score"]}
            for h in hits
        ],
        "data": hits,
    }


def _navigation_help(ctx: TenantContext, main_db: Session, agent_db: Session, args: NavigationArgs) -> dict:
    from app.assistant.knowledge import search

    query = args.topic.strip() or "navigation pages role access"
    hits = search(agent_db, query, ctx.role, ctx.college_id, top_k=4)
    text = "\n\n".join(f"[{h['title']}]\n{h['text']}" for h in hits) if hits else "No navigation reference found."
    return {"summary": "Navigation guidance retrieved from verified sources.", "sources": hits, "text": text}


def _curriculum_search(ctx: TenantContext, main_db: Session, agent_db: Session, args: CurriculumSearchArgs) -> dict:
    stmt = select(CurriculumWeek, CurriculumDay).outerjoin(CurriculumDay, CurriculumDay.week_id == CurriculumWeek.id)
    stmt = stmt.where(CurriculumWeek.status == "published")
    if args.domain_id:
        stmt = stmt.where(CurriculumWeek.domain_id == args.domain_id)
    if args.week_number:
        stmt = stmt.where(CurriculumWeek.week_number == args.week_number)
    if args.query:
        term = f"%{args.query.strip()}%"
        stmt = stmt.where(or_(CurriculumWeek.title.ilike(term), CurriculumWeek.goal.ilike(term), CurriculumDay.title.ilike(term)))
    rows = main_db.execute(stmt.limit(40)).all()
    weeks: dict[int, dict] = {}
    for week, day in rows:
        item = weeks.setdefault(
            week.id,
            {"week_id": week.id, "domain_id": week.domain_id, "week_number": week.week_number, "title": week.title, "goal": week.goal, "days": []},
        )
        if day is not None:
            item["days"].append({"day_id": day.id, "day_number": day.day_number, "title": day.title, "day_type": day.day_type})
    data = list(weeks.values())
    return {
        "summary": f"Found {len(data)} published curriculum week(s)." if data else "No published curriculum matched.",
        "data": data[:12],
    }


def _task_instructions(ctx: TenantContext, main_db: Session, agent_db: Session, args: TaskInstructionsArgs) -> dict:
    if args.task_id:
        task = main_db.get(DayTask, args.task_id)
        tasks = [task] if task else []
    else:
        stmt = select(DayTask).where(DayTask.title.ilike(f"%{args.query.strip()}%")) if args.query.strip() else select(DayTask)
        tasks = main_db.execute(stmt.limit(8)).scalars().all()
    data = []
    for task in tasks:
        hints = [
            {"level": h.hint_level, "content": h.content}
            for h in sorted(getattr(task, "hints", []) or [], key=lambda x: x.hint_level)
        ]
        data.append(
            {
                "task_id": task.id,
                "title": task.title,
                "task_type": task.task_type,
                "statement": task.statement,
                "verification_criteria": task.verification_criteria,
                "expected_output": task.expected_output,
                "starter_code": task.starter_code,
                "requires_concepts": task.requires_concepts,
                "hints": hints,
            }
        )
    return {
        "summary": f"Retrieved {len(data)} task instruction(s). Reference solutions are intentionally withheld."
        if data
        else "No task matched.",
        "data": data,
    }


def _my_progress(ctx: TenantContext, main_db: Session, agent_db: Session, args: LimitArgs) -> dict:
    days = main_db.execute(
        select(StudentDayProgress).where(StudentDayProgress.user_id == ctx.user_id).order_by(StudentDayProgress.id.desc()).limit(args.limit)
    ).scalars().all()
    concepts = main_db.execute(
        select(StudentConceptProgress.status, func.count(StudentConceptProgress.id))
        .where(StudentConceptProgress.user_id == ctx.user_id)
        .group_by(StudentConceptProgress.status)
    ).all()
    tasks = main_db.execute(
        select(func.count(StudentTaskAttempt.id), func.sum(StudentTaskAttempt.is_submitted))
        .where(StudentTaskAttempt.user_id == ctx.user_id)
    ).one()
    latest_plan = main_db.execute(
        select(Plan).where(Plan.user_id == ctx.user_id).order_by(Plan.created_at.desc()).limit(1)
    ).scalar_one_or_none()
    return {
        "summary": "Your progress summary (self-scoped).",
        "data": {
            "recent_days": [{"day_id": d.day_id, "status": d.status, "completed_at": d.completed_at.isoformat() if d.completed_at else None} for d in days],
            "concept_status_counts": {status: count for status, count in concepts},
            "task_attempts": int(tasks[0] or 0),
            "tasks_submitted": int(tasks[1] or 0),
            "latest_plan": {"id": latest_plan.id, "target_role": latest_plan.target_role, "created_at": latest_plan.created_at.isoformat()} if latest_plan else None,
        },
        "sources": [],
    }


def _my_projects(ctx: TenantContext, main_db: Session, agent_db: Session, args: EmptyArgs) -> dict:
    rows = main_db.execute(
        select(StudentProject, ProjectTemplate)
        .join(ProjectTemplate, ProjectTemplate.id == StudentProject.template_id)
        .where(StudentProject.user_id == ctx.user_id)
        .order_by(StudentProject.id.desc())
        .limit(20)
    ).all()
    data = [
        {
            "student_project_id": sp.id,
            "title": template.title,
            "status": sp.status,
            "current_milestone_index": sp.current_milestone_index,
            "completed_at": sp.completed_at.isoformat() if sp.completed_at else None,
        }
        for sp, template in rows
    ]
    return {"summary": f"You have {len(data)} project(s)." if data else "You have no enrolled projects yet.", "data": data}


def _my_notifications(ctx: TenantContext, main_db: Session, agent_db: Session, args: NotificationsArgs) -> dict:
    stmt = select(Notification).where(Notification.user_id == ctx.user_id)
    if args.unread_only:
        stmt = stmt.where(Notification.is_read.is_(False))
    items = main_db.execute(stmt.order_by(Notification.created_at.desc()).limit(args.limit)).scalars().all()
    unread = main_db.execute(
        select(func.count(Notification.id)).where(Notification.user_id == ctx.user_id, Notification.is_read.is_(False))
    ).scalar_one()
    return {
        "summary": f"You have {int(unread or 0)} unread notification(s).",
        "data": [
            {"id": n.id, "title": n.title, "type": n.type, "is_read": n.is_read, "link": n.link, "created_at": n.created_at.isoformat() if n.created_at else None}
            for n in items
        ],
    }


def _college_summary(ctx: TenantContext, main_db: Session, agent_db: Session, args: EmptyArgs) -> dict:
    if ctx.role not in ("college_admin", "head_admin"):
        raise PermissionError("College summary is not available for this role.")
    if ctx.role == "college_admin" and ctx.college_id is None:
        return {"summary": "Your account is not linked to a college.", "data": {}}
    college = main_db.get(College, ctx.college_id) if ctx.college_id else None
    base = select(func.count(User.id)).where(User.role == "student")
    if ctx.role == "college_admin":
        base = base.where(User.college_id == ctx.college_id)
    total = main_db.execute(base).scalar_one()
    active = main_db.execute(base.where(User.is_active.is_(True))).scalar_one()
    plans = main_db.execute(
        select(func.count(Plan.id)).join(User, User.id == Plan.user_id).where(
            User.role == "student", User.college_id == ctx.college_id
        ) if ctx.role == "college_admin" else select(func.count(Plan.id))
    ).scalar_one()
    return {
        "summary": f"{college.name if college else 'Platform'} summary.",
        "data": {
            "college": college.name if college else "All colleges",
            "students": int(total or 0),
            "active_students": int(active or 0),
            "plans": int(plans or 0),
        },
    }


def _college_student_detail(ctx: TenantContext, main_db: Session, agent_db: Session, args: CollegeStudentArgs) -> dict:
    if ctx.role not in ("college_admin", "head_admin"):
        raise PermissionError("Student detail is not available for this role.")
    student = main_db.get(User, args.student_id)
    if not student or student.role != "student":
        return {"summary": "Student not found.", "data": {}}
    if ctx.role == "college_admin" and student.college_id != ctx.college_id:
        raise PermissionError("Cross-college access denied.")
    plan_count = main_db.execute(select(func.count(Plan.id)).where(Plan.user_id == student.id)).scalar_one()
    return {
        "summary": f"Summary for student #{student.id}.",
        "data": {
            "student_id": student.id,
            "full_name": student.full_name,
            "college_id": student.college_id,
            "is_active": student.is_active,
            "plans": int(plan_count or 0),
        },
    }


def _platform_stats(ctx: TenantContext, main_db: Session, agent_db: Session, args: EmptyArgs) -> dict:
    if ctx.role != "head_admin":
        raise PermissionError("Platform statistics are available to head administrators only.")
    counts = {
        "users": main_db.execute(select(func.count(User.id))).scalar_one(),
        "students": main_db.execute(select(func.count(User.id)).where(User.role == "student")).scalar_one(),
        "colleges": main_db.execute(select(func.count(College.id))).scalar_one(),
        "plans": main_db.execute(select(func.count(Plan.id))).scalar_one(),
        "audit_logs": main_db.execute(select(func.count(AuditLog.id))).scalar_one(),
    }
    return {"summary": "Platform aggregate statistics (no personal data).", "data": {k: int(v or 0) for k, v in counts.items()}}


def _audit_summary(ctx: TenantContext, main_db: Session, agent_db: Session, args: LimitArgs) -> dict:
    if ctx.role not in ("college_admin", "head_admin"):
        raise PermissionError("Audit summary is not available for this role.")
    stmt = select(AuditLog)
    if ctx.role == "college_admin":
        stmt = stmt.where(AuditLog.target_college_id == ctx.college_id)
    rows = main_db.execute(stmt.order_by(AuditLog.created_at.desc()).limit(args.limit)).scalars().all()
    return {
        "summary": f"Retrieved {len(rows)} recent audit record(s).",
        "data": [
            {"action": r.action, "actor_role": r.actor_role, "college_id": r.target_college_id, "created_at": r.created_at.isoformat() if r.created_at else None}
            for r in rows
        ],
    }


_ERROR_CATALOG = {
    401: "Authentication failed. The token is missing, expired, revoked or has an outdated token version. Sign in again.",
    403: "Access denied. Your role, college or ownership does not permit this action, the account is inactive, or a password change is required.",
    404: "The resource was not found, or it belongs to another tenant and is intentionally hidden.",
    422: "The request payload failed validation. Check required fields, formats and academic rules such as BCA/MCA semester limits.",
    429: "A rate limit or quota was reached. Wait for the window to reset.",
    500: "The server hit an unexpected error. Retry once, then report the path and time.",
    503: "A required service is unavailable. Retry later.",
}


def _error_explanation(ctx: TenantContext, main_db: Session, agent_db: Session, args: ErrorExplanationArgs) -> dict:
    text = _ERROR_CATALOG.get(args.status_code or 0)
    if not text:
        text = "Share the HTTP status code and the visible error message so the cause can be narrowed down."
    return {"summary": text, "data": {"status_code": args.status_code, "message": args.message}}


def _platform_health(ctx: TenantContext, main_db: Session, agent_db: Session, args: EmptyArgs) -> dict:
    main_ok = agent_ok = False
    try:
        main_db.execute(select(1))
        main_ok = True
    except Exception:
        main_ok = False
    try:
        agent_db.execute(select(1))
        agent_ok = True
    except Exception:
        agent_ok = False
    model = llm_status()
    return {
        "summary": "Health snapshot.",
        "data": {
            "main_db": "ok" if main_ok else "error",
            "agent_db": "ok" if agent_ok else "error",
            "model": model,
        },
    }


def _agent_status(ctx: TenantContext, main_db: Session, agent_db: Session, args: EmptyArgs) -> dict:
    return {"summary": "Local assistant runtime status.", "data": {"model": llm_status(), "embedding": embedding_status()}}


def _update_learning_goal(ctx: TenantContext, main_db: Session, agent_db: Session, args: UpdateLearningGoalArgs) -> dict:
    if args.hours_per_week is None and not (args.short_goal or "").strip():
        raise ValueError("Provide hours_per_week and/or short_goal.")
    profile = main_db.execute(select(Profile).where(Profile.user_id == ctx.user_id)).scalar_one_or_none()
    if not profile:
        raise ValueError("Profile not found. Complete onboarding first.")
    changes: dict[str, Any] = {}
    if args.hours_per_week is not None:
        profile.hours_per_week = args.hours_per_week
        changes["hours_per_week"] = args.hours_per_week
    if args.short_goal is not None:
        profile.short_goal = args.short_goal.strip()
        changes["short_goal"] = profile.short_goal
    main_db.commit()
    from app.services.audit_service import log_event

    log_event(
        main_db,
        action="agent_update_learning_goal",
        actor_user=main_db.get(User, ctx.user_id),
        target_user_id=ctx.user_id,
        target_college_id=ctx.college_id,
        details={"changes": changes},
    )
    return {"summary": "Your learning goal was updated.", "data": changes}


def _mark_notification_read(ctx: TenantContext, main_db: Session, agent_db: Session, args: MarkNotificationReadArgs) -> dict:
    notification = main_db.get(Notification, args.notification_id)
    if not notification or notification.user_id != ctx.user_id:
        raise ValueError("Notification not found.")
    if notification.is_read:
        return {"summary": "Notification was already read.", "data": {"id": notification.id, "is_read": True}}
    notification.is_read = True
    main_db.commit()
    from app.services.audit_service import log_event

    log_event(
        main_db,
        action="agent_mark_notification_read",
        actor_user=main_db.get(User, ctx.user_id),
        target_user_id=ctx.user_id,
        target_college_id=ctx.college_id,
        details={"notification_id": notification.id},
    )
    return {"summary": "Notification marked as read.", "data": {"id": notification.id, "is_read": True}}


# --------------------------------------------------------------------------- registry

_TOOLS: tuple[ToolSpec, ...] = (
    ToolSpec("knowledge_search", "Search permission-filtered verified platform knowledge.", KnowledgeSearchArgs, frozenset({"student", "college_admin", "head_admin"}), False, _knowledge_search),
    ToolSpec("navigation_help", "Explain where a page or feature lives and how to reach it.", NavigationArgs, frozenset({"student", "college_admin", "head_admin"}), False, _navigation_help),
    ToolSpec("curriculum_search", "Search published curriculum weeks and days.", CurriculumSearchArgs, frozenset({"student", "college_admin", "head_admin"}), False, _curriculum_search),
    ToolSpec("task_instructions", "Explain task statements, criteria and hints without revealing reference solutions.", TaskInstructionsArgs, frozenset({"student", "college_admin", "head_admin"}), False, _task_instructions),
    ToolSpec("my_progress", "Summarise the caller's own learning progress.", LimitArgs, frozenset({"student"}), False, _my_progress),
    ToolSpec("my_projects", "List the caller's own projects and status.", EmptyArgs, frozenset({"student"}), False, _my_projects),
    ToolSpec("my_notifications", "List the caller's own notifications.", NotificationsArgs, frozenset({"student"}), False, _my_notifications),
    ToolSpec("college_summary", "Summarise the caller's college roster and activity.", EmptyArgs, frozenset({"college_admin", "head_admin"}), False, _college_summary),
    ToolSpec("college_student_detail", "Read a student summary within the caller's college.", CollegeStudentArgs, frozenset({"college_admin", "head_admin"}), False, _college_student_detail),
    ToolSpec("platform_stats", "Aggregate platform statistics without personal data.", EmptyArgs, frozenset({"head_admin"}), False, _platform_stats),
    ToolSpec("audit_summary", "Summarise recent audit records within scope.", LimitArgs, frozenset({"college_admin", "head_admin"}), False, _audit_summary),
    ToolSpec("error_explanation", "Explain an HTTP status or error message.", ErrorExplanationArgs, frozenset({"student", "college_admin", "head_admin"}), False, _error_explanation),
    ToolSpec("platform_health", "Report platform, database and model health.", EmptyArgs, frozenset({"student", "college_admin", "head_admin"}), False, _platform_health),
    ToolSpec("agent_status", "Report which local model or fallback is active.", EmptyArgs, frozenset({"student", "college_admin", "head_admin"}), False, _agent_status),
    ToolSpec(
        "update_my_learning_goal",
        "Update your own weekly study hours and short learning goal. Requires explicit approval.",
        UpdateLearningGoalArgs,
        frozenset({"student"}),
        True,
        _update_learning_goal,
        requires_approval=True,
        audit_action="agent_update_learning_goal",
    ),
    ToolSpec(
        "mark_my_notification_read",
        "Mark one of your own notifications as read. Requires explicit approval.",
        MarkNotificationReadArgs,
        frozenset({"student"}),
        True,
        _mark_notification_read,
        requires_approval=True,
        audit_action="agent_mark_notification_read",
    ),
)

_REGISTRY: dict[str, ToolSpec] = {tool.name: tool for tool in _TOOLS}


def get_tool(name: str) -> ToolSpec | None:
    return _REGISTRY.get(name)


def list_tools(role: str, include_writes: bool = True) -> list[dict[str, Any]]:
    return [
        tool.to_public()
        for tool in _TOOLS
        if role in tool.roles and (include_writes or not tool.write)
    ]


def is_allowed(name: str, role: str) -> bool:
    tool = _REGISTRY.get(name)
    return bool(tool and role in tool.roles)


def run_tool(name: str, args_raw: dict[str, Any], ctx: TenantContext, main_db: Session, agent_db: Session) -> dict[str, Any]:
    """Validate and execute a read-only tool. Write tools must go through approvals."""
    tool = _REGISTRY.get(name)
    if not tool:
        raise ValueError(f"Unknown tool '{name}'.")
    if ctx.role not in tool.roles:
        raise PermissionError(f"Tool '{name}' is not permitted for role '{ctx.role}'.")
    if tool.write:
        raise PermissionError(f"Tool '{name}' is a write tool and must be approved before execution.")
    args = tool.args_model.model_validate(args_raw or {})
    return tool.handler(ctx, main_db, agent_db, args)


def execute_write(name: str, args_raw: dict[str, Any], ctx: TenantContext, main_db: Session, agent_db: Session) -> dict[str, Any]:
    """Execute an approved write tool. Called only by the approval service."""
    tool = _REGISTRY.get(name)
    if not tool or not tool.write:
        raise ValueError(f"Tool '{name}' is not an approvable write tool.")
    if ctx.role not in tool.roles:
        raise PermissionError(f"Tool '{name}' is not permitted for role '{ctx.role}'.")
    args = tool.args_model.model_validate(args_raw or {})
    return tool.handler(ctx, main_db, agent_db, args)
