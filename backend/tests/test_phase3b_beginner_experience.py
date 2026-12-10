import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.diagnostic_test import DiagnosticTest, TestAnswer
from app.models.domain import Domain, Skill
from app.models.profile import Profile
from app.models.user import User
from app.models.question import Question, TestSet, TestSetQuestion
from app.models.understanding import ConceptUnderstandingRecord
from app.services.domain_registry import (
    DOMAIN_REGISTRY,
    DomainStatus,
    get_domain_registry_entry,
    list_all_registry_domains,
    list_enrollable_registry_domains,
    is_domain_enrollable,
    is_domain_curriculum_ready,
)
from app.services.diagnostic_service import (
    start_as_complete_beginner,
    start_beginner_adaptive_check,
    submit_adaptive_question_answer,
    get_test_result,
)
from app.services.profile_service import upsert_profile, change_student_domain
from app.schemas.profile import ProfileUpsertRequest


# ---------------------------------------------------------------------------
# Test Helpers
# ---------------------------------------------------------------------------

def _ensure_basic_questions(db: Session, domain_id: int = 2) -> None:
    skill = db.execute(select(Skill).where(Skill.domain_id == domain_id)).scalars().first()
    if not skill:
        skill = Skill(domain_id=domain_id, name="Core Foundations", is_core=True)
        db.add(skill)
        db.flush()

    test_set = db.execute(select(TestSet).where(TestSet.domain_id == domain_id)).scalars().first()
    if not test_set:
        test_set = TestSet(domain_id=domain_id, name=f"Baseline Set {domain_id}", version=1, status="active")
        db.add(test_set)
        db.flush()

    existing = db.execute(select(Question).where(Question.domain_id == domain_id)).scalars().all()
    if len(existing) < 5:
        for i in range(1, 6):
            q = Question(
                domain_id=domain_id,
                skill_id=skill.id,
                difficulty="basic",
                pattern="concept_mcq",
                question_text=f"Question {i}: What is the output of print({i})?",
                options=[f"{i}", f"{i+1}", f"{i+2}", f"{i+3}"],
                correct_answer=f"{i}",
                status="approved",
            )
            db.add(q)
            db.flush()
            tsq = TestSetQuestion(test_set_id=test_set.id, question_id=q.id, position=i)
            db.add(tsq)
        db.commit()

def _get_or_create_student(db: Session, student_id: int, email: str, domain_id: int = 2) -> User:
    user = db.get(User, student_id)
    if not user:
        user = User(
            id=student_id,
            email=email,
            hashed_password="dummy_hash_for_test",
            full_name=f"Student {student_id}",
            role="student",
        )
        db.add(user)
        db.commit()

    profile = db.get(Profile, student_id)
    if not profile:
        profile = Profile(
            user_id=student_id,
            college_name="Test College",
            course="BCA",
            year_of_study=1,
            degree_duration_years=3,
            current_semester=1,
            domain_id=domain_id,
            target_role="Python Developer",
            hours_per_week=10,
            onboarding_completed=True,
        )
        db.add(profile)
        db.commit()
    else:
        profile.domain_id = domain_id
        profile.onboarding_completed = True
        db.commit()

    return user


# ---------------------------------------------------------------------------
# 1. Career Domain Registry Tests
# ---------------------------------------------------------------------------

def test_registry_contains_all_10_career_domains():
    """Verify registry catalog defines all 10 domains with correct statuses and metadata."""
    domains = list_all_registry_domains()
    assert len(domains) == 10

    # Domains 1-4: ACTIVE, enrollable, curriculum ready
    for domain_id in [1, 2, 3, 4]:
        entry = get_domain_registry_entry(domain_id)
        assert entry is not None
        assert entry.status == DomainStatus.ACTIVE
        assert entry.is_enrollable is True
        assert entry.curriculum_ready is True
        can_enroll, _ = is_domain_enrollable(domain_id)
        assert can_enroll is True
        is_ready, _ = is_domain_curriculum_ready(domain_id)
        assert is_ready is True

    # Domain 5: AUTHORING_ONLY, non-enrollable
    fde = get_domain_registry_entry(5)
    assert fde is not None
    assert fde.name == "Forward Deployed Engineer"
    assert fde.status == DomainStatus.AUTHORING_ONLY
    assert fde.is_enrollable is False
    assert fde.curriculum_ready is False
    can_enroll, reason = is_domain_enrollable(5)
    assert can_enroll is False
    assert "currently in authoring" in reason

    # Domains 6-10: COMING_SOON, non-enrollable
    coming_soon_ids = [6, 7, 8, 9, 10]
    expected_names = [
        "Backend Developer",
        "Data Scientist",
        "AI / Machine Learning Engineer",
        "Data Engineer",
        "UI/UX Designer",
    ]
    for d_id, exp_name in zip(coming_soon_ids, expected_names):
        entry = get_domain_registry_entry(d_id)
        assert entry is not None
        assert entry.name == exp_name
        assert entry.status == DomainStatus.COMING_SOON
        assert entry.is_enrollable is False
        assert entry.curriculum_ready is False
        can_enroll, reason = is_domain_enrollable(d_id)
        assert can_enroll is False
        assert "coming soon" in reason.lower()

    # Domain 10 (UI/UX) has all 12 suggested competencies
    uiux = get_domain_registry_entry(10)
    assert len(uiux.suggested_competencies) == 12
    assert "User research and personas" in uiux.suggested_competencies
    assert "Design systems" in uiux.suggested_competencies


def test_registry_api_endpoint(client: TestClient):
    """Verify GET /domains/registry/all endpoint returns complete enriched catalog."""
    res = client.get("/domains/registry/all")
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 10
    names = [d["name"] for d in data]
    assert "Java Developer" in names
    assert "Python Developer" in names
    assert "Forward Deployed Engineer" in names
    assert "UI/UX Designer" in names


# ---------------------------------------------------------------------------
# 2. Domain Enrollment Gatekeeping Tests
# ---------------------------------------------------------------------------

def test_enrollment_blocks_fde_and_coming_soon_domains(db_session: Session):
    """Verify upsert_profile and change_student_domain reject non-enrollable domains."""
    user = _get_or_create_student(db_session, 801, "gatekeep@test.edu", domain_id=2)

    # 1. Attempt to switch to FDE (Domain 5) -> 400
    with pytest.raises(HTTPException) as exc_info:
        change_student_domain(db_session, user.id, new_domain_id=5)
    assert exc_info.value.status_code == 400
    assert "currently in authoring" in exc_info.value.detail

    # 2. Attempt to switch to UI/UX Designer (Domain 10) -> 400 Coming Soon
    with pytest.raises(HTTPException) as exc_info:
        change_student_domain(db_session, user.id, new_domain_id=10)
    assert exc_info.value.status_code == 400
    assert "coming soon" in exc_info.value.detail.lower()

    # 3. Switching to an active domain (Domain 1: Java) -> succeeds
    updated = change_student_domain(db_session, user.id, new_domain_id=1)
    assert updated.domain_id == 1


# ---------------------------------------------------------------------------
# 3. Beginner Direct Start Tests (Idempotency & Representation)
# ---------------------------------------------------------------------------

def test_beginner_start_creates_clean_unassessed_record(db_session: Session):
    """Verify start_as_complete_beginner creates clean unassessed record without false 100% score."""
    user = _get_or_create_student(db_session, 802, "beginner_clean@test.edu", domain_id=2)

    resp = start_as_complete_beginner(db_session, user, domain_id=2)
    assert resp.starting_level == "beginner"
    assert resp.evaluation_mode == "not_assessed"
    assert resp.is_assessed is False
    assert resp.domain_id == 2

    # Verify physical row in database
    test_row = db_session.get(DiagnosticTest, resp.test_id)
    assert test_row is not None
    assert test_row.total_questions == 0
    assert test_row.score == 0
    assert test_row.percentage == 0.0  # Physical float default in SQLite
    assert test_row.is_completed is True
    assert test_row.starting_level == "beginner"
    assert test_row.shuffled_data == {"beginner_start": True}
    assert test_row.skill_scores == {"mode": "beginner_direct_start", "evaluation": "not_assessed"}

    # Result scorecard inspection
    result = get_test_result(db_session, resp.test_id, user)
    assert result.evaluation_mode == "not_assessed"
    assert result.is_assessed is False
    assert result.percentage is None  # Never displayed as 100% or 0%
    assert result.total_questions == 0
    assert result.score == 0
    assert "Starting from Scratch" in result.advisory_note


def test_beginner_start_idempotency_preserves_history(db_session: Session):
    """Verify repeated beginner-start requests return the same record and do not overwrite prior history."""
    user = _get_or_create_student(db_session, 803, "beginner_idempotent@test.edu", domain_id=2)

    # First call
    first_resp = start_as_complete_beginner(db_session, user, domain_id=2)
    first_id = first_resp.test_id

    # Second call for same student and domain
    second_resp = start_as_complete_beginner(db_session, user, domain_id=2)
    assert second_resp.test_id == first_id
    assert second_resp.evaluation_mode == "not_assessed"

    # Count rows in diagnostic_tests for this user
    all_tests = db_session.execute(
        select(DiagnosticTest).where(DiagnosticTest.user_id == user.id, DiagnosticTest.domain_id == 2)
    ).scalars().all()
    assert len(all_tests) == 1


# ---------------------------------------------------------------------------
# 4. Adaptive 5-Question Check & Denominator Exclusion for Skipped Questions
# ---------------------------------------------------------------------------

def test_adaptive_check_start_flow(db_session: Session):
    """Verify starting 5-question adaptive check sets up 5 basic questions deterministically."""
    _ensure_basic_questions(db_session, domain_id=2)
    user = _get_or_create_student(db_session, 804, "adaptive_start@test.edu", domain_id=2)

    res = start_beginner_adaptive_check(db_session, user, domain_id=2)
    assert res["total_questions"] == 5
    assert res["time_limit_minutes"] == 10
    assert res["is_adaptive"] is True
    assert res["current_question_index"] == 1
    assert len(res["question"].options) == 4

    test_row = db_session.get(DiagnosticTest, res["test_id"])
    assert test_row.total_questions == 5
    assert len(test_row.question_order) == 5
    assert test_row.shuffled_data.get("is_adaptive") is True


def test_skipped_question_excluded_from_denominator(db_session: Session):
    """Verify skipped questions are excluded from scoring denominator and never penalized."""
    _ensure_basic_questions(db_session, domain_id=2)
    user = _get_or_create_student(db_session, 805, "skip_scoring@test.edu", domain_id=2)

    start_res = start_beginner_adaptive_check(db_session, user, domain_id=2)
    test_id = start_res["test_id"]
    test_row = db_session.get(DiagnosticTest, test_id)
    q_order = list(test_row.question_order)

    # Q1: Correct
    q1_id = q_order[0]
    c_idx1 = test_row.shuffled_data[str(q1_id)]["correct_index"]
    correct_opt1 = test_row.shuffled_data[str(q1_id)]["options"][c_idx1]
    res1 = submit_adaptive_question_answer(db_session, test_id, user.id, q1_id, correct_opt1, is_skipped=False, time_spent_seconds=15)
    assert res1["completed"] is False

    # Q2: Skipped
    q2_id = q_order[1]
    res2 = submit_adaptive_question_answer(db_session, test_id, user.id, q2_id, None, is_skipped=True, time_spent_seconds=5)
    assert res2["completed"] is False

    # Q3: Correct
    q3_id = q_order[2]
    c_idx3 = test_row.shuffled_data[str(q3_id)]["correct_index"]
    correct_opt3 = test_row.shuffled_data[str(q3_id)]["options"][c_idx3]
    res3 = submit_adaptive_question_answer(db_session, test_id, user.id, q3_id, correct_opt3, is_skipped=False, time_spent_seconds=20)
    assert res3["completed"] is False

    # Q4: Incorrect
    q4_id = q_order[3]
    c_idx4 = test_row.shuffled_data[str(q4_id)]["correct_index"]
    wrong_opt4 = test_row.shuffled_data[str(q4_id)]["options"][(c_idx4 + 1) % 4]
    res4 = submit_adaptive_question_answer(db_session, test_id, user.id, q4_id, wrong_opt4, is_skipped=False, time_spent_seconds=18)
    assert res4["completed"] is False

    # Q5: Skipped (Final question)
    q5_id = q_order[4]
    res5 = submit_adaptive_question_answer(db_session, test_id, user.id, q5_id, None, is_skipped=True, time_spent_seconds=3)
    assert res5["completed"] is True

    # Evaluation verification:
    # Total questions = 5.
    # Attempted = 3 (Q1, Q3, Q4). Skipped = 2 (Q2, Q5).
    # Correct = 2 (Q1, Q3).
    # Denominator must be 3, NOT 5!
    # Expected percentage = (2 / 3) * 100 = 66.7%
    db_session.refresh(test_row)
    assert test_row.is_completed is True
    assert test_row.score == 2
    assert test_row.percentage == 66.7
    assert test_row.starting_level == "beginner_plus"  # >= 60%

    scorecard = get_test_result(db_session, test_id, user)
    assert scorecard.evaluation_mode == "scored"
    assert scorecard.is_assessed is True
    assert scorecard.percentage == 66.7
    assert scorecard.score == 2
    assert scorecard.total_questions == 5


def test_all_questions_skipped_results_in_inconclusive(db_session: Session):
    """Verify that skipping all questions produces an inconclusive result without zero penalty."""
    _ensure_basic_questions(db_session, domain_id=2)
    user = _get_or_create_student(db_session, 806, "all_skipped@test.edu", domain_id=2)

    start_res = start_beginner_adaptive_check(db_session, user, domain_id=2)
    test_id = start_res["test_id"]
    test_row = db_session.get(DiagnosticTest, test_id)
    q_order = list(test_row.question_order)

    # Skip all 5 questions
    for q_id in q_order:
        submit_adaptive_question_answer(db_session, test_id, user.id, q_id, None, is_skipped=True, time_spent_seconds=2)

    db_session.refresh(test_row)
    assert test_row.is_completed is True
    assert test_row.score == 0
    assert test_row.starting_level == "beginner"

    scorecard = get_test_result(db_session, test_id, user)
    assert scorecard.evaluation_mode == "inconclusive"
    assert scorecard.is_assessed is False
    assert scorecard.percentage is None  # Never displayed as 0%
    assert scorecard.starting_level == "beginner"
    assert "inconclusive" in scorecard.advisory_note.lower()


# ---------------------------------------------------------------------------
# 5. Integrity Rules (Zero CUI or Mastery Increase)
# ---------------------------------------------------------------------------

def test_diagnostic_never_awards_verified_mastery_or_increases_cui(db_session: Session):
    """Verify diagnostic assessment results never create VERIFIED_MASTERED or increase CUI."""
    user = _get_or_create_student(db_session, 807, "no_mastery@test.edu", domain_id=2)

    # Take beginner start
    start_as_complete_beginner(db_session, user, domain_id=2)

    # Check ConceptUnderstandingRecord table
    mastery_rows = db_session.execute(
        select(ConceptUnderstandingRecord).where(ConceptUnderstandingRecord.user_id == user.id)
    ).scalars().all()

    # Zero mastery rows should exist from diagnostic alone
    assert len(mastery_rows) == 0
