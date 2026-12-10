"""Head Admin & College Admin Pilot Monitoring API.
Provides real-time cohort tracking, student velocity monitoring, stuck-student identification,
and aggregated 9-dimension feedback analytics for the 14-day college pilot.
"""

from datetime import datetime, timezone, timedelta
import logging
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session
from sqlalchemy import select, func, or_, desc

from app.api.deps import get_db, require_admin
from app.models.user import User
from app.models.profile import Profile
from app.models.domain import Domain
from app.models.college import College
from app.models.curriculum import (
    CurriculumWeek,
    CurriculumDay,
    DayTask,
    StudentDayProgress,
    StudentTaskAttempt,
    StudentPilotFeedback,
)

logger = logging.getLogger("opportunity.api.admin_pilot")

router = APIRouter(prefix="/admin/pilot", tags=["admin_pilot"])


class CollegeInfo(BaseModel):
    id: int
    name: str
    college_code: str
    student_count: int = 0

    model_config = ConfigDict(from_attributes=True)


class StudentPilotSummary(BaseModel):
    student_id: int
    name: str
    email: str
    college_id: int | None = None
    college_name: str | None = None
    active_domain: str | None = None
    domain_id: int | None = None
    days_completed: int = 0
    tasks_passed: int = 0
    tasks_pending: int = 0
    total_attempts: int = 0
    last_active_at: datetime | None = None
    is_stuck: bool = False
    stuck_reason: str | None = None
    feedback_count: int = 0

    model_config = ConfigDict(from_attributes=True)


class TechnicalProblemReport(BaseModel):
    student_name: str
    student_email: str
    domain_name: str | None
    day_number: int | None
    technical_problems: str
    created_at: datetime


class CohortOverviewResponse(BaseModel):
    cohort_summary: dict[str, Any]
    students: list[StudentPilotSummary]
    recent_technical_problems: list[TechnicalProblemReport]
    available_colleges: list[CollegeInfo] = []
    selected_college: CollegeInfo | None = None


@router.get(
    "/cohort-overview",
    response_model=CohortOverviewResponse,
    status_code=status.HTTP_200_OK,
    summary="Get comprehensive cohort progress, stuck student alerts, and 9-dimension feedback summary",
)
def get_cohort_overview(
    domain_id: int | None = Query(default=None, description="Optional domain filter"),
    college_id: int | None = Query(default=None, description="Optional college filter"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
) -> CohortOverviewResponse:
    now = datetime.now(timezone.utc)
    inactivity_threshold = now - timedelta(days=2)

    # 1. Determine active college filtering & role-based restrictions
    active_college_id: int | None = None
    if current_admin.role == "college_admin":
        if not current_admin.college_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="College administrator account is not assigned to any college.",
            )
        active_college_id = current_admin.college_id
    elif current_admin.role == "head_admin":
        active_college_id = college_id

    # 2. Validate selected college if specified
    selected_college_obj: College | None = None
    if active_college_id:
        selected_college_obj = db.get(College, active_college_id)
        if not selected_college_obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"College ID {active_college_id} not found.",
            )

    # 3. Colleges metadata & student counts
    college_counts_stmt = (
        select(User.college_id, func.count(User.id))
        .where(User.role == "student", User.is_active == True)
        .group_by(User.college_id)
    )
    college_counts = dict(db.execute(college_counts_stmt).all())

    colleges_stmt = select(College).order_by(College.name)
    all_colleges = db.execute(colleges_stmt).scalars().all()
    college_names = {c.id: c.name for c in all_colleges}

    if current_admin.role == "college_admin":
        available_colleges = [
            CollegeInfo(
                id=c.id,
                name=c.name,
                college_code=c.college_code,
                student_count=college_counts.get(c.id, 0),
            )
            for c in all_colleges
            if c.id == current_admin.college_id
        ]
    else:
        available_colleges = [
            CollegeInfo(
                id=c.id,
                name=c.name,
                college_code=c.college_code,
                student_count=college_counts.get(c.id, 0),
            )
            for c in all_colleges
        ]

    selected_college_info = None
    if selected_college_obj:
        selected_college_info = CollegeInfo(
            id=selected_college_obj.id,
            name=selected_college_obj.name,
            college_code=selected_college_obj.college_code,
            student_count=college_counts.get(selected_college_obj.id, 0),
        )

    # 4. Fetch students respecting college filter
    student_query = select(User).where(User.role == "student", User.is_active == True)
    if active_college_id:
        student_query = student_query.where(User.college_id == active_college_id)
    students_list = db.execute(student_query).scalars().all()

    # Domain cache
    domains = {d.id: d.name for d in db.execute(select(Domain)).scalars().all()}

    # Total tasks per domain (Days 1-14)
    # Exclude FDE (Domain 5) from student expectations
    pilot_domains = [1, 2, 3, 4]

    domain_total_tasks: dict[int, int] = {}
    for d_id in domains.keys():
        t_count = db.execute(
            select(func.count(DayTask.id))
            .join(CurriculumDay, DayTask.day_id == CurriculumDay.id)
            .join(CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id)
            .where(CurriculumWeek.domain_id == d_id, CurriculumWeek.week_number <= 2)
        ).scalar() or 0
        domain_total_tasks[d_id] = t_count

    student_summaries: list[StudentPilotSummary] = []
    domain_dist: dict[str, int] = {}
    stuck_count = 0
    active_students_count = 0

    for stu in students_list:
        # Determine student active domain from profile or target_domain_id
        profile = db.execute(select(Profile).where(Profile.user_id == stu.id)).scalar_one_or_none()
        s_domain_id = profile.domain_id if profile and profile.domain_id else 1
        s_domain_name = domains.get(s_domain_id, "Python Developer")

        if domain_id and s_domain_id != domain_id:
            continue

        domain_dist[s_domain_name] = domain_dist.get(s_domain_name, 0) + 1

        # Days completed
        days_comp = db.execute(
            select(func.count(StudentDayProgress.id))
            .where(
                StudentDayProgress.user_id == stu.id,
                StudentDayProgress.status == "completed",
            )
        ).scalar() or 0

        # Task attempts for this student
        attempts = db.execute(
            select(StudentTaskAttempt).where(StudentTaskAttempt.user_id == stu.id)
        ).scalars().all()

        total_attempts = len(attempts)
        passed_attempts = [
            a for a in attempts
            if a.is_submitted and ((a.auto_grade_score is not None and a.auto_grade_score >= 80.0) or a.self_check_passed)
        ]
        tasks_passed = len(passed_attempts)
        total_expected_tasks = domain_total_tasks.get(s_domain_id, 14)
        tasks_pending = max(0, total_expected_tasks - tasks_passed)

        # Feedback count
        fb_count = db.execute(
            select(func.count(StudentPilotFeedback.id))
            .where(StudentPilotFeedback.user_id == stu.id)
        ).scalar() or 0

        def make_aware(dt: datetime | None) -> datetime | None:
            if dt is None:
                return None
            if dt.tzinfo is None:
                return dt.replace(tzinfo=timezone.utc)
            return dt

        # Last active timestamp
        last_active = make_aware(stu.created_at)
        for a in attempts:
            a_sub = make_aware(a.submitted_at)
            if a_sub and (not last_active or a_sub > last_active):
                last_active = a_sub

        # Stuck detection:
        # 1. Any task with >= 3 failed attempts
        # 2. Inactive > 2 days while tasks are still pending
        is_stuck = False
        stuck_reason = None

        task_failure_counts: dict[int, int] = {}
        for a in attempts:
            if not ((a.auto_grade_score is not None and a.auto_grade_score >= 80.0) or a.self_check_passed):
                task_failure_counts[a.task_id] = task_failure_counts.get(a.task_id, 0) + 1

        for t_id, fails in task_failure_counts.items():
            if fails >= 3:
                is_stuck = True
                stuck_reason = f"Stuck on Task #{t_id} with {fails} failed attempts."
                break

        if not is_stuck and tasks_pending > 0 and last_active and last_active < inactivity_threshold:
            is_stuck = True
            inactive_days = (now - last_active).days
            stuck_reason = f"Inactive for {inactive_days} days with {tasks_pending} tasks pending."

        if is_stuck:
            stuck_count += 1

        if last_active and last_active >= (now - timedelta(days=7)):
            active_students_count += 1

        student_summaries.append(
            StudentPilotSummary(
                student_id=stu.id,
                name=stu.full_name or "Student",
                email=stu.email,
                college_id=stu.college_id,
                college_name=college_names.get(stu.college_id) if stu.college_id else None,
                active_domain=s_domain_name,
                domain_id=s_domain_id,
                days_completed=days_comp,
                tasks_passed=tasks_passed,
                tasks_pending=tasks_pending,
                total_attempts=total_attempts,
                last_active_at=last_active,
                is_stuck=is_stuck,
                stuck_reason=stuck_reason,
                feedback_count=fb_count,
            )
        )

    # 5. Aggregated feedback metrics across the 7 numeric dimensions (strictly respecting college filter)
    fb_query = select(
        func.avg(StudentPilotFeedback.lesson_clarity),
        func.avg(StudentPilotFeedback.topic_difficulty),
        func.avg(StudentPilotFeedback.practical_usefulness),
        func.avg(StudentPilotFeedback.task_difficulty),
        func.avg(StudentPilotFeedback.hints_quality),
        func.avg(StudentPilotFeedback.evaluation_feedback_quality),
        func.avg(StudentPilotFeedback.concept_confidence),
        func.count(StudentPilotFeedback.id),
    ).join(User, StudentPilotFeedback.user_id == User.id)

    if active_college_id:
        fb_query = fb_query.where(User.college_id == active_college_id)

    fb_stats = db.execute(fb_query).first()

    avg_feedback = {
        "lesson_clarity": round(float(fb_stats[0] or 0.0), 2),
        "topic_difficulty": round(float(fb_stats[1] or 0.0), 2),
        "practical_usefulness": round(float(fb_stats[2] or 0.0), 2),
        "task_difficulty": round(float(fb_stats[3] or 0.0), 2),
        "hints_quality": round(float(fb_stats[4] or 0.0), 2),
        "evaluation_feedback_quality": round(float(fb_stats[5] or 0.0), 2),
        "concept_confidence": round(float(fb_stats[6] or 0.0), 2),
        "total_feedbacks_submitted": int(fb_stats[7] or 0),
        "total_feedback_submissions": int(fb_stats[7] or 0),
    }

    # 6. Recent technical problems (strictly respecting college filter)
    tech_query = (
        select(StudentPilotFeedback)
        .join(User, StudentPilotFeedback.user_id == User.id)
        .where(StudentPilotFeedback.technical_problems.is_not(None))
        .where(func.length(StudentPilotFeedback.technical_problems) > 2)
    )
    if active_college_id:
        tech_query = tech_query.where(User.college_id == active_college_id)

    tech_problems = db.execute(
        tech_query.order_by(desc(StudentPilotFeedback.created_at)).limit(10)
    ).scalars().all()

    recent_issues: list[TechnicalProblemReport] = []
    for tp in tech_problems:
        stu_user = db.get(User, tp.user_id)
        cur_day = db.get(CurriculumDay, tp.day_id)
        dom_name = domains.get(tp.domain_id, "Unknown")
        recent_issues.append(
            TechnicalProblemReport(
                student_name=stu_user.full_name if stu_user else "Student",
                student_email=stu_user.email if stu_user else "",
                domain_name=dom_name,
                day_number=cur_day.day_number if cur_day else None,
                technical_problems=tp.technical_problems or "",
                created_at=tp.created_at,
            )
        )

    cohort_summary = {
        "total_students": len(student_summaries),
        "active_students": active_students_count,
        "stuck_students_count": stuck_count,
        "domain_distribution": domain_dist,
        "average_feedback": avg_feedback,
        "selected_college_id": active_college_id,
        "selected_college_name": selected_college_obj.name if selected_college_obj else "All Colleges",
        "selected_college_code": selected_college_obj.college_code if selected_college_obj else None,
        "selected_college_student_count": len(student_summaries) if active_college_id else sum(college_counts.values()),
    }

    return CohortOverviewResponse(
        cohort_summary=cohort_summary,
        students=student_summaries,
        recent_technical_problems=recent_issues,
        available_colleges=available_colleges,
        selected_college=selected_college_info,
    )
