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

import base64
import hashlib
import hmac
import json
from datetime import datetime, timezone, timedelta
from typing import Literal, Optional, Tuple, Any
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.config import settings
from app.models.curriculum import QuickCheckQuestion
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
    # Safeguard: Infrastructure failures must NEVER lower student mastery, record negative evidence, or damage CUI
    fb = feedback_details or {}
    sp = submission_payload or {}
    status_tag = str(fb.get("status") or sp.get("status") or "").lower()
    if (
        status_tag in ("environment_unavailable", "system_error", "infrastructure_failure")
        or fb.get("infrastructure_failure")
        or sp.get("infrastructure_failure")
    ):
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
            db.commit()
            db.refresh(record)
        return record

    # Enforce whitelist for retention evidence before recording attempt history
    if attempt_type == "retention" and fb.get("evaluation_mode") != "objective_server_graded":
        raise ValueError("Retention evidence requires objective server-graded recall verification.")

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


CHALLENGE_TTL_SECONDS = 900  # 15 minutes


def generate_challenge_token(
    review_id: int,
    user_id: int,
    concept_id: str,
    question_ids: list[int],
    ttl_seconds: int = CHALLENGE_TTL_SECONDS,
) -> tuple[str, datetime]:
    """Generates an HMAC-signed challenge token binding user, review, concept, and issued questions."""
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(seconds=ttl_seconds)
    payload = {
        "uid": user_id,
        "rid": review_id,
        "cid": concept_id,
        "qids": sorted(question_ids),
        "iat": int(now.timestamp()),
        "exp": int(expires_at.timestamp()),
    }
    payload_bytes = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    b64_payload = base64.urlsafe_b64encode(payload_bytes).decode("ascii").rstrip("=")
    signature = hmac.new(
        settings.get_challenge_signing_key(),
        b64_payload.encode("ascii"),
        hashlib.sha256,
    ).hexdigest()
    token = f"{b64_payload}.{signature}"
    return token, expires_at


def verify_challenge_token(
    token: str,
    user_id: int,
    review_id: int,
    concept_id: str,
) -> list[int]:
    """Verifies HMAC signature, expiration, and contextual bindings. Returns list of issued question IDs."""
    if not token or "." not in token:
        raise ValueError("Invalid or malformed challenge token.")
    b64_payload, signature = token.split(".", 1)

    expected_sig = hmac.new(
        settings.get_challenge_signing_key(),
        b64_payload.encode("ascii"),
        hashlib.sha256,
    ).hexdigest()

    if not hmac.compare_digest(signature, expected_sig):
        raise ValueError("Invalid challenge token signature (tampering detected).")

    try:
        padding = 4 - (len(b64_payload) % 4)
        if padding != 4:
            b64_payload += "=" * padding
        payload_bytes = base64.urlsafe_b64decode(b64_payload)
        payload = json.loads(payload_bytes.decode("utf-8"))
    except Exception as exc:
        raise ValueError(f"Failed to decode challenge token payload: {exc}")

    now_ts = int(datetime.now(timezone.utc).timestamp())
    if now_ts > payload.get("exp", 0):
        raise ValueError("Recall challenge has expired. Please request a new challenge.")

    if payload.get("uid") != user_id:
        raise PermissionError("Challenge token does not belong to the authenticated student.")

    if payload.get("rid") != review_id:
        raise ValueError("Challenge token was issued for a different review item.")

    if payload.get("cid") != concept_id:
        raise ValueError("Challenge token was issued for a different concept.")

    qids = payload.get("qids", [])
    if not isinstance(qids, list) or not qids:
        raise ValueError("Challenge token contains no valid question bindings.")

    return [int(q) for q in qids]


def get_review_recall_challenge(
    db: Session,
    user_id: int,
    review_id: int,
) -> dict[str, Any]:
    """Retrieves objective recall challenge questions for a due spaced review item.
    Never exposes correct answers or explanations to the student.
    """
    review = db.get(SpacedReviewItem, review_id)
    if not review:
        raise ValueError(f"Spaced review item {review_id} not found.")
    if review.user_id != user_id:
        raise PermissionError("Access denied: You do not own this review item.")
    if review.status == "COMPLETED":
        raise ValueError(f"Spaced review item {review_id} has already been completed.")

    questions = db.execute(
        select(QuickCheckQuestion)
        .where(QuickCheckQuestion.concept_id == review.concept_id)
        .order_by(QuickCheckQuestion.order_index)
    ).scalars().all()

    if not questions:
        return {
            "review_id": review.id,
            "concept_id": review.concept_id,
            "can_take": False,
            "reason": "NO_QUESTIONS_AVAILABLE",
            "message": "No objective recall questions are registered for this concept yet. Retention evidence cannot be awarded.",
            "questions": [],
            "challenge_token": None,
            "expires_at": None,
        }

    question_ids = [q.id for q in questions]
    token, expires_at = generate_challenge_token(
        review_id=review.id,
        user_id=user_id,
        concept_id=review.concept_id,
        question_ids=question_ids,
    )

    sanitized_questions = [
        {
            "id": q.id,
            "question": q.question,
            "options": q.options,
            "order_index": q.order_index,
        }
        for q in questions
    ]

    return {
        "review_id": review.id,
        "concept_id": review.concept_id,
        "can_take": True,
        "challenge_token": token,
        "expires_at": expires_at,
        "reason": None,
        "message": f"{len(sanitized_questions)} objective recall questions loaded.",
        "questions": sanitized_questions,
    }


def submit_spaced_review(
    db: Session,
    user_id: int,
    review_id: int,
    score: Optional[float] = None,
    challenge_token: Optional[str] = None,
    answers: Optional[list[Any]] = None,
    confidence_rating: Optional[float] = None,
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
    - Objective recall evaluation: if challenge_token is provided, grades answers server-side against QuickCheckQuestion.
    - Confidence alone is kept as subjective reflection and cannot award verified retention evidence.
    """
    review = db.get(SpacedReviewItem, review_id)
    if not review:
        raise ValueError(f"Spaced review item {review_id} not found.")
    if review.user_id != user_id:
        raise PermissionError("Access denied: You do not own this review item.")
    if review.status == "COMPLETED":
        raise ValueError(f"Spaced review item {review_id} has already been completed.")

    now = datetime.now(timezone.utc)
    if not challenge_token or answers is None:
        raise ValueError(
            "Verified challenge_token and objective recall answers are required; "
            "client-submitted recall scores are not accepted."
        )

    # 1. Cryptographic token verification & question ID binding
    issued_q_ids = verify_challenge_token(
        token=challenge_token,
        user_id=user_id,
        review_id=review_id,
        concept_id=review.concept_id,
    )

    if not answers:
        raise ValueError("Objective recall answers are required. Empty answer submissions are rejected.")

    # 2. Duplicate and membership validation
    submitted_q_ids: list[int] = []
    for a in answers:
        qid = a.get("question_id") if isinstance(a, dict) else getattr(a, "question_id", None)
        if qid is None:
            raise ValueError("Malformed answer item: missing question_id.")
        submitted_q_ids.append(int(qid))

    if len(submitted_q_ids) != len(set(submitted_q_ids)):
        raise ValueError("Duplicate question answers submitted.")

    if set(submitted_q_ids) != set(issued_q_ids):
        raise ValueError("Submitted question IDs do not match the issued challenge questions.")

    # 3. Server-side objective grading
    questions_in_db = db.execute(
        select(QuickCheckQuestion).where(QuickCheckQuestion.id.in_(issued_q_ids))
    ).scalars().all()
    q_map = {q.id: q for q in questions_in_db}

    if len(q_map) != len(issued_q_ids):
        raise ValueError("One or more challenge questions no longer exist in the curriculum database.")

    correct_count = 0
    total_count = len(issued_q_ids)

    for a in answers:
        qid = int(a.get("question_id") if isinstance(a, dict) else getattr(a, "question_id"))
        sel_idx = int(a.get("selected_option_index") if isinstance(a, dict) else getattr(a, "selected_option_index"))
        q = q_map[qid]
        if sel_idx < 0 or sel_idx >= len(q.options):
            raise ValueError(f"Selected option index {sel_idx} is out of bounds for question {qid}.")
        if sel_idx == q.correct_option_index:
            correct_count += 1

    objective_score = round(correct_count / total_count, 4)
    clamped_score = max(0.0, min(1.0, float(objective_score)))
    passed = bool(clamped_score >= 0.70)

    # 4. Mark current review as completed
    review.status = "COMPLETED"
    review.last_score = clamped_score
    review.completed_at = now

    # 5. Record evidence under retention vector
    # Confidence is stored strictly as feedback metadata; only server-graded score updates retention
    feedback_details = {
        "review_id": review.id,
        "repetition_number": review.repetition_number,
        "total_questions": total_count,
        "correct_count": correct_count,
        "confidence_rating": max(0.0, min(1.0, float(confidence_rating))) if confidence_rating is not None else None,
        "feedback_notes": feedback_notes,
        "evaluation_mode": "objective_server_graded",
    }
    record_understanding_evidence(
        db=db,
        user_id=user_id,
        concept_id=review.concept_id,
        attempt_type="retention",
        score=clamped_score,
        passed=passed,
        submission_payload=submission_payload or {"answers": [a if isinstance(a, dict) else a.model_dump() for a in answers]},
        feedback_details=feedback_details,
    )

    # 6. Compute next repetition interval (Progression: 3d -> 7d -> 14d -> 30d; Failure -> 1d)
    if passed:
        curr_rep = review.repetition_number
        if curr_rep == 1:
            next_interval_days = 7
        elif curr_rep == 2:
            next_interval_days = 14
        else:
            next_interval_days = 30
    else:
        next_interval_days = 1

    next_due_date = now + timedelta(days=next_interval_days)

    # 7. Check for existing active/pending review to avoid duplicate active items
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


def compute_single_attempt_calibration(
    confidence: float,
    score: float,
) -> dict[str, Any]:
    """
    Computes Confidence Calibration Index (CCI) for a single attempt.
    CCI = 1.0 - |Confidence - Score|
    Where confidence and score are clamped in [0.0, 1.0].
    
    Mandatory Safeguards:
    1. Uses strictly neutral descriptive classifications (no clinical/psychological terms):
       - Confidence - Score > 0.30: "Higher confidence than task score"
       - |Confidence - Score| <= 0.30: "Well-calibrated expectation"
       - Score - Confidence > 0.30: "Lower confidence than task score"
    2. Explicitly labeled as single practice reflection.
    """
    conf = max(0.0, min(1.0, float(confidence)))
    sc = max(0.0, min(1.0, float(score)))
    cci = round(1.0 - abs(conf - sc), 4)

    diff = conf - sc
    if diff > 0.30:
        label = "Higher confidence than task score"
    elif sc - conf > 0.30:
        label = "Lower confidence than task score"
    else:
        label = "Well-calibrated expectation"

    return {
        "cci": cci,
        "confidence": round(conf, 4),
        "score": round(sc, 4),
        "label": label,
        "reflection": "Single Practice Reflection: Reflects this specific drill only.",
    }


def compute_longitudinal_calibration(
    db: Session,
    user_id: int,
) -> dict[str, Any]:
    """
    Computes longitudinal calibration across attempts.
    Mandatory Safeguard:
    Requires at least 5 distinct task IDs. If < 5 distinct tasks, returns
    ineligible status to prevent premature longitudinal profiling.
    """
    attempts = db.execute(
        select(UnderstandingAttemptHistory).where(
            UnderstandingAttemptHistory.user_id == user_id,
        ).order_by(UnderstandingAttemptHistory.attempted_at.desc())
    ).scalars().all()

    # Extract distinct tasks with calibration
    task_calibration_map: dict[Any, dict[str, Any]] = {}
    for att in attempts:
        payload = att.submission_payload or {}
        calib = payload.get("calibration")
        task_id = payload.get("task_id")
        if calib and task_id and task_id not in task_calibration_map:
            task_calibration_map[task_id] = calib

    if len(task_calibration_map) < 5:
        return {
            "is_longitudinal_eligible": False,
            "distinct_tasks_count": len(task_calibration_map),
            "required_tasks_count": 5,
            "message": "Longitudinal calibration requires at least 5 distinct evaluated tasks.",
            "average_cci": None,
            "label": None,
        }

    total_cci = sum(c["cci"] for c in task_calibration_map.values())
    total_conf = sum(c["confidence"] for c in task_calibration_map.values())
    total_score = sum(c["score"] for c in task_calibration_map.values())
    n = len(task_calibration_map)

    avg_cci = round(total_cci / n, 4)
    avg_conf = round(total_conf / n, 4)
    avg_score = round(total_score / n, 4)

    diff = avg_conf - avg_score
    if diff > 0.30:
        label = "Higher confidence than task score"
    elif avg_score - avg_conf > 0.30:
        label = "Lower confidence than task score"
    else:
        label = "Well-calibrated expectation"

    return {
        "is_longitudinal_eligible": True,
        "distinct_tasks_count": n,
        "required_tasks_count": 5,
        "average_cci": avg_cci,
        "average_confidence": avg_conf,
        "average_score": avg_score,
        "label": label,
    }



