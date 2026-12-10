import pytest
from datetime import datetime, timezone
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models.domain import Domain
from app.models.user import User
from app.models.curriculum import (
    CurriculumWeek,
    CurriculumDay,
    Concept,
    DayTask,
    StudentTaskAttempt,
)
from app.models.understanding import (
    ConceptUnderstandingRecord,
    UnderstandingAttemptHistory,
)
from app.services.curriculum_service import (
    grade_task_code_submission,
    grade_quick_check_answer,
)
from app.services.understanding_service import (
    compute_composite_understanding_index,
)
from app.services.auto_grader_service import grade_task_submission


@pytest.fixture
def db_engine(tmp_path):
    db_file = tmp_path / "test_tasks.db"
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


@pytest.fixture
def task_seed_data(db_session):
    user = User(
        email="task_student@example.com",
        full_name="Task Student",
        hashed_password="hashed_pw",
        role="student",
        is_active=True,
    )
    db_session.add(user)
    db_session.flush()

    domain = Domain(name="Task Domain", description="Task Test Domain")
    db_session.add(domain)
    db_session.flush()

    week = CurriculumWeek(domain_id=domain.id, week_number=1, title="Week 1", goal="Goal 1", status="published")
    db_session.add(week)
    db_session.flush()

    day = CurriculumDay(week_id=week.id, day_number=1, title="Day 1", goal="Goal 1", status="published")
    db_session.add(day)
    db_session.flush()

    concept = Concept(
        id="c_multi_vector",
        day_id=day.id,
        title="Multi Vector Concept",
        is_core=True,
        order_index=1,
        status="published",
    )
    db_session.add(concept)
    db_session.flush()

    # 1. Write Code Task
    task_write = DayTask(
        day_id=day.id,
        task_key="task_write_1",
        task_type="write_code",
        title="Write Sum Function",
        statement="Write a program that prints 15.",
        requires_concepts=["c_multi_vector"],
        verification_criteria="Prints 15",
        reference_solution="print(15)",
        starter_code="# Write your solution\n",
        expected_output="15",
        order_index=1,
    )

    # 2. Debug Task
    task_debug = DayTask(
        day_id=day.id,
        task_key="task_debug_1",
        task_type="debug",
        title="Fix Broken Loop",
        statement="Fix the bug so it prints Done.",
        requires_concepts=["c_multi_vector"],
        verification_criteria="Prints Done",
        reference_solution="print('Done')",
        starter_code="prin('Done')",  # Buggy syntax
        expected_output="Done",
        order_index=2,
    )

    # 3. Predict Output Task
    task_predict = DayTask(
        day_id=day.id,
        task_key="task_predict_1",
        task_type="predict_output",
        title="Predict Loop Output",
        statement="What does this code print?",
        requires_concepts=["c_multi_vector"],
        verification_criteria="Exact output match",
        reference_solution="42",
        starter_code="x = 42\nprint(x)",
        expected_output="42",
        order_index=3,
    )

    db_session.add_all([task_write, task_debug, task_predict])
    db_session.commit()

    return {
        "user_id": user.id,
        "concept_id": concept.id,
        "task_write_id": task_write.id,
        "task_debug_id": task_debug.id,
        "task_predict_id": task_predict.id,
    }


def test_predict_output_task_auto_grader(db_session, task_seed_data):
    """Predict output tasks evaluate predicted output without running as code."""
    task = db_session.get(DayTask, task_seed_data["task_predict_id"])

    # Correct prediction
    res_correct = grade_task_submission(task, "42", language="python")
    assert res_correct["passed"] is True
    assert res_correct["score"] == 100.0

    # Incorrect prediction
    res_wrong = grade_task_submission(task, "99", language="python")
    assert res_wrong["passed"] is False
    assert res_wrong["score"] == 0.0


def test_write_code_transfer_evidence_gate(db_session, task_seed_data):
    """Write code tasks emit transfer evidence only when hints <= 1."""
    # Attempt with 0 hints unlocked
    res = grade_task_code_submission(
        db=db_session,
        user_id=task_seed_data["user_id"],
        task_id=task_seed_data["task_write_id"],
        code="print(10 + 5)",
        language="python",
    )
    assert res.passed is True

    # Check ConceptUnderstandingRecord
    record = db_session.query(ConceptUnderstandingRecord).filter_by(
        user_id=task_seed_data["user_id"],
        concept_id=task_seed_data["concept_id"],
    ).first()
    assert record is not None
    assert record.transfer_score == 1.0


def test_write_code_heavily_guided_denies_transfer_evidence(db_session, task_seed_data):
    """Unlocking hint level >= 3 denies transfer evidence emission."""
    attempt = StudentTaskAttempt(
        user_id=task_seed_data["user_id"],
        task_id=task_seed_data["task_write_id"],
        attempt_text="",
        unlocked_hint_level=3,  # Level 3 unlocked (near-solution reveal)
    )
    db_session.add(attempt)
    db_session.commit()

    res = grade_task_code_submission(
        db=db_session,
        user_id=task_seed_data["user_id"],
        task_id=task_seed_data["task_write_id"],
        code="print(10 + 5)",
        language="python",
    )
    assert res.passed is True

    # Transfer evidence should NOT be awarded
    record = db_session.query(ConceptUnderstandingRecord).filter_by(
        user_id=task_seed_data["user_id"],
        concept_id=task_seed_data["concept_id"],
    ).first()
    assert record is None or record.transfer_score is None


def test_write_code_hint_2_damps_transfer_evidence(db_session, task_seed_data):
    """Unlocking hint level 2 applies 10% damping penalty (score * 0.90)."""
    attempt = StudentTaskAttempt(
        user_id=task_seed_data["user_id"],
        task_id=task_seed_data["task_write_id"],
        attempt_text="",
        unlocked_hint_level=2,  # Level 2 unlocked: 10% penalty
    )
    db_session.add(attempt)
    db_session.commit()

    res = grade_task_code_submission(
        db=db_session,
        user_id=task_seed_data["user_id"],
        task_id=task_seed_data["task_write_id"],
        code="print(10 + 5)",
        language="python",
    )
    assert res.passed is True

    record = db_session.query(ConceptUnderstandingRecord).filter_by(
        user_id=task_seed_data["user_id"],
        concept_id=task_seed_data["concept_id"],
    ).first()
    assert record is not None
    assert record.transfer_score == 0.90



def test_debug_task_evidence_bridge(db_session, task_seed_data):
    """Debug tasks emit debug evidence upon defect correction."""
    res = grade_task_code_submission(
        db=db_session,
        user_id=task_seed_data["user_id"],
        task_id=task_seed_data["task_debug_id"],
        code="print('Done')",
        language="python",
    )
    assert res.passed is True

    record = db_session.query(ConceptUnderstandingRecord).filter_by(
        user_id=task_seed_data["user_id"],
        concept_id=task_seed_data["concept_id"],
    ).first()
    assert record is not None
    assert record.debug_score == 1.0


def test_predict_task_evidence_bridge(db_session, task_seed_data):
    """Prediction tasks emit prediction evidence."""
    res = grade_task_code_submission(
        db=db_session,
        user_id=task_seed_data["user_id"],
        task_id=task_seed_data["task_predict_id"],
        code="42",
        language="python",
    )
    assert res.passed is True

    record = db_session.query(ConceptUnderstandingRecord).filter_by(
        user_id=task_seed_data["user_id"],
        concept_id=task_seed_data["concept_id"],
    ).first()
    assert record is not None
    assert record.prediction_score == 1.0


def test_cui_composite_calculation_and_mastery():
    """Verify CUI formula and mastery thresholds."""
    # Complete evidence: Transfer=0.9, Debug=0.9, Prediction=0.85, Retention=0.9
    cui, status = compute_composite_understanding_index(
        transfer_score=0.9,
        debug_score=0.9,
        prediction_score=0.85,
        retention_score=0.9,
    )
    # 0.35*0.9 + 0.25*0.9 + 0.20*0.85 + 0.20*0.9 = 0.315 + 0.225 + 0.170 + 0.180 = 0.890
    assert cui == 0.89
    assert status == "VERIFIED_MASTERED"

    # Missing retention: highest achievable is PROVISIONAL_COMPETENT
    cui_prov, status_prov = compute_composite_understanding_index(
        transfer_score=0.9,
        debug_score=0.9,
        prediction_score=0.85,
        retention_score=None,
    )
    assert status_prov == "PROVISIONAL_COMPETENT"
