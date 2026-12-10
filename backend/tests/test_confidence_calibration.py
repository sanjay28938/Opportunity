"""OpportunityAI Phase 3C Confidence Calibration & Telemetry Safeguard Tests.

Verifies:
1. Single-attempt CCI computation (1.0 - |confidence - score|).
2. Neutral descriptive classifications (no psychological/clinical jargon).
3. Longitudinal calibration requirement (strictly >= 5 distinct task IDs).
4. Strict CUI isolation (confidence has zero weight in CUI or mastery thresholds).
5. Infrastructure failure safeguard (environment_unavailable never lowers mastery or records negative evidence).
"""

import pytest
from datetime import datetime, timezone
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models.user import User
from app.models.domain import Domain
from app.models.curriculum import CurriculumWeek, CurriculumDay, Concept, DayTask, StudentTaskAttempt
from app.models.understanding import ConceptUnderstandingRecord, UnderstandingAttemptHistory
from app.services.understanding_service import (
    compute_single_attempt_calibration,
    compute_longitudinal_calibration,
    record_understanding_evidence,
    compute_composite_understanding_index,
)
from app.services.curriculum_service import grade_task_code_submission


@pytest.fixture
def db_engine(tmp_path):
    db_file = tmp_path / "test_calibration.db"
    engine = create_engine(f"sqlite:///{db_file}", connect_args={"timeout": 30})
    Base.metadata.create_all(bind=engine)
    return engine


@pytest.fixture
def db_session(db_engine):
    SessionLocal = sessionmaker(bind=db_engine, autoflush=False, autocommit=False)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def test_single_attempt_calibration_formula_and_neutral_labels():
    """Verifies CCI formula and neutral descriptive labels (no clinical terms)."""
    # Well-calibrated
    res1 = compute_single_attempt_calibration(confidence=0.8, score=0.85)
    assert res1["cci"] == 0.95
    assert res1["label"] == "Well-calibrated expectation"
    assert "Single Practice Reflection" in res1["reflection"]

    # Higher confidence
    res2 = compute_single_attempt_calibration(confidence=0.9, score=0.4)
    assert res2["cci"] == 0.5
    assert res2["label"] == "Higher confidence than task score"
    # Ensure no clinical terms like "overconfident" or "Dunning-Kruger"
    assert "dunning" not in res2["label"].lower()
    assert "bias" not in res2["label"].lower()

    # Lower confidence
    res3 = compute_single_attempt_calibration(confidence=0.3, score=0.8)
    assert res3["cci"] == 0.5
    assert res3["label"] == "Lower confidence than task score"
    # Ensure no clinical terms like "impostor"
    assert "impostor" not in res3["label"].lower()


def test_confidence_calibration_five_distinct_tasks(db_session):
    """Verifies longitudinal calibration strictly requires >= 5 distinct task IDs."""
    user = User(
        email="calib_student@example.com",
        full_name="Calib Student",
        hashed_password="pw",
        role="student",
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()

    # Add 4 distinct tasks with calibration
    for i in range(1, 5):
        calib = compute_single_attempt_calibration(confidence=0.8, score=0.9)
        history = UnderstandingAttemptHistory(
            user_id=user.id,
            concept_id="c_test",
            attempt_type="transfer",
            score=0.9,
            passed=True,
            submission_payload={"task_id": i, "calibration": calib},
            feedback_details={},
            attempted_at=datetime.now(timezone.utc),
        )
        db_session.add(history)
    db_session.commit()

    # 4 distinct tasks: Should NOT be eligible
    longitudinal_res = compute_longitudinal_calibration(db_session, user.id)
    assert longitudinal_res["is_longitudinal_eligible"] is False
    assert longitudinal_res["distinct_tasks_count"] == 4
    assert longitudinal_res["required_tasks_count"] == 5
    assert longitudinal_res["average_cci"] is None

    # Repeated task (duplicate task_id=4): Should still be 4 distinct tasks
    calib = compute_single_attempt_calibration(confidence=0.7, score=0.85)
    history_dup = UnderstandingAttemptHistory(
        user_id=user.id,
        concept_id="c_test",
        attempt_type="transfer",
        score=0.85,
        passed=True,
        submission_payload={"task_id": 4, "calibration": calib},
        feedback_details={},
        attempted_at=datetime.now(timezone.utc),
    )
    db_session.add(history_dup)
    db_session.commit()

    longitudinal_res2 = compute_longitudinal_calibration(db_session, user.id)
    assert longitudinal_res2["is_longitudinal_eligible"] is False
    assert longitudinal_res2["distinct_tasks_count"] == 4

    # Add 5th distinct task: Becomes eligible!
    calib5 = compute_single_attempt_calibration(confidence=0.85, score=0.85)
    history5 = UnderstandingAttemptHistory(
        user_id=user.id,
        concept_id="c_test",
        attempt_type="transfer",
        score=0.85,
        passed=True,
        submission_payload={"task_id": 5, "calibration": calib5},
        feedback_details={},
        attempted_at=datetime.now(timezone.utc),
    )
    db_session.add(history5)
    db_session.commit()

    longitudinal_res3 = compute_longitudinal_calibration(db_session, user.id)
    assert longitudinal_res3["is_longitudinal_eligible"] is True
    assert longitudinal_res3["distinct_tasks_count"] == 5
    assert longitudinal_res3["average_cci"] is not None
    assert longitudinal_res3["label"] == "Well-calibrated expectation"


def test_confidence_isolation_from_cui():
    """Confidence has strictly zero weight in CUI and cannot alter mastery status."""
    # Scores: transfer=0.9, debug=0.9, prediction=0.85, retention=0.85
    cui, status = compute_composite_understanding_index(
        transfer_score=0.9,
        debug_score=0.9,
        prediction_score=0.85,
        retention_score=0.85,
    )
    assert status == "VERIFIED_MASTERED"
    assert cui >= 0.85

    # Regardless of whether confidence is 0.0 or 1.0, CUI formula does not accept confidence
    expected_cui = round(0.35 * 0.9 + 0.25 * 0.9 + 0.20 * 0.85 + 0.20 * 0.85, 4)
    assert cui == expected_cui


def test_infrastructure_failure_safeguards(db_session):
    """Infrastructure failure (status='environment_unavailable') never emits negative evidence or damages mastery."""
    user = User(
        email="infra_student@example.com",
        full_name="Infra Student",
        hashed_password="pw",
        role="student",
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()

    # Create prior positive progress
    prior_record = ConceptUnderstandingRecord(
        user_id=user.id,
        concept_id="c_infra",
        transfer_score=0.85,
        debug_score=0.85,
        cui=0.85,
        mastery_status="PROVISIONAL_COMPETENT",
        active_pedagogy_tier="intermediate",
    )
    db_session.add(prior_record)
    db_session.commit()

    # Simulate infrastructure failure
    rec = record_understanding_evidence(
        db=db_session,
        user_id=user.id,
        concept_id="c_infra",
        attempt_type="transfer",
        score=0.0,
        passed=False,
        feedback_details={"status": "environment_unavailable"},
    )

    # Master and score must NOT have degraded to STRUGGLING or 0.0!
    assert rec.transfer_score == 0.85
    assert rec.mastery_status == "PROVISIONAL_COMPETENT"
    assert rec.cui == 0.85
