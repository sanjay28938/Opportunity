import concurrent.futures
import pytest
from datetime import datetime, timezone
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models.domain import Domain
from app.models.user import User
from app.models.curriculum import CurriculumWeek, CurriculumDay, Concept, QuickCheckQuestion, StudentConceptProgress
from app.models.understanding import UnderstandingAttemptHistory
from app.services.curriculum_service import (
    grade_quick_check_answer,
    grade_quick_check_answer_with_retry,
)


@pytest.fixture
def db_engine(tmp_path):
    # Use temporary file-based SQLite database for genuine multi-connection concurrency testing
    db_file = tmp_path / "test_concurrency.db"
    engine = create_engine(
        f"sqlite:///{db_file}",
        connect_args={"timeout": 30},
    )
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
def seed_data(db_session):
    # Create test user
    user = User(
        email="test_student@example.com",
        full_name="Test Student",
        hashed_password="hashed_test_password",
        role="student",
        is_active=True,
    )
    db_session.add(user)
    db_session.flush()

    domain = Domain(name="Test Domain", description="Test Description")
    db_session.add(domain)
    db_session.flush()

    week = CurriculumWeek(domain_id=domain.id, week_number=1, title="Week 1", goal="Goal 1", status="published")
    db_session.add(week)
    db_session.flush()

    day = CurriculumDay(week_id=week.id, day_number=1, title="Day 1", goal="Day Goal 1", status="published")
    db_session.add(day)
    db_session.flush()

    # Create 1-question concept (e.g. single Java concept)
    c1 = Concept(
        id="test_c1_single",
        day_id=day.id,
        title="Single Question Concept",
        is_core=True,
        order_index=1,
        status="published",
    )
    db_session.add(c1)
    db_session.flush()

    q1_single = QuickCheckQuestion(
        concept_id="test_c1_single",
        question="What is 2+2?",
        options=["3", "4", "5"],
        correct_option_index=1,
        explanation="2+2=4",
    )
    db_session.add(q1_single)

    # Create multi-question concept (e.g. 3 questions)
    c2 = Concept(
        id="test_c2_multi",
        day_id=day.id,
        title="Multi Question Concept",
        is_core=True,
        order_index=2,
        status="published",
    )
    db_session.add(c2)
    db_session.flush()

    q2_a = QuickCheckQuestion(
        concept_id="test_c2_multi",
        question="Question A?",
        options=["Wrong", "Correct"],
        correct_option_index=1,
        explanation="A is correct",
    )
    q2_b = QuickCheckQuestion(
        concept_id="test_c2_multi",
        question="Question B?",
        options=["Wrong", "Correct"],
        correct_option_index=1,
        explanation="B is correct",
    )
    q2_c = QuickCheckQuestion(
        concept_id="test_c2_multi",
        question="Question C?",
        options=["Wrong", "Correct"],
        correct_option_index=1,
        explanation="C is correct",
    )
    db_session.add_all([q2_a, q2_b, q2_c])
    db_session.commit()

    return {
        "user_id": user.id,
        "c1_id": c1.id,
        "q1_id": q1_single.id,
        "c2_id": c2.id,
        "q2_a_id": q2_a.id,
        "q2_b_id": q2_b.id,
        "q2_c_id": q2_c.id,
    }


def test_first_attempt_single_question_concept_correct(db_session, seed_data):
    """First attempt on a 1-question concept with correct answer must complete the concept."""
    res = grade_quick_check_answer(
        db=db_session,
        user_id=seed_data["user_id"],
        question_id=seed_data["q1_id"],
        selected_option_index=1,  # Correct
    )
    assert res.is_correct is True
    assert res.distinct_score == 1
    assert res.is_completed is True

    prog = db_session.query(StudentConceptProgress).filter_by(
        user_id=seed_data["user_id"],
        concept_id=seed_data["c1_id"],
    ).first()
    assert prog is not None
    assert prog.status == "completed"
    assert prog.completed_at is not None
    assert prog.quick_check_attempts == 1


def test_first_attempt_single_question_concept_incorrect(db_session, seed_data):
    """First attempt on a 1-question concept with incorrect answer must remain in_progress."""
    res = grade_quick_check_answer(
        db=db_session,
        user_id=seed_data["user_id"],
        question_id=seed_data["q1_id"],
        selected_option_index=0,  # Incorrect
    )
    assert res.is_correct is False
    assert res.distinct_score == 0
    assert res.is_completed is False

    prog = db_session.query(StudentConceptProgress).filter_by(
        user_id=seed_data["user_id"],
        concept_id=seed_data["c1_id"],
    ).first()
    assert prog is not None
    assert prog.status == "in_progress"
    assert prog.completed_at is None


def test_multi_question_concept_requires_two_distinct_answers(db_session, seed_data):
    """Multi-question concept strictly requires >= 2 distinct verified questions."""
    # Attempt 1: Question A correct
    res1 = grade_quick_check_answer(
        db=db_session,
        user_id=seed_data["user_id"],
        question_id=seed_data["q2_a_id"],
        selected_option_index=1,
    )
    assert res1.is_correct is True
    assert res1.distinct_score == 1
    assert res1.is_completed is False

    # Attempt 2: Question A again correct (duplicate question)
    res2 = grade_quick_check_answer(
        db=db_session,
        user_id=seed_data["user_id"],
        question_id=seed_data["q2_a_id"],
        selected_option_index=1,
    )
    assert res2.is_correct is True
    assert res2.distinct_score == 1  # No inflation!
    assert res2.is_completed is False

    # Attempt 3: Question B correct (second distinct question)
    res3 = grade_quick_check_answer(
        db=db_session,
        user_id=seed_data["user_id"],
        question_id=seed_data["q2_b_id"],
        selected_option_index=1,
    )
    assert res3.is_correct is True
    assert res3.distinct_score == 2
    assert res3.is_completed is True

    prog = db_session.query(StudentConceptProgress).filter_by(
        user_id=seed_data["user_id"],
        concept_id=seed_data["c2_id"],
    ).first()
    assert prog.status == "completed"


def test_incorrect_answers_never_trigger_completion(db_session, seed_data):
    """Repeated incorrect answers must never trigger completion."""
    res1 = grade_quick_check_answer(
        db=db_session,
        user_id=seed_data["user_id"],
        question_id=seed_data["q2_a_id"],
        selected_option_index=0,  # Incorrect
    )
    assert res1.is_completed is False

    res2 = grade_quick_check_answer(
        db=db_session,
        user_id=seed_data["user_id"],
        question_id=seed_data["q2_b_id"],
        selected_option_index=0,  # Incorrect
    )
    assert res2.is_completed is False

    prog = db_session.query(StudentConceptProgress).filter_by(
        user_id=seed_data["user_id"],
        concept_id=seed_data["c2_id"],
    ).first()
    assert prog.status == "needs_revision"


def test_completed_status_is_immutable(db_session, seed_data):
    """Once completed, subsequent incorrect answers do not uncomplete the concept."""
    # Complete the single question concept
    grade_quick_check_answer(
        db=db_session,
        user_id=seed_data["user_id"],
        question_id=seed_data["q1_id"],
        selected_option_index=1,  # Correct
    )
    prog = db_session.query(StudentConceptProgress).filter_by(
        user_id=seed_data["user_id"],
        concept_id=seed_data["c1_id"],
    ).first()
    assert prog.status == "completed"

    # Now answer incorrectly
    res = grade_quick_check_answer(
        db=db_session,
        user_id=seed_data["user_id"],
        question_id=seed_data["q1_id"],
        selected_option_index=0,  # Incorrect
    )
    assert res.is_completed is True

    db_session.refresh(prog)
    assert prog.status == "completed"


def test_quick_check_isolated_from_cui_prediction(db_session, seed_data):
    """Quick Check history must use attempt_type='quick_check' and not 'prediction'."""
    grade_quick_check_answer(
        db=db_session,
        user_id=seed_data["user_id"],
        question_id=seed_data["q1_id"],
        selected_option_index=1,
    )
    history = db_session.query(UnderstandingAttemptHistory).filter_by(
        user_id=seed_data["user_id"],
        concept_id=seed_data["c1_id"],
    ).all()
    assert len(history) == 1
    assert history[0].attempt_type == "quick_check"
    assert history[0].attempt_type != "prediction"


def test_concurrent_same_question_submissions(db_engine, seed_data):
    """Concurrent submissions of the same question must not inflate score."""
    SessionLocal = sessionmaker(bind=db_engine, autoflush=False, autocommit=False)

    def submit_same(opt_idx):
        s = SessionLocal()
        try:
            return grade_quick_check_answer(
                db=s,
                user_id=seed_data["user_id"],
                question_id=seed_data["q2_a_id"],
                selected_option_index=opt_idx,
            )
        finally:
            s.close()

    # 4 concurrent threads submitting question A (all correct)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        futures = [executor.submit(submit_same, 1) for _ in range(4)]
        results = [f.result() for f in futures]

    assert all(r.is_correct for r in results)

    # Verify score with a fresh session
    check_session = SessionLocal()
    prog = check_session.query(StudentConceptProgress).filter_by(
        user_id=seed_data["user_id"],
        concept_id=seed_data["c2_id"],
    ).first()

    assert prog.quick_check_score == 1
    assert prog.status != "completed"  # Multi-question concept requires 2 distinct questions!
    check_session.close()


def test_concurrent_different_questions_submissions(db_engine, seed_data):
    """Concurrent submissions of different questions must aggregate distinct verified scores correctly."""
    SessionLocal = sessionmaker(bind=db_engine, autoflush=False, autocommit=False)

    def submit_q(qid, opt_idx):
        s = SessionLocal()
        try:
            return grade_quick_check_answer(
                db=s,
                user_id=seed_data["user_id"],
                question_id=qid,
                selected_option_index=opt_idx,
            )
        finally:
            s.close()

    # 3 concurrent threads submitting question A (correct), question B (correct), question C (incorrect)
    tasks = [
        (seed_data["q2_a_id"], 1),
        (seed_data["q2_b_id"], 1),
        (seed_data["q2_c_id"], 0),
    ]

    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        futures = [executor.submit(submit_q, qid, opt) for qid, opt in tasks]
        results = [f.result() for f in futures]

    # Verify state with fresh session
    check_session = SessionLocal()
    prog = check_session.query(StudentConceptProgress).filter_by(
        user_id=seed_data["user_id"],
        concept_id=seed_data["c2_id"],
    ).first()

    assert prog is not None
    assert prog.quick_check_score == 2  # Exactly 2 distinct questions answered correctly (A and B)
    assert prog.status == "completed"  # 2 distinct correct answers on multi-question concept completes it!
    check_session.close()
