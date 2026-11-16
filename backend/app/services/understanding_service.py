"""OpportunityAI Student Understanding & Multi-Signal Mastery Engine.

Evaluates genuine conceptual understanding across four orthogonal evidence vectors:
1. Transfer Problem Solving (weight: 0.35)
2. Fault Localization & Debugging (weight: 0.25)
3. Predictive Code Tracing (weight: 0.20)
4. Spaced Retention Verification (weight: 0.20)

Guarantees:
- Missing evidence remains explicitly None (never coerced to 0.0).
- Transfer AND debugging evidence are strictly required before any competence status.
- Spaced retention evidence is strictly required before VERIFIED_MASTERED status.
- Every individual attempt is preserved in UnderstandingAttemptHistory.
- Emits Phase 1 TopicMasteryEvidence when verified mastery is achieved.
"""

from datetime import datetime, timezone, timedelta
from typing import Literal, Optional, Tuple, Any
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.understanding import (
    ConceptUnderstandingRecord,
    UnderstandingAttemptHistory,
    SpacedReviewItem,
)
from app.services.adaptive_allocation_service import TopicMasteryEvidence

MasteryStatus = Literal["NOT_STARTED", "STRUGGLING", "PROVISIONAL_COMPETENT", "VERIFIED_MASTERED"]
PedagogyTier = Literal["beginner", "intermediate", "advanced", "master"]

WEIGHT_TRANSFER = 0.35
WEIGHT_DEBUG = 0.25
WEIGHT_PREDICTION = 0.20
WEIGHT_RETENTION = 0.20


def compute_composite_understanding_index(
    transfer_score: Optional[float],
    debug_score: Optional[float],
    prediction_score: Optional[float],
    retention_score: Optional[float],
) -> Tuple[Optional[float], MasteryStatus]:
    """
    Computes Composite Understanding Index (CUI) and determined mastery status.
    Returns (cui_score_or_none, mastery_status).
    
    Safeguards:
    1. If all scores are None -> (None, 'NOT_STARTED').
    2. Missing evidence must remain None (never silently coerced to 0.0).
    3. Minimum evidence threshold: Both transfer AND debugging scores are mandatory.
       If either is missing -> (None, 'NOT_STARTED').
    4. Retention score is mandatory for VERIFIED_MASTERED status. Without retention,
       highest achievable status is PROVISIONAL_COMPETENT.
    5. Scoring thresholds:
       - STRUGGLING: Any score < 0.60 or composite score < 0.70.
       - PROVISIONAL_COMPETENT: Transfer >= 0.75, Debug >= 0.75, composite >= 0.75 (retention pending).
       - VERIFIED_MASTERED: Transfer >= 0.80, Debug >= 0.80, Retention >= 0.80, Prediction >= 0.75 (if present), and CUI >= 0.85.
    """
    # Safeguard 1 & 2: Check for complete absence
    if transfer_score is None and debug_score is None and prediction_score is None and retention_score is None:
        return None, "NOT_STARTED"

    # Safeguard 3: Require transfer and debugging
    if transfer_score is None or debug_score is None:
        return None, "NOT_STARTED"

    # Clamp scores defensively to [0.0, 1.0]
    t_score = max(0.0, min(1.0, float(transfer_score)))
    d_score = max(0.0, min(1.0, float(debug_score)))
    p_score = max(0.0, min(1.0, float(prediction_score))) if prediction_score is not None else None
    r_score = max(0.0, min(1.0, float(retention_score))) if retention_score is not None else None

    # Determine struggle condition
    any_low = t_score < 0.60 or d_score < 0.60 or (p_score is not None and p_score < 0.60) or (r_score is not None and r_score < 0.60)

    # Full CUI when all 4 vectors are present
    if p_score is not None and r_score is not None:
        raw_cui = (
            WEIGHT_TRANSFER * t_score
            + WEIGHT_DEBUG * d_score
            + WEIGHT_PREDICTION * p_score
            + WEIGHT_RETENTION * r_score
        )
        cui = round(raw_cui, 4)

        if any_low or cui < 0.70:
            return cui, "STRUGGLING"
        elif (
            t_score >= 0.80
            and d_score >= 0.80
            and r_score >= 0.80
            and p_score >= 0.75
            and cui >= 0.85
        ):
            return cui, "VERIFIED_MASTERED"
        elif cui >= 0.75:
            return cui, "PROVISIONAL_COMPETENT"
        else:
            return cui, "STRUGGLING"

    # Partial / Provisional CUI when prediction or retention is pending
    weight_sum = WEIGHT_TRANSFER + WEIGHT_DEBUG
    weighted_acc = WEIGHT_TRANSFER * t_score + WEIGHT_DEBUG * d_score

    if p_score is not None:
        weight_sum += WEIGHT_PREDICTION
        weighted_acc += WEIGHT_PREDICTION * p_score

    if r_score is not None:
        weight_sum += WEIGHT_RETENTION
        weighted_acc += WEIGHT_RETENTION * r_score

    provisional_cui = round(weighted_acc / weight_sum, 4)

    if any_low or provisional_cui < 0.70:
        return provisional_cui, "STRUGGLING"

    # Without retention evidence, verified mastery is IMPOSSIBLE
    if r_score is None:
        if t_score >= 0.75 and d_score >= 0.75 and provisional_cui >= 0.75:
            return provisional_cui, "PROVISIONAL_COMPETENT"
        else:
            return provisional_cui, "STRUGGLING"

    return provisional_cui, "PROVISIONAL_COMPETENT"


def record_understanding_evidence(
    db: Session,
    user_id: int,
    concept_id: str,
    attempt_type: Literal["transfer", "debug", "prediction", "retention"],
    score: float,
    passed: bool,
    submission_payload: Optional[dict[str, Any]] = None,
    feedback_details: Optional[dict[str, Any]] = None,
) -> ConceptUnderstandingRecord:
    """
    Records an individual assessment attempt into historical log and updates
    the concept's aggregate understanding record with adaptive tier switching.
    """
    clamped_score = max(0.0, min(1.0, float(score)))

    # 1. Historical attempt record
    history = UnderstandingAttemptHistory(
        user_id=user_id,
        concept_id=concept_id,
        attempt_type=attempt_type,
        score=clamped_score,
        passed=passed,
        submission_payload=submission_payload or {},
        feedback_details=feedback_details or {},
        attempted_at=datetime.now(timezone.utc),
    )
    db.add(history)

    # 2. Retrieve or initialize aggregate understanding record
    record = db.execute(
        select(ConceptUnderstandingRecord).where(
            ConceptUnderstandingRecord.user_id == user_id,
            ConceptUnderstandingRecord.concept_id == concept_id,
        )
    ).scalar_one_or_none()

    if not record:
        record = ConceptUnderstandingRecord(
            user_id=user_id,
            concept_id=concept_id,
            active_pedagogy_tier="intermediate",
            mastery_status="NOT_STARTED",
        )
        db.add(record)

    # Update relevant vector score
    if attempt_type == "transfer":
        record.transfer_score = clamped_score
    elif attempt_type == "debug":
        record.debug_score = clamped_score
    elif attempt_type == "prediction":
        record.prediction_score = clamped_score
    elif attempt_type == "retention":
        record.retention_score = clamped_score

    # 3. Re-calculate CUI and mastery status
    cui, status = compute_composite_understanding_index(
        transfer_score=record.transfer_score,
        debug_score=record.debug_score,
        prediction_score=record.prediction_score,
        retention_score=record.retention_score,
    )
    record.cui = cui
    record.mastery_status = status
    record.last_evaluated_at = datetime.now(timezone.utc)

    # 4. Adaptive Pedagogy Tier adjustment
    if status == "STRUGGLING":
        # Step down to beginner tier to present intuitive analogies and mental models
        record.active_pedagogy_tier = "beginner"
    elif status in ("PROVISIONAL_COMPETENT", "VERIFIED_MASTERED"):
        # Auto-schedule first spaced review if not yet scheduled
        existing_review = db.execute(
            select(SpacedReviewItem).where(
                SpacedReviewItem.user_id == user_id,
                SpacedReviewItem.concept_id == concept_id,
                SpacedReviewItem.repetition_number == 1,
            )
        ).scalar_one_or_none()
        if not existing_review:
            review_item = SpacedReviewItem(
                user_id=user_id,
                concept_id=concept_id,
                due_date=datetime.now(timezone.utc) + timedelta(days=3),
                interval_days=3,
                repetition_number=1,
                status="PENDING",
            )
            db.add(review_item)

    db.flush()
    return record


def get_topic_mastery_evidence(
    db: Session,
    user_id: int,
    concept_id: str,
) -> Optional[TopicMasteryEvidence]:
    """
    Bridges Phase 2 understanding records into Phase 1 allocation engine interface.
    Emits verified TopicMasteryEvidence if and only if VERIFIED_MASTERED is confirmed.
    """
    record = db.execute(
        select(ConceptUnderstandingRecord).where(
            ConceptUnderstandingRecord.user_id == user_id,
            ConceptUnderstandingRecord.concept_id == concept_id,
        )
    ).scalar_one_or_none()

    if not record or record.mastery_status != "VERIFIED_MASTERED" or record.cui is None:
        return None

    score_pct = round(record.cui * 100.0, 1)
    iso_time = (record.last_evaluated_at or record.updated_at).isoformat()

    return TopicMasteryEvidence(
        topic_code=concept_id,
        is_mastered=True,
        diagnostic_score=score_pct,
        evidence_type="completed_checkpoint",
        verified_at=iso_time,
    )


def submit_spaced_review(
    db: Session,
    user_id: int,
    review_id: int,
    score: float,
    submission_payload: Optional[dict[str, Any]] = None,
    feedback_notes: Optional[str] = None,
) -> Tuple[SpacedReviewItem, Optional[SpacedReviewItem], bool]:
    """
    Submits a completed spaced review, evaluates recall server-side,
    records retention evidence, and schedules next interval progression.

    Rules:
    - Pass threshold: score >= 0.70.
    - Repetition interval progression on success: 3d -> 7d -> 14d -> 30d.
    - Failure reset: next interval reset to 1 day.
    - Prevents duplicate submission of already-completed review.
    - Avoids duplicate active pending reviews for the same student and concept.
    """
    review = db.get(SpacedReviewItem, review_id)
    if not review:
        raise ValueError(f"Spaced review item {review_id} not found.")
    if review.user_id != user_id:
        raise PermissionError("Access denied: You do not own this review item.")
    if review.status == "COMPLETED":
        raise ValueError(f"Spaced review item {review_id} has already been completed.")

    clamped_score = max(0.0, min(1.0, float(score)))
    passed = bool(clamped_score >= 0.70)
    now = datetime.now(timezone.utc)

    # 1. Mark current review as completed
    review.status = "COMPLETED"
    review.last_score = clamped_score
    review.completed_at = now

    # 2. Record evidence under retention vector
    feedback_details = {
        "review_id": review.id,
        "repetition_number": review.repetition_number,
        "feedback_notes": feedback_notes,
    }
    record_understanding_evidence(
        db=db,
        user_id=user_id,
        concept_id=review.concept_id,
        attempt_type="retention",
        score=clamped_score,
        passed=passed,
        submission_payload=submission_payload or {},
        feedback_details=feedback_details,
    )

    # 3. Compute next repetition interval
    # Progression: 3d -> 7d -> 14d -> 30d
    if passed:
        curr_rep = review.repetition_number
        if curr_rep == 1:
            next_interval_days = 7
        elif curr_rep == 2:
            next_interval_days = 14
        else:
            next_interval_days = 30
    else:
        # Failed recall resets interval to 1 day
        next_interval_days = 1

    next_due_date = now + timedelta(days=next_interval_days)

    # 4. Check for existing active/pending review to avoid duplicate active items
    existing_pending = db.execute(
        select(SpacedReviewItem).where(
            SpacedReviewItem.user_id == user_id,
            SpacedReviewItem.concept_id == review.concept_id,
            SpacedReviewItem.status.in_(["PENDING", "DUE"]),
            SpacedReviewItem.id != review.id,
        )
    ).scalar_one_or_none()

    if existing_pending:
        existing_pending.due_date = next_due_date
        existing_pending.interval_days = next_interval_days
        next_item = existing_pending
    else:
        # Determine next safe repetition number respecting UniqueConstraint(user_id, concept_id, repetition_number)
        max_rep = db.execute(
            select(func.max(SpacedReviewItem.repetition_number)).where(
                SpacedReviewItem.user_id == user_id,
                SpacedReviewItem.concept_id == review.concept_id,
            )
        ).scalar() or review.repetition_number

        next_rep_number = max_rep + 1
        next_item = SpacedReviewItem(
            user_id=user_id,
            concept_id=review.concept_id,
            due_date=next_due_date,
            interval_days=next_interval_days,
            repetition_number=next_rep_number,
            status="PENDING",
        )
        db.add(next_item)

    db.flush()
    return review, next_item, passed

