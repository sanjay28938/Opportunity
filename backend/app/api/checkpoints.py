import logging
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.checkpoint import (
    CheckpointExamResponse,
    CheckpointResultResponse,
    CheckpointSubmitPayload,
    CheckpointSummaryResponse,
    CheckpointLockStatusResponse,
)
from app.services import checkpoint_service
from app.services.cohort_service import verify_supervised_code
from app.services.error_utils import safe_http_exception

logger = logging.getLogger("opportunity.checkpoints")
router = APIRouter(prefix="/plans", tags=["checkpoints"])


@router.get(
    "/{plan_id}/checkpoints/{checkpoint_index}/status",
    response_model=CheckpointLockStatusResponse,
    status_code=status.HTTP_200_OK,
    summary="Check lock and approval status of a milestone checkpoint before revealing questions",
)
def get_checkpoint_status(
    plan_id: int,
    checkpoint_index: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CheckpointLockStatusResponse:
    try:
        return checkpoint_service.get_checkpoint_lock_status(
            db=db,
            plan_id=plan_id,
            checkpoint_index=checkpoint_index,
            user_id=current_user.id,
        )
    except ValueError as e:
        raise safe_http_exception(
            status.HTTP_404_NOT_FOUND,
            "Checkpoint or study plan not found.",
            e,
            logger=logger,
            context="checkpoints",
        ) from e


@router.get(
    "/{plan_id}/checkpoints/{checkpoint_index}/exam",
    response_model=CheckpointExamResponse,
    status_code=status.HTTP_200_OK,
    summary="Fetch 10 targeted evaluation questions for a 20-day milestone checkpoint",
)
def get_checkpoint_exam(
    plan_id: int,
    checkpoint_index: int,
    session_code: str | None = Query(None, description="Session code if in supervised lab mode"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CheckpointExamResponse:
    if current_user.college_id:
        verify_supervised_code(db, current_user.college_id, checkpoint_index, session_code or "")

    try:
        return checkpoint_service.get_checkpoint_exam(
            db=db,
            plan_id=plan_id,
            checkpoint_index=checkpoint_index,
            user_id=current_user.id,
        )
    except ValueError as e:
        raise safe_http_exception(
            status.HTTP_404_NOT_FOUND,
            "Checkpoint or study plan not found.",
            e,
            logger=logger,
            context="checkpoints",
        ) from e


@router.post(
    "/{plan_id}/checkpoints/{checkpoint_index}/submit",
    response_model=CheckpointResultResponse,
    status_code=status.HTTP_200_OK,
    summary="Submit answers for a 20-day checkpoint, evaluate score, and award milestone badge",
)
def submit_checkpoint_exam(
    plan_id: int,
    checkpoint_index: int,
    payload: CheckpointSubmitPayload,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CheckpointResultResponse:
    if not payload.answers:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Answers map cannot be empty.",
        )
    if current_user.college_id:
        verify_supervised_code(db, current_user.college_id, checkpoint_index, payload.session_code or "")
    try:
        return checkpoint_service.submit_checkpoint_exam(
            db=db,
            plan_id=plan_id,
            checkpoint_index=checkpoint_index,
            user_id=current_user.id,
            answers=payload.answers,
        )
    except ValueError as e:
        raise safe_http_exception(
            status.HTTP_404_NOT_FOUND,
            "Checkpoint or study plan not found.",
            e,
            logger=logger,
            context="checkpoints",
        ) from e


@router.get(
    "/{plan_id}/checkpoints/summary",
    response_model=CheckpointSummaryResponse,
    status_code=status.HTTP_200_OK,
    summary="List completion status, scores, and milestone badges across all checkpoints in a plan",
)
def get_checkpoint_summary(
    plan_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CheckpointSummaryResponse:
    try:
        return checkpoint_service.get_checkpoint_summary(
            db=db,
            plan_id=plan_id,
            user_id=current_user.id,
        )
    except ValueError as e:
        raise safe_http_exception(
            status.HTTP_404_NOT_FOUND,
            "Checkpoint or study plan not found.",
            e,
            logger=logger,
            context="checkpoints",
        ) from e
