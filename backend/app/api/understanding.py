import logging
from datetime import datetime, timezone
from typing import Any, Literal
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.models.curriculum import Concept
from app.models.understanding import (
    ConceptUnderstandingRecord,
    StudentMisconceptionLog,
    SpacedReviewItem,
    StudentUnderstandingFeedback,
)
from app.schemas.understanding import (
    EvidenceSubmitRequest,
    UnderstandingRecordResponse,
    MisconceptionCheckRequest,
    MisconceptionCheckResponse,
    MisconceptionItem,
    StudentFeedbackRequest,
    StudentFeedbackResponse,
    SpacedReviewItemResponse,
    SpacedReviewSubmitRequest,
    SpacedReviewSubmitResponse,
    SpacedReviewChallengeResponse,
    SpacedReviewChallengeQuestion,
)
from app.services import understanding_service, misconception_service, curriculum_service
from app.services.error_utils import safe_http_exception

logger = logging.getLogger("opportunity.understanding")
router = APIRouter(prefix="/curriculum/understanding", tags=["understanding"])


def _ensure_student_concept_published(
    db: Session,
    concept_id: str,
    *,
    require_db_row: bool = False,
) -> None:
    """Rejects student access to draft, archived, or non-publishable concepts."""
    concept = db.get(Concept, concept_id)
    if not concept:
        if require_db_row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Concept '{concept_id}' not found.",
            )
        return
    if not curriculum_service.is_concept_published_for_student(concept, db=db):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Concept '{concept_id}' not found.",
        )


@router.post(
    "/evidence",
    response_model=UnderstandingRecordResponse,
    status_code=status.HTTP_200_OK,
    summary="Submit student assessment evidence for transfer, debug, prediction, or retention",
)
def submit_understanding_evidence(
    payload: EvidenceSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UnderstandingRecordResponse:
    # Verify concept exists and satisfies student publication policy
    _ensure_student_concept_published(db, payload.concept_id, require_db_row=True)

    # SEC-002: Never trust client-supplied scores, passed flags, or mastery claims.
    # CUI evidence must originate strictly from server-side assessment engines.
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail=(
            "Direct client submission of understanding scores and mastery flags is disabled. "
            "Complete server-graded curriculum tasks, project milestones, or signed spaced-review challenges."
        ),
    )


@router.get(
    "/record/{concept_id}",
    response_model=UnderstandingRecordResponse,
    status_code=status.HTTP_200_OK,
    summary="Get student understanding and CUI record for a concept",
)
@router.get(
    "/records/{concept_id}",
    response_model=UnderstandingRecordResponse,
    status_code=status.HTTP_200_OK,
    include_in_schema=False,
)
def get_understanding_record(
    concept_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UnderstandingRecordResponse:
    _ensure_student_concept_published(db, concept_id, require_db_row=False)
    record = db.execute(
        select(ConceptUnderstandingRecord).where(
            ConceptUnderstandingRecord.user_id == current_user.id,
            ConceptUnderstandingRecord.concept_id == concept_id,
        )
    ).scalar_one_or_none()

    if not record:
        return UnderstandingRecordResponse(
            concept_id=concept_id,
            mastery_status="NOT_STARTED",
            active_pedagogy_tier="intermediate",
        )

    return record


@router.post(
    "/misconceptions/check",
    response_model=MisconceptionCheckResponse,
    status_code=status.HTTP_200_OK,
    summary="Inspect student code for cognitive traps and return targeted mental models",
)
def check_code_misconceptions(
    payload: MisconceptionCheckRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MisconceptionCheckResponse:
    detections = misconception_service.detect_misconceptions(
        language=payload.language,
        code_text=payload.code,
    )

    # Log detected misconceptions
    for d in detections:
        log_entry = StudentMisconceptionLog(
            user_id=current_user.id,
            concept_id=payload.concept_id,
            misconception_code=d.misconception_code,
            certainty=d.certainty,
            code_snippet=payload.code[:1000],
            was_resolved=False,
        )
        db.add(log_entry)

    if detections:
        db.commit()

    return MisconceptionCheckResponse(
        has_misconception=len(detections) > 0,
        detections=[
            MisconceptionItem(
                misconception_code=d.misconception_code,
                certainty=d.certainty,
                likely_incorrect_mental_model=d.likely_incorrect_mental_model,
                correct_mental_model=d.correct_mental_model,
                targeted_corrective_example=d.targeted_corrective_example,
                remediation_pedagogy_tier=d.remediation_pedagogy_tier,
            )
            for d in detections
        ],
    )


@router.post(
    "/feedback",
    response_model=StudentFeedbackResponse,
    status_code=status.HTTP_200_OK,
    summary="Record student understanding micro-pulse feedback",
)
def submit_student_feedback(
    payload: StudentFeedbackRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> StudentFeedbackResponse:
    _ensure_student_concept_published(db, payload.concept_id, require_db_row=False)
    feedback = StudentUnderstandingFeedback(
        user_id=current_user.id,
        concept_id=payload.concept_id,
        clarity_rating=payload.clarity_rating,
        feedback_choice=payload.feedback_choice,
        preferred_tier=payload.preferred_tier,
        open_comment=payload.open_comment,
    )
    db.add(feedback)

    # Determine recommended tier adaptation
    suggested_tier = None
    if payload.feedback_choice in ("need_simpler_explanation", "still_confused"):
        suggested_tier = "beginner"
        # Update user's active tier for this concept
        record = db.execute(
            select(ConceptUnderstandingRecord).where(
                ConceptUnderstandingRecord.user_id == current_user.id,
                ConceptUnderstandingRecord.concept_id == payload.concept_id,
            )
        ).scalar_one_or_none()
        if record:
            record.active_pedagogy_tier = "beginner"

    db.commit()
    return StudentFeedbackResponse(
        status="recorded",
        recorded_at=datetime.now(timezone.utc),
        suggested_tier_switch=suggested_tier,
    )


@router.get(
    "/review/due",
    response_model=list[SpacedReviewItemResponse],
    status_code=status.HTTP_200_OK,
    summary="List concepts due for spaced recall review",
)
@router.get(
    "/reviews/due",
    response_model=list[SpacedReviewItemResponse],
    status_code=status.HTTP_200_OK,
    include_in_schema=False,
)
def get_due_spaced_reviews(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[SpacedReviewItemResponse]:
    now = datetime.now(timezone.utc)
    due_items = db.execute(
        select(SpacedReviewItem)
        .where(
            SpacedReviewItem.user_id == current_user.id,
            SpacedReviewItem.status.in_(["PENDING", "DUE"]),
            SpacedReviewItem.due_date <= now,
        )
        .order_by(SpacedReviewItem.due_date.asc())
    ).scalars().all()

    return [
        item
        for item in due_items
        if (db.get(Concept, item.concept_id) is None)
        or curriculum_service.get_published_concept_for_student(db, item.concept_id) is not None
    ]


@router.get(
    "/review/{review_id}/challenge",
    response_model=SpacedReviewChallengeResponse,
    status_code=status.HTTP_200_OK,
    summary="Get objective recall questions and cryptographic challenge token for a due spaced review",
)
@router.get(
    "/reviews/{review_id}/challenge",
    response_model=SpacedReviewChallengeResponse,
    status_code=status.HTTP_200_OK,
    include_in_schema=False,
)
def get_spaced_review_challenge_endpoint(
    review_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SpacedReviewChallengeResponse:
    try:
        challenge_data = understanding_service.get_review_recall_challenge(
            db=db,
            user_id=current_user.id,
            review_id=review_id,
        )
        return SpacedReviewChallengeResponse(**challenge_data)
    except PermissionError as pe:
        raise safe_http_exception(
            status.HTTP_403_FORBIDDEN,
            "Not authorized to access this spaced review.",
            pe,
            logger=logger,
            context="understanding.spaced_review",
        ) from pe
    except ValueError as ve:
        raise safe_http_exception(
            status.HTTP_400_BAD_REQUEST,
            "Invalid or expired spaced review request.",
            ve,
            logger=logger,
            context="understanding.spaced_review",
        ) from ve


@router.post(
    "/review/{review_id}/submit",
    response_model=SpacedReviewSubmitResponse,
    status_code=status.HTTP_200_OK,
    summary="Submit recall results for a spaced review item and schedule interval progression",
)
@router.post(
    "/reviews/{review_id}/submit",
    response_model=SpacedReviewSubmitResponse,
    status_code=status.HTTP_200_OK,
    include_in_schema=False,
)
def submit_spaced_review_endpoint(
    review_id: int,
    payload: SpacedReviewSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SpacedReviewSubmitResponse:
    try:
        completed_review, next_item, passed = understanding_service.submit_spaced_review(
            db=db,
            user_id=current_user.id,
            review_id=review_id,
            challenge_token=payload.challenge_token,
            answers=payload.answers,
            confidence_rating=payload.confidence_rating,
            submission_payload=payload.submission_payload,
            feedback_notes=payload.feedback_notes,
        )
        db.commit()
    except PermissionError as pe:
        raise safe_http_exception(
            status.HTTP_403_FORBIDDEN,
            "Not authorized to access this spaced review.",
            pe,
            logger=logger,
            context="understanding.spaced_review",
        ) from pe
    except ValueError as ve:
        raise safe_http_exception(
            status.HTTP_400_BAD_REQUEST,
            "Invalid or expired spaced review request.",
            ve,
            logger=logger,
            context="understanding.spaced_review",
        ) from ve

    msg = (
        f"Recall successful! Repetition {completed_review.repetition_number} completed. Next review in {next_item.interval_days} days."
        if passed and next_item
        else f"Review recorded. Recall score below threshold; reset interval to {next_item.interval_days if next_item else 1} day for immediate reinforcement."
    )

    return SpacedReviewSubmitResponse(
        review_id=completed_review.id,
        concept_id=completed_review.concept_id,
        status=completed_review.status,
        score=completed_review.last_score if completed_review.last_score is not None else 0.0,
        passed=passed,
        repetition_number=completed_review.repetition_number,
        next_review_id=next_item.id if next_item else None,
        next_due_date=next_item.due_date if next_item else None,
        next_interval_days=next_item.interval_days if next_item else None,
        message=msg,
    )


@router.get(
    "/pedagogy/{concept_id}",
    status_code=status.HTTP_200_OK,
    summary="Get 4-tier pedagogical content and mental model for a concept",
)
def get_concept_pedagogy(
    concept_id: str,
    tier: Literal["beginner", "intermediate", "advanced", "master"] = "intermediate",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    import dataclasses
    from app.curriculum.pedagogy_registry import get_pedagogy_content

    _ensure_student_concept_published(db, concept_id, require_db_row=False)
    content = get_pedagogy_content(concept_id, tier)
    if not content:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Pedagogical content for concept '{concept_id}' not found in registry.",
        )

    record = db.execute(
        select(ConceptUnderstandingRecord).where(
            ConceptUnderstandingRecord.user_id == current_user.id,
            ConceptUnderstandingRecord.concept_id == concept_id,
        )
    ).scalar_one_or_none()
    if record:
        record.active_pedagogy_tier = tier
        db.commit()

    return dataclasses.asdict(content)

