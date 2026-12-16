from datetime import date, datetime, timedelta, timezone
from collections import Counter
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.models.daily_activity import DailyActivity
from app.models.plan import Plan, PlanStep
from app.schemas.activity import (
    ActivityDayItem,
    StreakResponse,
    TaskSubmissionResponse,
)


def record_step_activity(
    db: Session,
    user_id: int,
    plan_step_id: int,
    activity_type: str,
    submission_content: str,
) -> TaskSubmissionResponse:
    """Records student's day task solution, automatically marks the step completed, and updates streak."""
    # Verify plan step and user ownership
    stmt = (
        select(PlanStep)
        .join(Plan, PlanStep.plan_id == Plan.id)
        .where(PlanStep.id == plan_step_id, Plan.user_id == user_id)
    )
    step = db.scalar(stmt)
    if not step:
        raise ValueError("Plan step not found or unauthorized.")

    today = datetime.now(timezone.utc).date()
    now_utc = datetime.now(timezone.utc)

    # Save daily activity record
    activity = DailyActivity(
        user_id=user_id,
        plan_step_id=plan_step_id,
        activity_type=activity_type,
        submission_content=submission_content.strip(),
        activity_date=today,
        created_at=now_utc,
    )
    db.add(activity)

    # SECURITY (M-SEC-03, Batch F): recording an activity is evidence of work
    # submitted, but it must not by itself complete the plan step. Completion
    # requires the same server-recorded lesson evidence enforced by
    # toggle_plan_step (_step_completion_evidence). An already-completed
    # step is never downgraded by this path.
    if not step.is_done:
        from app.services.plan_service import _step_completion_evidence

        plan = db.execute(select(Plan).where(Plan.id == step.plan_id)).scalar_one_or_none()
        evidence_ok = False
        if plan is not None:
            try:
                evidence_ok, _detail = _step_completion_evidence(db, user_id, plan, step)
            except Exception:
                evidence_ok = False
        if evidence_ok:
            step.is_done = True
            if not step.completed_at:
                step.completed_at = now_utc

    db.commit()
    db.refresh(activity)

    # Synchronize curriculum day progress with plan step completion
    if step.is_done:
        try:
            from app.services.curriculum_service import sync_plan_steps_to_curriculum
            sync_plan_steps_to_curriculum(db, user_id, step.plan_id)
        except Exception:
            pass

    streak_info = get_user_streak(db, user_id)

    return TaskSubmissionResponse(
        id=activity.id,
        plan_step_id=step.id,
        activity_type=activity.activity_type,
        submission_content=activity.submission_content,
        activity_date=activity.activity_date,
        created_at=activity.created_at,
        step_is_done=step.is_done,
        current_streak=streak_info.current_streak,
    )


def get_user_streak(db: Session, user_id: int) -> StreakResponse:
    """Calculates active streak, historical best streak, and generates 60-day calendar heatmap data."""
    # Query all activity dates from daily_activities
    act_stmt = select(DailyActivity.activity_date).where(DailyActivity.user_id == user_id)
    activity_dates = set(db.scalars(act_stmt).all())

    # Also query completed dates from PlanSteps
    step_stmt = (
        select(PlanStep.completed_at)
        .join(Plan, PlanStep.plan_id == Plan.id)
        .where(Plan.user_id == user_id, PlanStep.is_done == True, PlanStep.completed_at.is_not(None))
    )
    for c_at in db.scalars(step_stmt).all():
        if c_at:
            activity_dates.add(c_at.date() if isinstance(c_at, datetime) else c_at)

    today = datetime.now(timezone.utc).date()
    yesterday = today - timedelta(days=1)

    # Calculate current streak
    current_streak = 0
    if today in activity_dates:
        current_streak += 1
        check_date = yesterday
        while check_date in activity_dates:
            current_streak += 1
            check_date -= timedelta(days=1)
    elif yesterday in activity_dates:
        current_streak += 1
        check_date = yesterday - timedelta(days=1)
        while check_date in activity_dates:
            current_streak += 1
            check_date -= timedelta(days=1)

    # Calculate longest historical streak
    sorted_dates = sorted(activity_dates)
    longest_streak = 0
    temp_streak = 0
    prev_date = None

    for d in sorted_dates:
        if prev_date is None:
            temp_streak = 1
        elif (d - prev_date).days == 1:
            temp_streak += 1
        elif (d - prev_date).days == 0:
            pass  # duplicate
        else:
            temp_streak = 1
        if temp_streak > longest_streak:
            longest_streak = temp_streak
        prev_date = d

    # 60-day activity calendar
    # Count occurrences per day in last 60 days
    all_dates_query = select(DailyActivity.activity_date).where(DailyActivity.user_id == user_id)
    counts = Counter(db.scalars(all_dates_query).all())

    calendar_items: list[ActivityDayItem] = []
    for i in range(59, -1, -1):
        target_day = today - timedelta(days=i)
        calendar_items.append(
            ActivityDayItem(
                date=target_day.isoformat(),
                count=counts.get(target_day, 0) + (1 if target_day in activity_dates and target_day not in counts else 0),
            )
        )

    last_active = sorted_dates[-1].isoformat() if sorted_dates else None

    return StreakResponse(
        current_streak=current_streak,
        longest_streak=max(longest_streak, current_streak),
        total_activities=sum(counts.values()),
        last_active_date=last_active,
        activity_calendar=calendar_items,
    )
