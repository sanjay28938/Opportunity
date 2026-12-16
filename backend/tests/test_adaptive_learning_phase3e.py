"""Unit and integration test suite for OpportunityAI Phase 3E: Advanced Adaptive Learning Engine."""

from datetime import datetime, timezone, timedelta
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models.user import User
from app.models.domain import Domain
from app.models.curriculum import (
    CurriculumWeek,
    CurriculumDay,
    Concept,
)
from app.models.understanding import (
    ConceptUnderstandingRecord,
    UnderstandingAttemptHistory,
    StudentMisconceptionLog,
    SpacedReviewItem,
)
from app.services.adaptive_learning_service import (
    AdaptiveLearningService,
    calculate_retention_decay,
)


@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()

    # Seed baseline domain and user
    user = User(
        id=101,
        email="adaptive_student@example.com",
        hashed_password="test_hash",
        role="student",
        full_name="Ada Lovelace",
    )
    domain = Domain(
        id=1,
        name="Java Developer",
        description="Comprehensive Java track",
        version_tag="v1",
    )
    session.add(user)
    session.add(domain)
    session.commit()

    yield session

    session.close()


def test_retention_decay_formula():
    """Verify exponential retention decay modeling adheres to Ebbinghaus stability principles."""
    # Day 0: 100% retention
    r0 = calculate_retention_decay(days_elapsed=0.0, repetition_number=1, last_score=1.0)
    assert r0 == 1.0

    # Retention decays over time
    r1 = calculate_retention_decay(days_elapsed=2.0, repetition_number=1, last_score=0.8)
    r7 = calculate_retention_decay(days_elapsed=7.0, repetition_number=1, last_score=0.8)
    assert 0.0 < r7 < r1 < 1.0

    # Higher repetitions improve stability (higher retention at same elapsed time)
    r_rep1 = calculate_retention_decay(days_elapsed=5.0, repetition_number=1, last_score=0.9)
    r_rep3 = calculate_retention_decay(days_elapsed=5.0, repetition_number=3, last_score=0.9)
    assert r_rep3 > r_rep1


def test_tier_adjustment_struggle_and_demotion(db_session):
    """Verify that score < 0.60 or active misconception activates demotion and scaffolding."""
    # Initial state: student at intermediate tier
    rec = ConceptUnderstandingRecord(
        user_id=101,
        concept_id="c_test_jvm",
        active_pedagogy_tier="intermediate",
        mastery_status="NOT_STARTED",
    )
    db_session.add(rec)
    db_session.commit()

    # SECURITY (M-SEC-03, Batch F): tier derives from server-recorded
    # attempts only; the client latest_score argument is ignored.
    db_session.add(UnderstandingAttemptHistory(
        user_id=101, concept_id="c_test_jvm", attempt_type="quick_check",
        score=0.45, passed=False, submission_payload={}, feedback_details={},
        attempted_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
    ))
    db_session.commit()

    # Step 1: Student gets low score (0.45) recorded server-side
    result = AdaptiveLearningService.evaluate_and_adjust_tier(
        db=db_session,
        user_id=101,
        concept_id="c_test_jvm",
        latest_score=0.45,
    )

    assert result.direction == "demoted"
    assert result.active_tier == "beginner"
    assert result.scaffolding_needed is True
    assert "fell below 0.60 threshold" in result.reason

    # Verify persisted in database
    db_session.refresh(rec)
    assert rec.active_pedagogy_tier == "beginner"

    # Step 2: Demoted at lowest tier stays at beginner
    db_session.add(UnderstandingAttemptHistory(
        user_id=101, concept_id="c_test_jvm", attempt_type="quick_check",
        score=0.30, passed=False, submission_payload={}, feedback_details={},
        attempted_at=datetime(2026, 1, 2, tzinfo=timezone.utc),
    ))
    db_session.commit()
    result2 = AdaptiveLearningService.evaluate_and_adjust_tier(
        db=db_session,
        user_id=101,
        concept_id="c_test_jvm",
        latest_score=0.30,
        detected_misconceptions=["PY_MUTABLE_DEFAULT_ARG"],
    )
    assert result2.active_tier == "beginner"
    assert result2.scaffolding_needed is True
    assert "Cognitive misconception detected" in result2.reason


def test_tier_adjustment_excellence_and_promotion(db_session):
    """Verify that consistent high scores (>= 0.85) promote student across tiers toward master."""
    rec = ConceptUnderstandingRecord(
        user_id=101,
        concept_id="c_test_threads",
        active_pedagogy_tier="intermediate",
        mastery_status="PROVISIONAL_COMPETENT",
    )
    db_session.add(rec)
    db_session.commit()

    # Add historical high scores (server-recorded evidence, Batch F)
    hist = UnderstandingAttemptHistory(
        user_id=101,
        concept_id="c_test_threads",
        attempt_type="transfer",
        score=0.90,
        passed=True,
        submission_payload={},
        feedback_details={},
        attempted_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
    )
    db_session.add(hist)
    db_session.commit()
    db_session.add(UnderstandingAttemptHistory(
        user_id=101, concept_id="c_test_threads", attempt_type="quick_check",
        score=0.92, passed=True, submission_payload={}, feedback_details={},
        attempted_at=datetime(2026, 1, 2, tzinfo=timezone.utc),
    ))
    db_session.commit()

    # Second high score: triggers promotion to advanced. A forged client
    # latest_score of 0.99 must be ignored (server evidence governs).
    result = AdaptiveLearningService.evaluate_and_adjust_tier(
        db=db_session,
        user_id=101,
        concept_id="c_test_threads",
        latest_score=0.99,
    )

    assert result.direction == "promoted"
    assert result.active_tier == "advanced"
    assert result.scaffolding_needed is False

    # Add another high score and promote to master
    hist2 = UnderstandingAttemptHistory(
        user_id=101,
        concept_id="c_test_threads",
        attempt_type="debug",
        score=0.95,
        passed=True,
        submission_payload={},
        feedback_details={},
        attempted_at=datetime(2026, 1, 3, tzinfo=timezone.utc),
    )
    db_session.add(hist2)
    db_session.commit()

    result_master = AdaptiveLearningService.evaluate_and_adjust_tier(
        db=db_session,
        user_id=101,
        concept_id="c_test_threads",
        latest_score=0.96,
    )
    assert result_master.direction == "promoted"
    assert result_master.active_tier == "master"


def test_prerequisite_gap_diagnosis(db_session):
    """Verify that missing or struggling prerequisites correctly flag blockers."""
    # Seed curriculum: Week 1, Day 1 (Concept A), Day 2 (Concept B)
    week = CurriculumWeek(id=1, domain_id=1, week_number=1, title="Week 1", goal="Foundations")
    day1 = CurriculumDay(id=10, week_id=1, day_number=1, title="Day 1", goal="Goal 1")
    day2 = CurriculumDay(id=11, week_id=1, day_number=2, title="Day 2", goal="Goal 2")
    concept_a = Concept(id="concept_a", day_id=10, order_index=1, title="Prerequisite Concept A")
    concept_b = Concept(id="concept_b", day_id=11, order_index=1, title="Dependent Concept B")

    db_session.add_all([week, day1, day2, concept_a, concept_b])
    db_session.commit()

    # Case 1: Student has NOT started Concept A
    diag1 = AdaptiveLearningService.diagnose_prerequisite_gaps(
        db=db_session,
        user_id=101,
        concept_id="concept_b",
    )
    assert diag1.has_unresolved_gaps is True
    assert diag1.critical_gap_count == 1
    assert diag1.readiness_status == "blocked"
    assert diag1.gaps[0].prerequisite_concept_id == "concept_a"

    # Case 2: Student is STRUGGLING on Concept A
    rec_a = ConceptUnderstandingRecord(
        user_id=101,
        concept_id="concept_a",
        cui=0.45,
        mastery_status="STRUGGLING",
    )
    db_session.add(rec_a)
    db_session.commit()

    diag2 = AdaptiveLearningService.diagnose_prerequisite_gaps(
        db=db_session,
        user_id=101,
        concept_id="concept_b",
    )
    assert diag2.has_unresolved_gaps is True
    assert diag2.critical_gap_count == 1
    assert diag2.readiness_status == "blocked"

    # Case 3: Student achieves VERIFIED_MASTERED on Concept A
    rec_a.mastery_status = "VERIFIED_MASTERED"
    rec_a.cui = 0.88
    db_session.commit()

    diag3 = AdaptiveLearningService.diagnose_prerequisite_gaps(
        db=db_session,
        user_id=101,
        concept_id="concept_b",
    )
    assert diag3.has_unresolved_gaps is False
    assert diag3.critical_gap_count == 0
    assert diag3.readiness_status == "ready"


def test_spaced_review_progression_and_reset(db_session):
    """Verify spaced review expands intervals on pass (>= 0.75) and resets on fail (< 0.75)."""
    # First schedule: pass with 0.80 -> 1 day interval
    item1 = AdaptiveLearningService.schedule_spaced_review(
        db=db_session,
        user_id=101,
        concept_id="concept_spaced_1",
        recall_score=0.80,
    )
    assert item1.interval_days == 1
    assert item1.repetition_number == 1
    assert item1.status == "PENDING"

    # Second schedule: pass with 0.85 -> 3 day interval (Repetition 2)
    item2 = AdaptiveLearningService.schedule_spaced_review(
        db=db_session,
        user_id=101,
        concept_id="concept_spaced_1",
        recall_score=0.85,
    )
    assert item2.interval_days == 3
    assert item2.repetition_number == 2
    assert item2.status == "PENDING"

    # Third schedule: pass with 0.90 -> 7 day interval (Repetition 3)
    item3 = AdaptiveLearningService.schedule_spaced_review(
        db=db_session,
        user_id=101,
        concept_id="concept_spaced_1",
        recall_score=0.90,
    )
    assert item3.interval_days == 7
    assert item3.repetition_number == 3

    # Fourth schedule: FAIL recall with 0.50 -> Reset to repetition 1, 1 day interval, status DUE
    item4 = AdaptiveLearningService.schedule_spaced_review(
        db=db_session,
        user_id=101,
        concept_id="concept_spaced_1",
        recall_score=0.50,
    )
    assert item4.interval_days == 1
    assert item4.repetition_number == 1
    assert item4.status == "DUE"


def test_remediation_queue_prioritization(db_session):
    """Verify remediation queue orders by urgent (misconceptions) -> high (struggling) -> medium (reviews)."""
    # 1. Add unresolved misconception (urgent)
    misc = StudentMisconceptionLog(
        user_id=101,
        concept_id="c_sql_join",
        misconception_code="SQL_CARTESIAN_PRODUCT",
        certainty="definitive",
        was_resolved=False,
    )
    # 2. Add struggling concept (high)
    struggle = ConceptUnderstandingRecord(
        user_id=101,
        concept_id="c_jvm_gc",
        cui=0.52,
        transfer_score=0.50,
        debug_score=0.55,
        mastery_status="STRUGGLING",
    )
    # 3. Add due spaced review (medium)
    review = SpacedReviewItem(
        user_id=101,
        concept_id="c_hashmap",
        repetition_number=1,
        interval_days=1,
        due_date=datetime.now(timezone.utc) - timedelta(hours=2),
        status="DUE",
    )

    db_session.add_all([misc, struggle, review])
    db_session.commit()

    queue = AdaptiveLearningService.get_remediation_queue(db=db_session, user_id=101)

    assert queue.total_remediations == 3
    assert queue.urgent_count == 1
    assert queue.items[0].priority == "urgent"
    assert queue.items[0].task_type == "misconception_repair"
    assert queue.items[1].priority == "high"
    assert queue.items[1].task_type == "weak_vector_drill"
    assert queue.items[2].priority == "medium"
    assert queue.items[2].task_type == "spaced_retrieval"


def test_adaptive_learning_path_generation(db_session):
    """Verify adaptive learning path unlocks sequentially and flags struggling blockers."""
    week = CurriculumWeek(id=2, domain_id=1, week_number=1, title="Java Week 1", goal="Core")
    day1 = CurriculumDay(id=20, week_id=2, day_number=1, title="Day 1", goal="G1")
    day2 = CurriculumDay(id=21, week_id=2, day_number=2, title="Day 2", goal="G2")
    c1 = Concept(id="path_c1", day_id=20, order_index=1, title="Variables & Types")
    c2 = Concept(id="path_c2", day_id=20, order_index=2, title="Control Flow")
    c3 = Concept(id="path_c3", day_id=21, order_index=1, title="Arrays")

    # c1 is mastered
    r1 = ConceptUnderstandingRecord(
        user_id=101,
        concept_id="path_c1",
        cui=0.88,
        mastery_status="VERIFIED_MASTERED",
    )
    db_session.add_all([week, day1, day2, c1, c2, c3, r1])
    db_session.commit()

    path = AdaptiveLearningService.generate_adaptive_learning_path(
        db=db_session,
        user_id=101,
        domain_id=1,
    )

    assert path.total_concepts == 3
    assert path.mastered_count == 1
    assert path.ready_count == 1
    assert path.locked_count == 1
    assert path.nodes[0].status == "mastered"
    assert path.nodes[1].status == "ready_to_learn"
    assert path.nodes[2].status == "locked"
    assert path.next_recommended_concept == "path_c2"
