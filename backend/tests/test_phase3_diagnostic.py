import pytest
from unittest.mock import patch

from app.config import settings
from app.models.college import College
from app.models.domain import Domain, Skill
from app.models.question import Question, TestSet, TestSetQuestion
from app.models.diagnostic_test import DiagnosticTest, TestAnswer
from app.models.profile import Profile
from app.models.user import User
from app.services.auth_service import create_access_token, hash_password
from app.services.diagnostic_service import (
    REQUIRED_COMPOSITION,
    calculate_starting_level,
    validate_test_set_composition,
)


def get_token_headers(user: User) -> dict[str, str]:
    token = create_access_token(user.id)
    return {"Authorization": f"Bearer {token}"}


def create_test_user(
    db_session,
    email: str,
    role: str = "student",
    domain_id: int = 1,
    onboarding_completed: bool = True,
) -> tuple[User, dict[str, str]]:
    user = User(
        email=email,
        hashed_password=hash_password("Password123!"),
        full_name=f"{role.capitalize()} Tester",
        role=role,
        college_id=1,
        consent_given=True,
    )
    db_session.add(user)
    db_session.flush()

    if role == "student":
        profile = Profile(
            user_id=user.id,
            college_name="Demo Institute of Technology",
            course="B.Tech CSE/IT",
            year_of_study=4,
            domain_id=domain_id,
            target_role="Java Developer",
            duration_months=3,
            hours_per_week=15,
            onboarding_completed=onboarding_completed,
            self_rated_skills=[{"skill": "Java", "level": "Intermediate"}],
        )
        db_session.add(profile)

    db_session.commit()
    db_session.refresh(user)
    return user, get_token_headers(user)


def create_30_test_questions(db_session, domain_id: int = 1, status: str = "approved") -> list[Question]:
    """Creates exactly 30 questions matching the required composition."""
    # Ensure domain and core skill exist
    skill = db_session.query(Skill).filter_by(domain_id=domain_id).first()
    if not skill:
        skill = Skill(domain_id=domain_id, name="Core Java", is_core=True)
        db_session.add(skill)
        db_session.flush()

    questions: list[Question] = []
    idx = 1
    for difficulty, patterns in REQUIRED_COMPOSITION.items():
        for pattern, count in patterns.items():
            for _ in range(count):
                q = Question(
                    domain_id=domain_id,
                    skill_id=skill.id,
                    difficulty=difficulty,
                    pattern=pattern,
                    question_text=f"Sample {difficulty} {pattern} Question {idx} for domain {domain_id}?",
                    options=[f"Option A {idx}", f"Option B {idx}", f"Option C {idx}", f"Option D {idx}"],
                    correct_answer=f"Option A {idx}",
                    explanation=f"Explanation for question {idx}",
                    status=status,
                    reviewer_note="Review note" if status == "approved" else "NEEDS HUMAN REVIEW",
                )
                db_session.add(q)
                questions.append(q)
                idx += 1

    db_session.flush()
    return questions


def create_fixed_test_set(
    db_session,
    domain_id: int = 1,
    status: str = "draft",
    question_status: str = "draft",
) -> TestSet:
    """Creates a test set with exactly 30 questions matching the composition matrix."""
    questions = create_30_test_questions(db_session, domain_id=domain_id, status=question_status)
    test_set = TestSet(
        domain_id=domain_id,
        name="Official Java Baseline Test Set",
        version=1,
        status=status,
    )
    db_session.add(test_set)
    db_session.flush()

    for pos, q in enumerate(questions, start=1):
        tsq = TestSetQuestion(
            test_set_id=test_set.id,
            question_id=q.id,
            position=pos,
        )
        db_session.add(tsq)

    db_session.commit()
    db_session.refresh(test_set)
    return test_set


# =====================================================================
# 1. COMPOSITION GRID VALIDATION TESTS
# =====================================================================
def test_composition_validation_success(db_session):
    test_set = create_fixed_test_set(db_session, domain_id=1, status="draft", question_status="approved")
    is_valid, all_approved, grid, errors = validate_test_set_composition(db_session, test_set)
    assert is_valid is True
    assert all_approved is True
    assert len(errors) == 0
    assert grid["basic"]["concept_mcq"] == 4
    assert grid["basic"]["output_prediction"] == 3
    assert grid["basic"]["spot_the_error"] == 2
    assert grid["basic"]["complete_the_code"] == 1
    assert grid["intermediate"]["concept_mcq"] == 3
    assert grid["intermediate"]["complete_the_code"] == 2
    assert grid["advanced"]["output_prediction"] == 4


def test_composition_validation_detects_wrong_count(db_session):
    test_set = create_fixed_test_set(db_session, domain_id=1, status="draft", question_status="draft")
    # Delete one test set question to make it 29
    tsq = db_session.query(TestSetQuestion).filter_by(test_set_id=test_set.id).first()
    db_session.delete(tsq)
    db_session.commit()

    is_valid, all_approved, grid, errors = validate_test_set_composition(db_session, test_set)
    assert is_valid is False
    assert any("expected exactly 30" in e for e in errors)


# =====================================================================
# 2. ACTIVATION GATING & REFUSAL TESTS
# =====================================================================
def test_cannot_activate_unapproved_set_in_production(client, db_session):
    admin_user, admin_headers = create_test_user(db_session, "headadmin1@opportunity.internal", role="head_admin")
    test_set = create_fixed_test_set(db_session, domain_id=1, status="draft", question_status="draft")

    with patch.object(settings, "ALLOW_DRAFT_QUESTIONS", False):
        res = client.post(f"/admin/test-sets/{test_set.id}/activate", headers=admin_headers)
        assert res.status_code == 400
        assert "all 30 questions must be approved" in res.json()["detail"].lower()


def test_student_refused_start_when_no_active_set(client, db_session):
    student, student_headers = create_test_user(db_session, "student_refused@example.com", domain_id=1)
    # No active set in domain 1
    with patch.object(settings, "ALLOW_DRAFT_QUESTIONS", False):
        res = client.post("/diagnostic/start", headers=student_headers)
        assert res.status_code == 400
        assert "no active diagnostic assessment is currently available" in res.json()["detail"].lower()


def test_activation_success_when_all_approved(client, db_session):
    admin_user, admin_headers = create_test_user(db_session, "headadmin2@opportunity.internal", role="head_admin")
    test_set = create_fixed_test_set(db_session, domain_id=1, status="draft", question_status="approved")

    with patch.object(settings, "ALLOW_DRAFT_QUESTIONS", False):
        res = client.post(f"/admin/test-sets/{test_set.id}/activate", headers=admin_headers)
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "active"
        assert data["can_activate"] is True


# =====================================================================
# 3. SHUFFLING & DETERMINISM & NO-LEAKAGE TESTS
# =====================================================================
def test_shuffling_and_no_answer_leakage(client, db_session):
    test_set = create_fixed_test_set(db_session, domain_id=1, status="active", question_status="approved")

    student_a, headers_a = create_test_user(db_session, "student_a@example.com", domain_id=1)
    student_b, headers_b = create_test_user(db_session, "student_b@example.com", domain_id=1)

    res_a = client.post("/diagnostic/start", headers=headers_a)
    assert res_a.status_code == 200
    data_a = res_a.json()
    assert data_a["total_questions"] == 30
    assert data_a["current_question_index"] == 1
    # Check NO correct_answer or explanation in QuestionPublicResponse
    assert "correct_answer" not in data_a["question"]
    assert "explanation" not in data_a["question"]
    assert len(data_a["question"]["options"]) == 4

    res_b = client.post("/diagnostic/start", headers=headers_b)
    assert res_b.status_code == 200
    data_b = res_b.json()
    assert "correct_answer" not in data_b["question"]
    assert "explanation" not in data_b["question"]

    # Compare seeds in database to confirm distinct per-student random shuffling
    test_a_db = db_session.query(DiagnosticTest).filter_by(user_id=student_a.id).first()
    test_b_db = db_session.query(DiagnosticTest).filter_by(user_id=student_b.id).first()
    assert test_a_db.random_seed != test_b_db.random_seed
    assert set(test_a_db.question_order) == set(test_b_db.question_order)


def test_test_resumability_on_page_refresh(client, db_session):
    create_fixed_test_set(db_session, domain_id=1, status="active", question_status="approved")
    student, headers = create_test_user(db_session, "student_resumable@example.com", domain_id=1)

    res1 = client.post("/diagnostic/start", headers=headers)
    assert res1.status_code == 200
    q1_id = res1.json()["question"]["id"]
    test_id = res1.json()["test_id"]

    # Student refreshes browser -> calls /diagnostic/current
    res_current = client.get("/diagnostic/current", headers=headers)
    assert res_current.status_code == 200
    cur_data = res_current.json()
    assert cur_data["active"] is True
    assert cur_data["test_id"] == test_id
    assert cur_data["question"]["id"] == q1_id

    # Calling /diagnostic/start again resumes smoothly without creating duplicate session
    res_resume = client.post("/diagnostic/start", headers=headers)
    assert res_resume.status_code == 200
    assert res_resume.json()["test_id"] == test_id
    assert res_resume.json()["question"]["id"] == q1_id


# =====================================================================
# 4. ONE-ATTEMPT RULE & ANTI-CHEAT TAB SWITCH TESTS
# =====================================================================
def test_one_attempt_rule_and_tab_switch(client, db_session):
    create_fixed_test_set(db_session, domain_id=1, status="active", question_status="approved")
    student, headers = create_test_user(db_session, "student_once@example.com", domain_id=1)

    start_res = client.post("/diagnostic/start", headers=headers)
    test_id = start_res.json()["test_id"]

    # Record tab switch
    tab_res = client.post(f"/diagnostic/{test_id}/tab-switch", json={"count": 2}, headers=headers)
    assert tab_res.status_code == 200
    assert tab_res.json()["tab_switch_count"] == 2

    # Fast forward: mark test completed in DB
    diag_test = db_session.query(DiagnosticTest).filter_by(id=test_id).first()
    diag_test.is_completed = True
    diag_test.score = 25
    diag_test.score_basic = 9
    diag_test.score_intermediate = 9
    diag_test.score_advanced = 7
    diag_test.starting_level = "advanced"
    diag_test.percentage = 83.3
    db_session.commit()

    # Second start attempt rejected
    retry_res = client.post("/diagnostic/start", headers=headers)
    assert retry_res.status_code == 400
    assert "already completed" in retry_res.json()["detail"].lower()


# =====================================================================
# 5. STARTING LEVEL CALCULATION & SCORECARD TESTS
# =====================================================================
def test_calculate_starting_level_bands():
    # basic < 60% (e.g. 5/10) -> beginner
    assert calculate_starting_level(score_basic=5, score_intermediate=8, score_advanced=8) == "beginner"

    # basic >= 60% and intermediate < 60% (e.g. basic 7, inter 5) -> beginner_plus
    assert calculate_starting_level(score_basic=7, score_intermediate=5, score_advanced=8) == "beginner_plus"

    # intermediate >= 60% and advanced < 50% (e.g. basic 8, inter 7, adv 4) -> intermediate
    assert calculate_starting_level(score_basic=8, score_intermediate=7, score_advanced=4) == "intermediate"

    # intermediate >= 70% and advanced >= 50% (e.g. basic 8, inter 8, adv 6) -> advanced
    assert calculate_starting_level(score_basic=8, score_intermediate=8, score_advanced=6) == "advanced"


def test_scorecard_security_and_skill_filtering(client, db_session):
    test_set = create_fixed_test_set(db_session, domain_id=1, status="active", question_status="approved")
    student, headers = create_test_user(db_session, "student_scorecard@example.com", domain_id=1)

    start_res = client.post("/diagnostic/start", headers=headers)
    test_id = start_res.json()["test_id"]

    # Finalize test
    diag_test = db_session.query(DiagnosticTest).filter_by(id=test_id).first()
    diag_test.is_completed = True
    diag_test.score = 24
    diag_test.percentage = 80.0
    diag_test.score_basic = 10
    diag_test.score_intermediate = 8
    diag_test.score_advanced = 6
    diag_test.starting_level = "advanced"
    diag_test.skill_scores = {
        "Core Java": {"total": 20, "correct": 17},
        "Spring Basics": {"total": 2, "correct": 1},  # < 3 questions: label should be None!
    }
    db_session.commit()

    result_res = client.get(f"/diagnostic/{test_id}/result", headers=headers)
    assert result_res.status_code == 200
    data = result_res.json()

    # SECURITY CHECK: Never leak answer key
    assert "correct_answer" not in data
    assert "explanation" not in data
    assert data["starting_level"] == "advanced"
    assert data["score"] == 24
    assert data["total_questions"] == 30
    assert "indicator" in data["advisory_note"].lower()

    # Skill filtering check
    skill_map = {s["skill_name"]: s for s in data["skill_scores"]}
    assert skill_map["Core Java"]["label"] == "strong"
    # Spring Basics has only 2 questions -> label must be None
    assert skill_map["Spring Basics"]["label"] is None
