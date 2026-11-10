import uuid
from datetime import datetime, timezone, timedelta
from typing import Any
from fastapi import HTTPException, status
from sqlalchemy import select, func, desc
from sqlalchemy.orm import Session

from app.models.cohort import CohortRequest, CohortCheckpoint
from app.models.college import College
from app.models.domain import Domain
from app.models.user import User
from app.models.profile import Profile
from app.models.diagnostic_test import DiagnosticTest
from app.models.plan import Plan
from app.schemas.cohort import (
    CohortGroupingItem,
    CohortGroupingsResponse,
    CohortRequestCreate,
    CohortRequestApprove,
)
from app.services.notification_service import notify_users, create_notification
from app.services.audit_service import log_event

MIN_COHORT_SIZE = 5


def get_college_cohort_groupings(db: Session, college_id: int) -> CohortGroupingsResponse:
    college = db.execute(select(College).where(College.id == college_id)).scalar_one_or_none()
    if not college:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="College not found.")

    domains = list(db.execute(select(Domain).order_by(Domain.id)).scalars().all())

    # Get all students of this college
    students = list(
        db.execute(
            select(User).where(User.college_id == college_id, User.role == "student")
        ).scalars().all()
    )
    total_students = len(students)
    student_ids = [s.id for s in students]

    # Map student profiles: student_id -> (domain_id, duration_months)
    profiles = list(
        db.execute(
            select(Profile).where(Profile.user_id.in_(student_ids))
        ).scalars().all()
    ) if student_ids else []
    student_profile_map = {p.user_id: p for p in profiles}

    # Map student starting level from DiagnosticTest or Plan
    diag_tests = list(
        db.execute(
            select(DiagnosticTest).where(
                DiagnosticTest.user_id.in_(student_ids),
                DiagnosticTest.is_completed.is_(True),
            ).order_by(desc(DiagnosticTest.completed_at))
        ).scalars().all()
    ) if student_ids else []
    student_level_map: dict[int, str] = {}
    for dt in diag_tests:
        if dt.user_id not in student_level_map and dt.starting_level:
            student_level_map[dt.user_id] = dt.starting_level.lower()

    plans = list(
        db.execute(
            select(Plan).where(Plan.user_id.in_(student_ids)).order_by(desc(Plan.created_at))
        ).scalars().all()
    ) if student_ids else []
    for pl in plans:
        if pl.user_id not in student_level_map and pl.starting_level:
            student_level_map[pl.user_id] = pl.starting_level.lower()

    # Query active/pending cohort requests for this college
    active_requests = list(
        db.execute(
            select(CohortRequest).where(
                CohortRequest.college_id == college_id,
                CohortRequest.status.in_(["requested", "approved", "active"]),
            )
        ).scalars().all()
    )
    req_map = {(r.domain_id, r.duration_months): r for r in active_requests}

    # Group students by domain and duration (3 and 6 months)
    items: list[CohortGroupingItem] = []
    for domain in domains:
        for duration in (3, 6):
            cohort_students = [
                s for s in students
                if s.id in student_profile_map
                and (
                    student_profile_map[s.id].domain_id == domain.id
                    or student_profile_map[s.id].target_role == domain.name
                )
                and (student_profile_map[s.id].duration_months or 3) == duration
            ]
            count = len(cohort_students)

            levels = {"beginner": 0, "intermediate": 0, "advanced": 0}
            for s in cohort_students:
                lvl = student_level_map.get(s.id, "beginner")
                if lvl in levels:
                    levels[lvl] += 1
                else:
                    levels["beginner"] += 1

            active_req = req_map.get((domain.id, duration))

            items.append(
                CohortGroupingItem(
                    domain_id=domain.id,
                    domain_name=domain.name,
                    duration_months=duration,
                    student_count=count,
                    is_eligible=(count >= MIN_COHORT_SIZE),
                    min_cohort_size=MIN_COHORT_SIZE,
                    level_distribution=levels,
                    active_request_id=active_req.id if active_req else None,
                    active_request_status=active_req.status if active_req else None,
                )
            )

    return CohortGroupingsResponse(
        items=items,
        min_cohort_size=MIN_COHORT_SIZE,
        total_students=total_students,
    )


def create_cohort_request(
    db: Session,
    college_id: int,
    payload: CohortRequestCreate,
    current_user: User,
) -> CohortRequest:
    college = db.execute(select(College).where(College.id == college_id)).scalar_one_or_none()
    if not college:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="College not found.")

    domain = db.execute(select(Domain).where(Domain.id == payload.domain_id)).scalar_one_or_none()
    if not domain:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Domain not found.")

    # Check for existing requested, approved, or active cohort request
    existing = db.execute(
        select(CohortRequest).where(
            CohortRequest.college_id == college_id,
            CohortRequest.domain_id == payload.domain_id,
            CohortRequest.duration_months == payload.duration_months,
            CohortRequest.status.in_(["requested", "approved", "active"]),
        )
    ).scalar_one_or_none()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"An active or pending cohort request already exists for {domain.name} ({payload.duration_months} Months).",
        )

    # Compute students count and level distribution
    students = list(
        db.execute(
            select(User).where(User.college_id == college_id, User.role == "student")
        ).scalars().all()
    )
    student_ids = [s.id for s in students]
    profiles = list(
        db.execute(select(Profile).where(Profile.user_id.in_(student_ids))).scalars().all()
    ) if student_ids else []
    student_profile_map = {p.user_id: p for p in profiles}

    cohort_students = [
        s for s in students
        if s.id in student_profile_map
        and (
            student_profile_map[s.id].domain_id == domain.id
            or student_profile_map[s.id].target_role == domain.name
        )
        and (student_profile_map[s.id].duration_months or 3) == payload.duration_months
    ]

    count = len(cohort_students)
    if count < MIN_COHORT_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Minimum cohort size of {MIN_COHORT_SIZE} students required to request program start. Current count: {count} students.",
        )

    levels = {"beginner": 0, "intermediate": 0, "advanced": 0}
    for s in cohort_students:
        levels["beginner"] += 1

    cohort_req = CohortRequest(
        college_id=college_id,
        domain_id=payload.domain_id,
        duration_months=payload.duration_months,
        student_count=count,
        starting_level_distribution=levels,
        proposed_start_date=payload.proposed_start_date,
        note=payload.note,
        status="requested",
        created_by_user_id=current_user.id,
    )
    db.add(cohort_req)
    db.commit()
    db.refresh(cohort_req)

    # Notify all head admins
    head_admins = list(db.execute(select(User).where(User.role == "head_admin")).scalars().all())
    head_admin_ids = [ha.id for ha in head_admins]
    notify_users(
        db=db,
        user_ids=head_admin_ids,
        title="New Program Start Request",
        message=f"{college.name} requested program start for {domain.name} ({payload.duration_months}M) with {count} students.",
        type="new_request",
        link="/admin/approvals",
    )

    log_event(
        db=db,
        action="cohort_request_create",
        actor_user=current_user,
        target_college_id=college_id,
        details={
            "cohort_request_id": cohort_req.id,
            "domain_id": payload.domain_id,
            "duration_months": payload.duration_months,
            "student_count": count,
            "proposed_start_date": str(payload.proposed_start_date),
        },
    )

    return cohort_req


def list_cohort_requests(
    db: Session,
    college_id: int | None = None,
    status_filter: str | None = None,
    page: int = 1,
    page_size: int = 50,
) -> tuple[list[CohortRequest], int]:
    stmt = select(CohortRequest)
    if college_id:
        stmt = stmt.where(CohortRequest.college_id == college_id)
    if status_filter:
        stmt = stmt.where(CohortRequest.status == status_filter)

    total = db.execute(select(func.count()).select_from(stmt.subquery())).scalar_one()

    stmt = stmt.order_by(desc(CohortRequest.created_at)).offset((page - 1) * page_size).limit(page_size)
    items = list(db.execute(stmt).scalars().all())
    return items, total


def approve_cohort_request(
    db: Session,
    request_id: int,
    payload: CohortRequestApprove,
    current_user: User,
) -> CohortRequest:
    cohort_req = db.execute(select(CohortRequest).where(CohortRequest.id == request_id)).scalar_one_or_none()
    if not cohort_req:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cohort request not found.")

    if cohort_req.status != "requested":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot approve request with current status '{cohort_req.status}'.",
        )

    start_date = payload.approved_start_date or cohort_req.proposed_start_date
    cohort_req.status = "approved"
    cohort_req.approved_start_date = start_date
    cohort_req.head_admin_note = payload.note

    # Generate Checkpoint Calendar (every 20 days)
    # 3 months: 4 checkpoints (Day 20, 40, 60, 80)
    # 6 months: 9 checkpoints (Day 20, 40, 60, 80, 100, 120, 140, 160, 180)
    num_checkpoints = 4 if cohort_req.duration_months == 3 else 9
    checkpoints: list[CohortCheckpoint] = []
    for i in range(1, num_checkpoints + 1):
        day_num = i * 20
        sched_date = start_date + timedelta(days=day_num)
        checkpoints.append(
            CohortCheckpoint(
                cohort_request_id=cohort_req.id,
                college_id=cohort_req.college_id,
                checkpoint_index=i,
                day_number=day_num,
                scheduled_date=sched_date,
                status="scheduled",
                mode="open_window",
            )
        )
    db.add_all(checkpoints)
    db.commit()
    db.refresh(cohort_req)

    # Notify College Admins
    college_admins = list(
        db.execute(
            select(User).where(User.college_id == cohort_req.college_id, User.role == "college_admin")
        ).scalars().all()
    )
    admin_ids = [a.id for a in college_admins]
    notify_users(
        db=db,
        user_ids=admin_ids,
        college_id=cohort_req.college_id,
        title="Program Start Request Approved!",
        message=f"Cohort program for {cohort_req.domain.name} ({cohort_req.duration_months}M) is approved. Checkpoint calendar generated starting {start_date.strftime('%Y-%m-%d')}.",
        type="request_approved",
        link="/college/cohorts",
    )

    # Notify enrolled students
    students = list(
        db.execute(
            select(User).where(User.college_id == cohort_req.college_id, User.role == "student")
        ).scalars().all()
    )
    student_ids = [s.id for s in students]
    notify_users(
        db=db,
        user_ids=student_ids,
        college_id=cohort_req.college_id,
        title="Curriculum Checkpoint Calendar Released",
        message=f"Official 20-day milestone schedule published for {cohort_req.domain.name}. Your first checkpoint is scheduled on {(start_date + timedelta(days=20)).strftime('%Y-%m-%d')}.",
        type="checkpoint_scheduled",
        link="/dashboard",
    )

    log_event(
        db=db,
        action="cohort_request_approve",
        actor_user=current_user,
        target_college_id=cohort_req.college_id,
        details={
            "cohort_request_id": cohort_req.id,
            "approved_start_date": str(start_date),
            "checkpoints_count": len(checkpoints),
            "note": payload.note,
        },
    )

    return cohort_req


def reject_cohort_request(
    db: Session,
    request_id: int,
    reason_note: str,
    current_user: User,
) -> CohortRequest:
    cohort_req = db.execute(select(CohortRequest).where(CohortRequest.id == request_id)).scalar_one_or_none()
    if not cohort_req:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cohort request not found.")

    if cohort_req.status != "requested":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot reject request with current status '{cohort_req.status}'.",
        )

    cohort_req.status = "rejected"
    cohort_req.head_admin_note = reason_note
    db.commit()
    db.refresh(cohort_req)

    # Notify College Admins
    college_admins = list(
        db.execute(
            select(User).where(User.college_id == cohort_req.college_id, User.role == "college_admin")
        ).scalars().all()
    )
    admin_ids = [a.id for a in college_admins]
    notify_users(
        db=db,
        user_ids=admin_ids,
        college_id=cohort_req.college_id,
        title="Program Start Request Rejected",
        message=f"Request for {cohort_req.domain.name} ({cohort_req.duration_months}M) was rejected. Reason: {reason_note}",
        type="request_rejected",
        link="/college/cohorts",
    )

    log_event(
        db=db,
        action="cohort_request_reject",
        actor_user=current_user,
        target_college_id=cohort_req.college_id,
        details={"cohort_request_id": cohort_req.id, "reason": reason_note},
    )

    return cohort_req


def request_checkpoint_approval(
    db: Session,
    checkpoint_id: int,
    request_note: str | None,
    current_user: User,
) -> CohortCheckpoint:
    cp = db.execute(select(CohortCheckpoint).where(CohortCheckpoint.id == checkpoint_id)).scalar_one_or_none()
    if not cp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Checkpoint not found.")

    if current_user.role == "college_admin" and cp.college_id != current_user.college_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot request approval for another college's checkpoint.")

    if cp.approval_status == "approved":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Milestone checkpoint is already approved by Head Admin.")

    cp.approval_status = "requested"
    cp.requested_at = datetime.now(timezone.utc)
    cp.request_note = request_note
    db.commit()
    db.refresh(cp)

    # Notify Head Admins
    head_admins = list(db.execute(select(User).where(User.role == "head_admin")).scalars().all())
    head_admin_ids = [ha.id for ha in head_admins]
    college_name = cp.college.name if cp.college else "College"
    domain_name = cp.cohort_request.domain.name if cp.cohort_request and cp.cohort_request.domain else "Domain"
    notify_users(
        db=db,
        user_ids=head_admin_ids,
        title="New Milestone Exam Request",
        message=f"{college_name} requested approval to conduct Milestone Exam #{cp.checkpoint_index} for {domain_name}.",
        type="milestone_request",
        link="/admin/approvals",
    )

    log_event(
        db=db,
        action="checkpoint_approval_request",
        actor_user=current_user,
        target_college_id=cp.college_id,
        details={
            "checkpoint_id": cp.id,
            "checkpoint_index": cp.checkpoint_index,
            "request_note": request_note,
        },
    )

    return cp


def approve_checkpoint(
    db: Session,
    checkpoint_id: int,
    approval_note: str | None,
    current_user: User,
) -> CohortCheckpoint:
    cp = db.execute(select(CohortCheckpoint).where(CohortCheckpoint.id == checkpoint_id)).scalar_one_or_none()
    if not cp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Checkpoint not found.")

    cp.approval_status = "approved"
    cp.approved_at = datetime.now(timezone.utc)
    cp.head_admin_approval_note = approval_note
    db.commit()
    db.refresh(cp)

    # Notify College Admins
    college_admins = list(
        db.execute(
            select(User).where(User.college_id == cp.college_id, User.role == "college_admin")
        ).scalars().all()
    )
    admin_ids = [a.id for a in college_admins]
    notify_users(
        db=db,
        user_ids=admin_ids,
        college_id=cp.college_id,
        title=f"Milestone Checkpoint #{cp.checkpoint_index} Approved!",
        message=f"Head Admin approved Milestone Checkpoint #{cp.checkpoint_index}. You now have full control to schedule the exact date, time, and session mode.",
        type="milestone_approved",
        link="/college/cohorts",
    )

    log_event(
        db=db,
        action="checkpoint_approval_approve",
        actor_user=current_user,
        target_college_id=cp.college_id,
        details={
            "checkpoint_id": cp.id,
            "checkpoint_index": cp.checkpoint_index,
            "approval_note": approval_note,
        },
    )

    return cp


def reject_checkpoint(
    db: Session,
    checkpoint_id: int,
    rejection_note: str,
    current_user: User,
) -> CohortCheckpoint:
    cp = db.execute(select(CohortCheckpoint).where(CohortCheckpoint.id == checkpoint_id)).scalar_one_or_none()
    if not cp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Checkpoint not found.")

    if not rejection_note or len(rejection_note.strip()) < 3:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A mandatory reason of at least 3 characters is required to reject a checkpoint request.",
        )

    cp.approval_status = "rejected"
    cp.head_admin_approval_note = rejection_note
    db.commit()
    db.refresh(cp)

    # Notify College Admins
    college_admins = list(
        db.execute(
            select(User).where(User.college_id == cp.college_id, User.role == "college_admin")
        ).scalars().all()
    )
    admin_ids = [a.id for a in college_admins]
    notify_users(
        db=db,
        user_ids=admin_ids,
        college_id=cp.college_id,
        title=f"Milestone Checkpoint #{cp.checkpoint_index} Request Rejected",
        message=f"Head Admin rejected the request for Milestone Checkpoint #{cp.checkpoint_index}. Reason: {rejection_note}",
        type="milestone_rejected",
        link="/college/cohorts",
    )

    log_event(
        db=db,
        action="checkpoint_approval_reject",
        actor_user=current_user,
        target_college_id=cp.college_id,
        details={
            "checkpoint_id": cp.id,
            "checkpoint_index": cp.checkpoint_index,
            "rejection_note": rejection_note,
        },
    )

    return cp


def schedule_checkpoint(
    db: Session,
    checkpoint_id: int,
    scheduled_date: datetime,
    mode: str,
    window_duration_hours: int,
    current_user: User,
) -> CohortCheckpoint:
    cp = db.execute(select(CohortCheckpoint).where(CohortCheckpoint.id == checkpoint_id)).scalar_one_or_none()
    if not cp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Checkpoint not found.")

    if current_user.role == "college_admin" and cp.college_id != current_user.college_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot schedule checkpoint for another college.")

    if cp.approval_status != "approved":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot schedule milestone exam: Head Admin approval is required first. Please submit an approval request.",
        )

    cp.scheduled_date = scheduled_date
    cp.mode = mode
    cp.window_duration_hours = window_duration_hours
    cp.status = "scheduled"

    if mode == "supervised":
        code = f"LAB-{uuid.uuid4().hex[:6].upper()}"
        cp.supervised_session_code = code
        cp.supervised_code_generated_at = datetime.now(timezone.utc)
    else:
        cp.supervised_session_code = None

    db.commit()
    db.refresh(cp)

    # Notify enrolled students
    students = list(
        db.execute(
            select(User).where(User.college_id == cp.college_id, User.role == "student")
        ).scalars().all()
    )
    student_ids = [s.id for s in students]
    notify_users(
        db=db,
        user_ids=student_ids,
        college_id=cp.college_id,
        title=f"Milestone Exam #{cp.checkpoint_index} Scheduled",
        message=f"Official Milestone Exam #{cp.checkpoint_index} has been scheduled for {scheduled_date.strftime('%Y-%m-%d %H:%M UTC')}. Questions remain confidential and locked until the exam begins.",
        type="checkpoint_scheduled",
        link="/dashboard",
    )

    log_event(
        db=db,
        action="checkpoint_scheduled",
        actor_user=current_user,
        target_college_id=cp.college_id,
        details={
            "checkpoint_id": cp.id,
            "checkpoint_index": cp.checkpoint_index,
            "scheduled_date": str(scheduled_date),
            "mode": mode,
            "window_duration_hours": window_duration_hours,
        },
    )

    return cp


def list_pending_checkpoint_approvals(db: Session) -> list[dict[str, Any]]:
    """Lists all checkpoint requests pending Head Admin approval."""
    stmt = (
        select(CohortCheckpoint)
        .where(CohortCheckpoint.approval_status == "requested")
        .order_by(CohortCheckpoint.requested_at.desc())
    )
    checkpoints = list(db.execute(stmt).scalars().all())

    results = []
    for cp in checkpoints:
        req = cp.cohort_request
        results.append(
            {
                "id": cp.id,
                "cohort_request_id": cp.cohort_request_id,
                "college_id": cp.college_id,
                "college_name": cp.college.name if cp.college else None,
                "domain_id": req.domain_id if req else None,
                "domain_name": req.domain.name if req and req.domain else None,
                "duration_months": req.duration_months if req else None,
                "student_count": req.student_count if req else 0,
                "checkpoint_index": cp.checkpoint_index,
                "day_number": cp.day_number,
                "scheduled_date": cp.scheduled_date,
                "approval_status": cp.approval_status,
                "requested_at": cp.requested_at,
                "request_note": cp.request_note,
                "mode": cp.mode,
            }
        )
    return results


def reschedule_checkpoint(
    db: Session,
    checkpoint_id: int,
    new_scheduled_date: datetime,
    reason: str,
    current_user: User,
) -> CohortCheckpoint:
    cp = db.execute(select(CohortCheckpoint).where(CohortCheckpoint.id == checkpoint_id)).scalar_one_or_none()
    if not cp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Checkpoint not found.")

    if current_user.role == "college_admin" and cp.college_id != current_user.college_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot reschedule checkpoint for another college.")

    if not reason or len(reason.strip()) < 3:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A mandatory reason of at least 3 characters is required to reschedule a checkpoint.",
        )

    old_date = cp.scheduled_date
    cp.scheduled_date = new_scheduled_date
    cp.reschedule_reason = reason
    db.commit()
    db.refresh(cp)

    # Notify enrolled students
    students = list(
        db.execute(
            select(User).where(User.college_id == cp.college_id, User.role == "student")
        ).scalars().all()
    )
    student_ids = [s.id for s in students]
    notify_users(
        db=db,
        user_ids=student_ids,
        college_id=cp.college_id,
        title=f"Checkpoint #{cp.checkpoint_index} Rescheduled",
        message=f"Checkpoint #{cp.checkpoint_index} rescheduled to {new_scheduled_date.strftime('%Y-%m-%d')}. Reason: {reason}",
        type="checkpoint_rescheduled",
        link="/dashboard",
    )

    log_event(
        db=db,
        action="checkpoint_reschedule",
        actor_user=current_user,
        target_college_id=cp.college_id,
        details={
            "checkpoint_id": cp.id,
            "checkpoint_index": cp.checkpoint_index,
            "old_date": str(old_date),
            "new_date": str(new_scheduled_date),
            "reason": reason,
        },
    )

    return cp


def set_checkpoint_mode(
    db: Session,
    checkpoint_id: int,
    mode: str,
    current_user: User,
) -> CohortCheckpoint:
    cp = db.execute(select(CohortCheckpoint).where(CohortCheckpoint.id == checkpoint_id)).scalar_one_or_none()
    if not cp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Checkpoint not found.")

    if current_user.role == "college_admin" and cp.college_id != current_user.college_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot alter checkpoint mode for another college.")

    cp.mode = mode
    if mode == "supervised":
        code = f"LAB-{uuid.uuid4().hex[:6].upper()}"
        cp.supervised_session_code = code
        cp.supervised_code_generated_at = datetime.now(timezone.utc)
    else:
        cp.supervised_session_code = None

    db.commit()
    db.refresh(cp)

    log_event(
        db=db,
        action="checkpoint_mode_update",
        actor_user=current_user,
        target_college_id=cp.college_id,
        details={
            "checkpoint_id": cp.id,
            "checkpoint_index": cp.checkpoint_index,
            "mode": mode,
            "has_session_code": bool(cp.supervised_session_code),
        },
    )

    return cp


def open_checkpoint_early(
    db: Session,
    checkpoint_id: int,
    current_user: User,
) -> CohortCheckpoint:
    cp = db.execute(select(CohortCheckpoint).where(CohortCheckpoint.id == checkpoint_id)).scalar_one_or_none()
    if not cp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Checkpoint not found.")

    if current_user.role == "college_admin" and cp.college_id != current_user.college_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot open checkpoint for another college.")

    cp.status = "open"
    cp.opened_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(cp)

    # Notify students
    students = list(
        db.execute(
            select(User).where(User.college_id == cp.college_id, User.role == "student")
        ).scalars().all()
    )
    student_ids = [s.id for s in students]
    notify_users(
        db=db,
        user_ids=student_ids,
        college_id=cp.college_id,
        title=f"Checkpoint #{cp.checkpoint_index} Opened Early",
        message=f"Checkpoint #{cp.checkpoint_index} has been opened early by your campus administrator. You may now attempt the evaluation.",
        type="checkpoint_opened",
        link="/dashboard",
    )

    log_event(
        db=db,
        action="checkpoint_open_early",
        actor_user=current_user,
        target_college_id=cp.college_id,
        details={"checkpoint_id": cp.id, "checkpoint_index": cp.checkpoint_index},
    )

    return cp


def verify_supervised_code(
    db: Session,
    college_id: int | None,
    checkpoint_index: int,
    session_code: str,
) -> bool:
    if not college_id:
        return True

    # Find the active or open checkpoint for this college and index
    cp = db.execute(
        select(CohortCheckpoint).where(
            CohortCheckpoint.college_id == college_id,
            CohortCheckpoint.checkpoint_index == checkpoint_index,
            CohortCheckpoint.mode == "supervised",
        )
    ).scalar_one_or_none()

    if not cp:
        # Not in supervised mode
        return True

    if not cp.supervised_session_code or cp.supervised_session_code.strip().upper() != session_code.strip().upper():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid supervised session code. Please verify the 6-character code with your lab administrator.",
        )
    return True
