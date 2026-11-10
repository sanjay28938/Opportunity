from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import (
    get_current_user,
    require_head_admin,
    require_college_admin,
    require_admin,
    get_db,
)
from app.models.user import User
from app.models.cohort import CohortRequest, CohortCheckpoint
from app.schemas.cohort import (
    CohortGroupingsResponse,
    CohortRequestCreate,
    CohortRequestItem,
    CohortCheckpointItem,
    CohortRequestApprove,
    CohortRequestReject,
    CohortCheckpointReschedule,
    CohortCheckpointModeUpdate,
    SupervisedSessionCodeVerify,
    CheckpointApprovalRequestPayload,
    CheckpointApprovePayload,
    CheckpointRejectPayload,
    CheckpointSchedulePayload,
)
from app.services import cohort_service
from app.services.scheduler_service import run_checkpoint_scheduler

router = APIRouter(tags=["Cohorts & Program Schedules"])


# =====================================================================
# COLLEGE ADMIN ENDPOINTS
# =====================================================================

@router.get(
    "/college-admin/cohorts",
    response_model=CohortGroupingsResponse,
    status_code=status.HTTP_200_OK,
    summary="[College Admin] Get student cohorts grouped by domain and duration",
)
def get_cohort_groupings(
    current_user: User = Depends(require_college_admin),
    db: Session = Depends(get_db),
) -> CohortGroupingsResponse:
    if not current_user.college_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Not associated with a college.")
    return cohort_service.get_college_cohort_groupings(db, current_user.college_id)


@router.post(
    "/college-admin/cohorts/request",
    response_model=CohortRequestItem,
    status_code=status.HTTP_201_CREATED,
    summary="[College Admin] Request program start for a qualified cohort (min 5 students)",
)
def request_program_start(
    payload: CohortRequestCreate,
    current_user: User = Depends(require_college_admin),
    db: Session = Depends(get_db),
) -> CohortRequestItem:
    if not current_user.college_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Not associated with a college.")
    req = cohort_service.create_cohort_request(db, current_user.college_id, payload, current_user)
    return CohortRequestItem.model_validate(req)


@router.get(
    "/college-admin/cohorts/requests",
    response_model=list[CohortRequestItem],
    status_code=status.HTTP_200_OK,
    summary="[College Admin] List cohort requests and checkpoint calendars for own college",
)
def list_my_cohort_requests(
    current_user: User = Depends(require_college_admin),
    db: Session = Depends(get_db),
) -> list[CohortRequestItem]:
    if not current_user.college_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Not associated with a college.")
    items, _ = cohort_service.list_cohort_requests(db, college_id=current_user.college_id)
    return [CohortRequestItem.model_validate(r) for r in items]


@router.patch(
    "/college-admin/cohorts/checkpoints/{checkpoint_id}/reschedule",
    response_model=CohortCheckpointItem,
    status_code=status.HTTP_200_OK,
    summary="[College Admin] Reschedule a checkpoint (mandatory reason required)",
)
def reschedule_checkpoint(
    checkpoint_id: int,
    payload: CohortCheckpointReschedule,
    current_user: User = Depends(require_college_admin),
    db: Session = Depends(get_db),
) -> CohortCheckpointItem:
    cp = cohort_service.reschedule_checkpoint(
        db,
        checkpoint_id=checkpoint_id,
        new_scheduled_date=payload.new_scheduled_date,
        reason=payload.reason,
        current_user=current_user,
    )
    return CohortCheckpointItem.model_validate(cp)


@router.patch(
    "/college-admin/cohorts/checkpoints/{checkpoint_id}/mode",
    response_model=CohortCheckpointItem,
    status_code=status.HTTP_200_OK,
    summary="[College Admin] Set checkpoint mode (open_window or supervised with code generation)",
)
def set_mode(
    checkpoint_id: int,
    payload: CohortCheckpointModeUpdate,
    current_user: User = Depends(require_college_admin),
    db: Session = Depends(get_db),
) -> CohortCheckpointItem:
    cp = cohort_service.set_checkpoint_mode(
        db, checkpoint_id=checkpoint_id, mode=payload.mode, current_user=current_user
    )
    return CohortCheckpointItem.model_validate(cp)


@router.post(
    "/college-admin/cohorts/checkpoints/{checkpoint_id}/open-early",
    response_model=CohortCheckpointItem,
    status_code=status.HTTP_200_OK,
    summary="[College Admin] Manually open a checkpoint ahead of schedule",
)
def open_early(
    checkpoint_id: int,
    current_user: User = Depends(require_college_admin),
    db: Session = Depends(get_db),
) -> CohortCheckpointItem:
    cp = cohort_service.open_checkpoint_early(db, checkpoint_id=checkpoint_id, current_user=current_user)
    return CohortCheckpointItem.model_validate(cp)


@router.post(
    "/college-admin/cohorts/checkpoints/{checkpoint_id}/request",
    response_model=CohortCheckpointItem,
    status_code=status.HTTP_200_OK,
    summary="[College Admin] Request Head Admin approval to conduct a milestone exam",
)
def request_checkpoint_approval(
    checkpoint_id: int,
    payload: CheckpointApprovalRequestPayload,
    current_user: User = Depends(require_college_admin),
    db: Session = Depends(get_db),
) -> CohortCheckpointItem:
    cp = cohort_service.request_checkpoint_approval(
        db,
        checkpoint_id=checkpoint_id,
        request_note=payload.request_note,
        current_user=current_user,
    )
    return CohortCheckpointItem.model_validate(cp)


@router.post(
    "/college-admin/cohorts/checkpoints/{checkpoint_id}/schedule",
    response_model=CohortCheckpointItem,
    status_code=status.HTTP_200_OK,
    summary="[College Admin] Schedule milestone exam date & time (requires Head Admin approval)",
)
def schedule_checkpoint(
    checkpoint_id: int,
    payload: CheckpointSchedulePayload,
    current_user: User = Depends(require_college_admin),
    db: Session = Depends(get_db),
) -> CohortCheckpointItem:
    cp = cohort_service.schedule_checkpoint(
        db,
        checkpoint_id=checkpoint_id,
        scheduled_date=payload.scheduled_date,
        mode=payload.mode,
        window_duration_hours=payload.window_duration_hours,
        current_user=current_user,
    )
    return CohortCheckpointItem.model_validate(cp)


# =====================================================================
# HEAD ADMIN ENDPOINTS
# =====================================================================

@router.get(
    "/admin/cohorts/requests",
    response_model=list[CohortRequestItem],
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] View all cohort program start requests across institutions",
)
def list_all_requests(
    status_filter: str | None = Query(None, alias="status", description="Filter by status: requested, approved, rejected"),
    college_id: int | None = Query(None, description="Filter by college ID"),
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> list[CohortRequestItem]:
    items, _ = cohort_service.list_cohort_requests(db, college_id=college_id, status_filter=status_filter)
    return [CohortRequestItem.model_validate(r) for r in items]


@router.post(
    "/admin/cohorts/requests/{request_id}/approve",
    response_model=CohortRequestItem,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Approve cohort program start and generate 20-day milestone calendar",
)
def approve_request(
    request_id: int,
    payload: CohortRequestApprove,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> CohortRequestItem:
    req = cohort_service.approve_cohort_request(db, request_id=request_id, payload=payload, current_user=current_user)
    return CohortRequestItem.model_validate(req)


@router.post(
    "/admin/cohorts/requests/{request_id}/reject",
    response_model=CohortRequestItem,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Reject cohort program start (mandatory note required)",
)
def reject_request(
    request_id: int,
    payload: CohortRequestReject,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> CohortRequestItem:
    req = cohort_service.reject_cohort_request(
        db, request_id=request_id, reason_note=payload.reason_note, current_user=current_user
    )
    return CohortRequestItem.model_validate(req)


@router.get(
    "/admin/approvals/checkpoints",
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] List all milestone exam requests from colleges pending approval",
)
def list_pending_checkpoint_approvals(
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    return cohort_service.list_pending_checkpoint_approvals(db)


@router.post(
    "/admin/approvals/checkpoints/{checkpoint_id}/approve",
    response_model=CohortCheckpointItem,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Approve a college milestone exam request",
)
def approve_checkpoint(
    checkpoint_id: int,
    payload: CheckpointApprovePayload,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> CohortCheckpointItem:
    cp = cohort_service.approve_checkpoint(
        db,
        checkpoint_id=checkpoint_id,
        approval_note=payload.approval_note,
        current_user=current_user,
    )
    return CohortCheckpointItem.model_validate(cp)


@router.post(
    "/admin/approvals/checkpoints/{checkpoint_id}/reject",
    response_model=CohortCheckpointItem,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Reject a college milestone exam request with reason",
)
def reject_checkpoint(
    checkpoint_id: int,
    payload: CheckpointRejectPayload,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> CohortCheckpointItem:
    cp = cohort_service.reject_checkpoint(
        db,
        checkpoint_id=checkpoint_id,
        rejection_note=payload.rejection_note,
        current_user=current_user,
    )
    return CohortCheckpointItem.model_validate(cp)


# =====================================================================
# SYSTEM & STUDENT CHECKPOINT ENDPOINTS
# =====================================================================

@router.post(
    "/cohorts/checkpoints/verify-session-code",
    status_code=status.HTTP_200_OK,
    summary="Verify supervised exam session code for lab testing",
)
def verify_code(
    payload: SupervisedSessionCodeVerify,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    valid = cohort_service.verify_supervised_code(
        db=db,
        college_id=current_user.college_id,
        checkpoint_index=payload.checkpoint_index,
        session_code=payload.session_code,
    )
    return {"status": "ok", "valid": valid, "checkpoint_index": payload.checkpoint_index}


@router.get(
    "/student/active-checkpoints",
    status_code=status.HTTP_200_OK,
    summary="[Student] Get currently open checkpoints for student's college cohort",
)
def get_student_active_checkpoints(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    if not current_user.college_id:
        return []

    # Get checkpoints for this college that are currently "open"
    open_cps = list(
        db.execute(
            select(CohortCheckpoint).where(
                CohortCheckpoint.college_id == current_user.college_id,
                CohortCheckpoint.status == "open",
            )
        ).scalars().all()
    )

    return [
        {
            "id": cp.id,
            "checkpoint_index": cp.checkpoint_index,
            "day_number": cp.day_number,
            "status": cp.status,
            "mode": cp.mode,
            "scheduled_date": cp.scheduled_date,
            "opened_at": cp.opened_at,
        }
        for cp in open_cps
    ]


@router.post(
    "/admin/scheduler/run",
    status_code=status.HTTP_200_OK,
    summary="[Admin] Trigger checkpoint scheduler loop manually",
)
def trigger_scheduler(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> dict[str, int]:
    result = run_checkpoint_scheduler(db)
    return result
