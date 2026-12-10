from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.models.understanding import SpacedReviewItem
from app.schemas.adaptive import (
    TierAdjustmentRequest,
    TierAdjustmentResponse,
    PrerequisiteDiagnosisResponse,
    SpacedReviewScheduleRequest,
    SpacedReviewItemResponse,
    SpacedReviewSubmitRequest,
    RemediationQueueResponse,
    AdaptiveLearningPathResponse,
)
from app.services.adaptive_learning_service import AdaptiveLearningService

router = APIRouter(prefix="/api/adaptive", tags=["adaptive-learning"])


@router.get(
    "/learning-path",
    response_model=AdaptiveLearningPathResponse,
    summary="Get dynamic adaptive learning path for a domain",
)
def get_adaptive_learning_path(
    domain_id: int = Query(..., description="Target domain ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> AdaptiveLearningPathResponse:
    return AdaptiveLearningService.generate_adaptive_learning_path(
        db=db,
        user_id=current_user.id,
        domain_id=domain_id,
    )


@router.get(
    "/remediation-queue",
    response_model=RemediationQueueResponse,
    summary="Get prioritized remediation queue for the current student",
)
def get_remediation_queue(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> RemediationQueueResponse:
    return AdaptiveLearningService.get_remediation_queue(
        db=db,
        user_id=current_user.id,
    )


@router.post(
    "/diagnose-prerequisites",
    response_model=PrerequisiteDiagnosisResponse,
    summary="Diagnose prerequisite gaps before attempting a concept",
)
def diagnose_prerequisites(
    concept_id: str = Query(..., description="Target concept ID to diagnose prerequisites for"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> PrerequisiteDiagnosisResponse:
    return AdaptiveLearningService.diagnose_prerequisite_gaps(
        db=db,
        user_id=current_user.id,
        concept_id=concept_id,
    )


def _resolve_target_user_id(db: Session, current_user: User, requested_user_id: int) -> int:
    """Authorizes and resolves target user_id for adaptive tier/review updates."""
    if current_user.role == "student":
        if requested_user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Students may only modify their own adaptive learning profile.",
            )
        return current_user.id

    if current_user.role == "head_admin":
        target = db.execute(select(User).where(User.id == requested_user_id)).scalar_one_or_none()
        if not target:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Target user not found.")
        return target.id

    if current_user.role == "college_admin":
        target = db.execute(select(User).where(User.id == requested_user_id)).scalar_one_or_none()
        if not target:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Target user not found.")
        if target.role != "student" or not current_user.college_id or target.college_id != current_user.college_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="College Administrators may only manage students in their own institution.",
            )
        return target.id

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Insufficient permissions to modify student adaptive profiles.",
    )


@router.post(
    "/evaluate-tier",
    response_model=TierAdjustmentResponse,
    summary="Dynamically evaluate and adjust active pedagogy tier",
)
def evaluate_tier(
    payload: TierAdjustmentRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TierAdjustmentResponse:
    target_user_id = _resolve_target_user_id(db, current_user, payload.user_id)
    return AdaptiveLearningService.evaluate_and_adjust_tier(
        db=db,
        user_id=target_user_id,
        concept_id=payload.concept_id,
        latest_score=payload.latest_score,
        detected_misconceptions=payload.detected_misconceptions,
    )


@router.post(
    "/spaced-reviews/schedule",
    response_model=SpacedReviewItemResponse,
    summary="Schedule or update spaced review for a concept",
)
def schedule_spaced_review(
    payload: SpacedReviewScheduleRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SpacedReviewItemResponse:
    if current_user.role not in ("head_admin", "college_admin"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators may manually schedule spaced reviews; student reviews trigger from server-validated evidence.",
        )
    target_user_id = _resolve_target_user_id(db, current_user, payload.user_id)
    return AdaptiveLearningService.schedule_spaced_review(
        db=db,
        user_id=target_user_id,
        concept_id=payload.concept_id,
        recall_score=payload.recall_score,
    )


@router.post(
    "/spaced-reviews/{review_id}/submit",
    response_model=SpacedReviewItemResponse,
    summary="Submit recall test score for a due spaced review item",
)
def submit_spaced_review(
    review_id: int,
    payload: SpacedReviewSubmitRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SpacedReviewItemResponse:
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail=(
            "Direct submission of client recall scores is disabled. "
            "Complete the signed recall challenge via /curriculum/understanding/review/{review_id}/challenge and /submit."
        ),
    )
