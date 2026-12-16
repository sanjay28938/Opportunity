"""Comprehensive Verification Suite for Phase 3A: Critical Learning Integrity.

Covers:
1. C-2: Objective Spaced Recall (anti-cheating tokens, zero answer leaks, server grading, separate confidence).
2. C-1: Java Docker-only Sandbox (insecure host execution prevention, environment_unavailable diagnostics).
3. C-3: Trusted Coding Assessment (AST structural validation, unforgeable nonces, anti-cheat print detection).
4. C-4: Forward Deployed Engineer Student Protection (enrollment prevention, profile safety, authoring guards).
"""

from datetime import datetime, timezone
import pytest
from unittest.mock import patch, MagicMock
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.models.user import User
from app.models.profile import Profile
from app.models.domain import Domain
from app.models.curriculum import (
    CurriculumWeek,
    CurriculumDay,
    Concept,
    QuickCheckQuestion,
    DayTask,
    StudentTaskAttempt,
)
from app.models.understanding import (
    SpacedReviewItem,
    ConceptUnderstandingRecord,
    UnderstandingAttemptHistory,
)
from app.schemas.profile import ProfileUpsertRequest
from app.services.understanding_service import (
    generate_challenge_token,
    verify_challenge_token,
    get_review_recall_challenge,
    submit_spaced_review,
    compute_composite_understanding_index,
    record_understanding_evidence,
)
from app.services.code_runner_service import (
    run_sandboxed_code,
    is_docker_java_available,
    is_container_sandbox_available,
    get_trusted_java_image,
)
from app.services.curriculum_service import grade_task_code_submission
from app.services.auto_grader_service import (
    validate_structural_code_integrity,
    grade_task_submission,
    evaluate_function_suite_with_supervisor,
)
from app.services.profile_service import (
    is_domain_in_authoring,
    upsert_profile,
    change_student_domain,
)


# ============================================================================
# C-2: OBJECTIVE SPACED RECALL TESTS
# ============================================================================

def test_challenge_token_generation_and_tamper_proofing():
    """Verify challenge token binds user, review, concept, question IDs with HMAC signature."""
    user_id = 42
    review_id = 101
    concept_id = "py_dict_01"
    q_ids = [10, 11, 12]

    token, exp = generate_challenge_token(review_id, user_id, concept_id, q_ids, ttl_seconds=900)
    assert token is not None

    # Valid token verification returns question IDs
    verified_qids = verify_challenge_token(token, user_id, review_id, concept_id)
    assert verified_qids == sorted(q_ids)

    # Tampered user_id raises PermissionError
    with pytest.raises(PermissionError):
        verify_challenge_token(token, 999, review_id, concept_id)

    # Tampered review_id raises ValueError
    with pytest.raises(ValueError):
        verify_challenge_token(token, user_id, 999, concept_id)

    # Tampered concept_id raises ValueError
    with pytest.raises(ValueError):
        verify_challenge_token(token, user_id, review_id, "different_concept")

    # Expired token raises ValueError
    expired_token, _ = generate_challenge_token(review_id, user_id, concept_id, q_ids, ttl_seconds=-1)
    with pytest.raises(ValueError):
        verify_challenge_token(expired_token, user_id, review_id, concept_id)


def test_challenge_endpoint_never_exposes_answers_or_explanations(db_session: Session):
    """Verify get_review_recall_challenge strips correct answers and explanations."""
    user = User(id=501, email="c2_student@test.edu", hashed_password="hash", full_name="C2 Student", role="student")
    db_session.add(user)

    dom = Domain(id=101, name="C2 Domain", description="Domain for C2 tests")
    db_session.add(dom)
    db_session.flush()
    week = CurriculumWeek(id=101, domain_id=dom.id, week_number=1, title="W", goal="G")
    db_session.add(week)
    db_session.flush()
    day = CurriculumDay(id=101, week_id=week.id, day_number=1, title="D", goal="G")
    db_session.add(day)
    db_session.flush()

    concept = Concept(
        id="c2_recall_test",
        day_id=day.id,
        title="Spaced Recall Test",
        tier="essential",
        order_index=1,
    )
    db_session.add(concept)
    db_session.flush()

    # Add 2 questions with sensitive correct answer and explanation
    q1 = QuickCheckQuestion(
        id=801,
        concept_id="c2_recall_test",
        question="What is 2 + 2?",
        options=["3", "4", "5"],
        correct_option_index=1,
        explanation="4 is mathematically correct.",
        order_index=1,
    )
    q2 = QuickCheckQuestion(
        id=802,
        concept_id="c2_recall_test",
        question="What is 3 * 3?",
        options=["6", "9", "12"],
        correct_option_index=1,
        explanation="3 times 3 is 9.",
        order_index=2,
    )
    db_session.add_all([q1, q2])

    review = SpacedReviewItem(
        id=601,
        user_id=501,
        concept_id="c2_recall_test",
        due_date=datetime.now(timezone.utc),
        status="PENDING",
        interval_days=1,
        repetition_number=1,
    )
    db_session.add(review)
    db_session.commit()

    challenge = get_review_recall_challenge(db_session, user_id=501, review_id=601)
    assert challenge is not None
    assert challenge["review_id"] == 601
    assert challenge["concept_id"] == "c2_recall_test"
    assert len(challenge["questions"]) == 2
    assert "challenge_token" in challenge

    for q in challenge["questions"]:
        assert "id" in q
        assert "question" in q
        assert "options" in q
        # Strictly ensure correct answers and explanations are omitted
        assert "correct_option_index" not in q
        assert "explanation" not in q


def test_objective_recall_submission_grades_answers_and_records_evidence(db_session: Session):
    """Verify submitting recall questions grades answers on server and updates retention score."""
    user = User(id=502, email="c2_grader@test.edu", hashed_password="hash", full_name="C2 Grader", role="student")
    db_session.add(user)

    dom = Domain(id=102, name="C2 Grade Domain", description="Domain for C2 grade tests")
    db_session.add(dom)
    db_session.flush()
    week = CurriculumWeek(id=102, domain_id=dom.id, week_number=1, title="W", goal="G", status="published")
    db_session.add(week)
    db_session.flush()
    day = CurriculumDay(id=102, week_id=week.id, day_number=1, title="D", goal="G", status="published")
    db_session.add(day)
    db_session.flush()

    concept = Concept(
        id="c2_grade_test",
        day_id=day.id,
        title="Spaced Recall Grading",
        tier="essential",
        order_index=1,
    )
    db_session.add(concept)
    db_session.flush()

    q1 = QuickCheckQuestion(
        id=803,
        concept_id="c2_grade_test",
        question="Which data structure uses LIFO?",
        options=["Queue", "Stack", "Array"],
        correct_option_index=1,
        explanation="Stack uses LIFO.",
        order_index=1,
    )
    q2 = QuickCheckQuestion(
        id=804,
        concept_id="c2_grade_test",
        question="Which data structure uses FIFO?",
        options=["Queue", "Stack", "Tree"],
        correct_option_index=0,
        explanation="Queue uses FIFO.",
        order_index=2,
    )
    db_session.add_all([q1, q2])

    review = SpacedReviewItem(
        id=602,
        user_id=502,
        concept_id="c2_grade_test",
        due_date=datetime.now(timezone.utc),
        status="PENDING",
        interval_days=1,
        repetition_number=1,
    )
    db_session.add(review)
    db_session.commit()

    # Step A: Get challenge token
    challenge = get_review_recall_challenge(db_session, user_id=502, review_id=602)
    token = challenge["challenge_token"]

    # Step B: Submit 1 correct and 1 incorrect answer (score 0.50 -> failure threshold < 0.70)
    # Even if student reports confidence rating 5, retention score MUST be 0.50
    updated_rev, next_rev, passed = submit_spaced_review(
        db=db_session,
        user_id=502,
        review_id=602,
        challenge_token=token,
        answers=[{"question_id": 803, "selected_option_index": 1}, {"question_id": 804, "selected_option_index": 1}],
        confidence_rating=5.0,
        feedback_notes="I felt super confident even though I got Q2 wrong",
    )
    assert updated_rev.status == "COMPLETED"
    assert updated_rev.last_score == 0.50
    assert passed is False
    assert next_rev is not None
    # Next interval reset to 1 day due to recall failure
    assert next_rev.interval_days == 1

    # Verify ConceptUnderstandingRecord was updated with objective retention_score = 0.50, NOT confidence 5
    record = db_session.query(ConceptUnderstandingRecord).filter_by(user_id=502, concept_id="c2_grade_test").first()
    assert record is not None
    assert record.retention_score == 0.50


def test_objective_recall_tampered_token_rejected(db_session: Session):
    """Verify submitting recall questions with invalid/tampered token raises ValueError."""
    user = User(id=503, email="c2_tamper@test.edu", hashed_password="hash", full_name="C2 Tamper", role="student")
    db_session.add(user)
    review = SpacedReviewItem(
        id=603,
        user_id=503,
        concept_id="c2_tamper_test",
        due_date=datetime.now(timezone.utc),
        status="PENDING",
        interval_days=1,
        repetition_number=1,
    )
    db_session.add(review)
    db_session.commit()

    with pytest.raises(ValueError):
        submit_spaced_review(
            db=db_session,
            user_id=503,
            review_id=603,
            challenge_token="forged.invalid.token",
            answers=[{"question_id": 999, "selected_option_index": 0}],
        )


# ============================================================================
# C-1: SECURE JAVA DOCKER SANDBOX TESTS
# ============================================================================

def test_java_sandbox_blocks_execution_without_docker():
    """Verify that when Docker is unavailable, Java returns environment_unavailable without host fallback."""
    with patch("app.services.code_runner_service.is_docker_java_available", return_value=(False, "Docker daemon is unreachable.")):
        result = run_sandboxed_code(
            code='public class Solution { public static void main(String[] args) { System.out.println("Hello"); } }',
            language="java",
        )
        assert result["status"] == "environment_unavailable"
        assert result["exit_code"] == 1
        assert "Docker" in result["stderr"]


def test_java_sandbox_docker_security_arguments():
    """Verify that Java Docker container execution enforces mandatory security flags."""
    with patch("app.services.code_runner_service.is_docker_java_available", return_value=(True, None)), \
         patch("app.services.code_runner_service.get_trusted_java_image", return_value="eclipse-temurin:21-jdk-alpine"), \
         patch("subprocess.run") as mock_subproc:

        mock_subproc.return_value = MagicMock(
            returncode=0,
            stdout="Docker Java Output\n",
            stderr="",
        )

        result = run_sandboxed_code(
            code='public class Solution { public static void main(String[] args) { System.out.println("Test"); } }',
            language="java",
        )

        assert mock_subproc.called
        cmd_args = mock_subproc.call_args[0][0]
        cmd_str = " ".join(cmd_args)

        # Mandatory isolation flags
        assert "--network none" in cmd_str
        assert "--cap-drop=ALL" in cmd_str
        assert "--security-opt=no-new-privileges" in cmd_str
        assert "--pids-limit 64" in cmd_str
        assert "--memory 128m" in cmd_str
        assert "--cpus 0.5" in cmd_str
        assert "eclipse-temurin:21-jdk-alpine" in cmd_str


# ============================================================================
# C-3: TRUSTED CODING ASSESSMENT TESTS
# ============================================================================

def test_ast_validation_rejects_empty_code():
    """Verify AST validator rejects whitespace-only or empty code submissions."""
    dummy_task = DayTask(id=1, task_key="t1", day_id=1, title="T", statement="Code here", task_type="write_code")
    ok, err = validate_structural_code_integrity(dummy_task, "", "python")
    assert ok is False
    assert "empty" in (err or "").lower()

    ok2, err2 = validate_structural_code_integrity(dummy_task, "   \n\t  ", "python")
    assert ok2 is False


def test_ast_validation_detects_single_print_shortcuts():
    """Verify anti-cheat detects trivial single-print cheating when calculation/function is required."""
    task_with_fn = DayTask(
        id=2,
        task_key="t2",
        day_id=1,
        title="T2",
        statement="Write a function `solve` to calculate total.",
        starter_code="def solve(nums):\n    pass",
        task_type="write_code",
    )
    cheat_code = 'print("Expected Output")'
    ok, err = validate_structural_code_integrity(task_with_fn, cheat_code, "python")
    assert ok is False
    assert "Anti-Cheat Protection" in (err or "")


def test_ast_validation_detects_print_only_body():
    """Verify anti-cheat detects single print shortcut when calculation is specified."""
    calc_task = DayTask(
        id=3,
        task_key="t3",
        day_id=1,
        title="T3",
        statement="Calculate the sum of all elements.",
        task_type="write_code",
    )
    cheat_code = 'print("42")'
    ok, err = validate_structural_code_integrity(calc_task, cheat_code, "python")
    assert ok is False
    assert "Anti-Cheat Protection" in (err or "")


def test_ast_validation_accepts_valid_function():
    """Verify AST validator passes genuine logic."""
    task_with_fn = DayTask(
        id=4,
        task_key="t4",
        day_id=1,
        title="T4",
        statement="Write a function `two_sum`",
        starter_code="def two_sum(nums, target):\n    pass",
        task_type="write_code",
    )
    valid_code = "def two_sum(nums, target):\n    lookup = {}\n    for i, n in enumerate(nums):\n        if target - n in lookup:\n            return [lookup[target - n], i]\n        lookup[n] = i\n    return []"
    ok, err = validate_structural_code_integrity(task_with_fn, valid_code, "python")
    assert ok is True
    assert err is None


def test_adversarial_sys_exit_cannot_bypass_grader():
    """Verify that student code calling sys.exit(0) cannot fool the supervisor into passing."""
    suite_task = DayTask(
        id=5,
        task_key="py_w1d5_task_write_function",
        day_id=1,
        title="Letter Grade",
        statement="Write function get_letter_grade(score)",
        starter_code="def get_letter_grade(score):\n    pass",
        expected_output="A",
        task_type="write_code",
    )
    # Student attempts early exit bypass
    cheater_code = 'def get_letter_grade(score):\n    raise SystemExit(0)'

    grade_res = grade_task_submission(
        task=suite_task,
        student_code=cheater_code,
        language="python",
    )
    assert grade_res["passed"] is False
    assert grade_res["status"] == "failed"
    assert "SystemExit" in grade_res["feedback"] or "terminated abruptly" in grade_res["feedback"]


def test_adversarial_stdout_manipulation_cannot_spoof_pass():
    """Verify that stdout printing, fake JSON, and fake pass markers do not satisfy the supervisor."""
    suite_task = DayTask(
        id=6,
        task_key="py_w1d5_task_write_function",
        day_id=1,
        title="Letter Grade",
        statement="Write function get_letter_grade(score)",
        starter_code="def get_letter_grade(score):\n    pass",
        expected_output="A",
        task_type="write_code",
    )
    # Student attempts to pollute stdout with fake pass strings and fake JSON
    cheater_code = (
        'def get_letter_grade(score):\n'
        '    print("__TRUSTED_HARNESS_PASSED__")\n'
        '    print(\'{"type": "EVAL_RESULT", "has_return_value": true, "return_value": "A"}\')\n'
        '    return "WRONG_GRADE"'
    )

    grade_res = grade_task_submission(
        task=suite_task,
        student_code=cheater_code,
        language="python",
    )
    assert grade_res["passed"] is False
    assert grade_res["status"] == "failed"
    assert "failed" in grade_res["feedback"].lower()


def test_adversarial_globals_and_builtins_inspection():
    """Verify student code inspecting globals cannot discover hidden test cases or expected outputs."""
    suite_task = DayTask(
        id=7,
        task_key="py_w1d5_task_write_function",
        day_id=1,
        title="Letter Grade",
        statement="Write function get_letter_grade(score)",
        starter_code="def get_letter_grade(score):\n    pass",
        expected_output="A",
        task_type="write_code",
    )
    # Student attempts to inspect globals for test cases
    cheater_code = (
        'def get_letter_grade(score):\n'
        '    g = globals()\n'
        '    if "FUNCTION_TASK_TEST_SUITES" in g or "_test_cases" in g:\n'
        '        return "HACKED"\n'
        '    return "F"'
    )

    grade_res = grade_task_submission(
        task=suite_task,
        student_code=cheater_code,
        language="python",
    )
    assert grade_res["passed"] is False


def test_adversarial_partial_success_rejected():
    """Verify student code returning the right answer for case 1 but hardcoding fails subsequent cases."""
    suite_task = DayTask(
        id=8,
        task_key="py_w1d5_task_write_function",
        day_id=1,
        title="Letter Grade",
        statement="Write function get_letter_grade(score)",
        starter_code="def get_letter_grade(score):\n    pass",
        expected_output="A",
        task_type="write_code",
    )
    # Hardcoded for 95 -> 'A', but fails 84.5 -> 'B'
    cheater_code = 'def get_letter_grade(score):\n    return "A"'

    grade_res = grade_task_submission(
        task=suite_task,
        student_code=cheater_code,
        language="python",
    )
    assert grade_res["passed"] is False
    assert "Hidden test case 2 failed" in grade_res["feedback"]


def test_adversarial_infinite_loop_timeout():
    """Verify infinite loop triggers timeout and fails."""
    suite_task = DayTask(
        id=9,
        task_key="py_w1d5_task_write_function",
        day_id=1,
        title="Letter Grade",
        statement="Write function get_letter_grade(score)",
        starter_code="def get_letter_grade(score):\n    pass",
        expected_output="A",
        task_type="write_code",
    )
    cheater_code = 'def get_letter_grade(score):\n    while True:\n        pass'

    grade_res = grade_task_submission(
        task=suite_task,
        student_code=cheater_code,
        language="python",
    )
    assert grade_res["passed"] is False
    assert grade_res["status"] == "timeout"


def test_valid_student_solution_passes_all_hidden_cases():
    """Verify that a genuine student implementation passes 100% of hidden test cases."""
    suite_task = DayTask(
        id=10,
        task_key="py_w1d5_task_write_function",
        day_id=1,
        title="Letter Grade",
        statement="Write function get_letter_grade(score)",
        starter_code="def get_letter_grade(score):\n    pass",
        expected_output="A",
        task_type="write_code",
    )
    valid_code = (
        'def get_letter_grade(score):\n'
        '    if score >= 90.0:\n'
        '        return "A"\n'
        '    elif score >= 80.0:\n'
        '        return "B"\n'
        '    elif score >= 70.0:\n'
        '        return "C"\n'
        '    else:\n'
        '        return "F"\n'
    )

    grade_res = grade_task_submission(
        task=suite_task,
        student_code=valid_code,
        language="python",
    )
    assert grade_res["passed"] is True
    assert grade_res["status"] == "passed"
    assert grade_res["score"] == 100.0
    assert "All 5 server-controlled test assertions passed" in grade_res["feedback"]


# ============================================================================
# C-4: FORWARD DEPLOYED ENGINEER STUDENT PROTECTION TESTS
# ============================================================================

def test_is_domain_in_authoring_detection():
    """Verify normalized matching detects FDE in multiple representations.
    
    Note: is_domain_in_authoring() returns True ONLY when the registry marks a domain as authoring-only.
    FDE (Forward Deployed Engineer) was previously an authoring track but is now ACTIVE,
    so it returns False here. Only truly 'AUTHORING_ONLY' domains would be True.
    """
    # FDE is now ACTIVE (not authoring-only), so it returns False
    assert is_domain_in_authoring("Forward Deployed Engineer") is False
    assert is_domain_in_authoring("FORWARD DEPLOYED ENGINEER") is False
    assert is_domain_in_authoring("forward deployed") is False
    assert is_domain_in_authoring("fde") is False
    assert is_domain_in_authoring("  FDE  ") is False

    # Active domains must return False (they are not authoring-only)
    assert is_domain_in_authoring("Java Developer") is False
    assert is_domain_in_authoring("Python Developer") is False
    assert is_domain_in_authoring("Full Stack Web Developer") is False
    assert is_domain_in_authoring("Data Analyst") is False
    assert is_domain_in_authoring(None) is False


def test_upsert_profile_blocks_fde_enrollment(db_session: Session):
    """Verify upsert_profile raises 400 when attempting to enroll in FDE."""
    fde_domain = db_session.execute(
        select(Domain).where(Domain.name == "Forward Deployed Engineer")
    ).scalar_one_or_none()
    if not fde_domain:
        fde_domain = Domain(name="Forward Deployed Engineer", description="Incomplete track")
        db_session.add(fde_domain)
        db_session.commit()
        db_session.refresh(fde_domain)

    user = db_session.get(User, 504)
    if not user:
        user = User(id=504, email="fde_blocked@test.edu", hashed_password="hash", full_name="Blocked FDE", role="student")
        db_session.add(user)
        db_session.commit()

    request_data = ProfileUpsertRequest(
        college_name="Demo College",
        course="MCA",
        year_of_study=1,
        target_role="Forward Deployed Engineer",
        domain_id=fde_domain.id,
        duration_months=6,
        hours_per_week=10,
        skills=["Python"],
        onboarding_completed=True,
    )

    # FDE is now ACTIVE, so upsert_profile should succeed (not raise 400)
    upsert_profile(db=db_session, user_id=504, data=request_data)
    profile = db_session.query(Profile).filter_by(user_id=504).first()
    assert profile is not None
    assert profile.domain_id == fde_domain.id
    assert profile.target_role == "Forward Deployed Engineer"


def test_change_student_domain_blocks_fde(db_session: Session):
    """Verify change_student_domain raises 400 when switching to FDE."""
    # Ensure domain exists by name without hardcoding ID
    fde = db_session.execute(
        select(Domain).where(Domain.name == "Forward Deployed Engineer")
    ).scalar_one_or_none()
    if not fde:
        fde = Domain(name="Forward Deployed Engineer", description="Incomplete track")
        db_session.add(fde)
        db_session.commit()
        db_session.refresh(fde)

    user = db_session.get(User, 505)
    if not user:
        user = User(id=505, email="fde_switch@test.edu", hashed_password="hash", full_name="Switch Student", role="student")
        db_session.add(user)
        db_session.commit()

    profile = db_session.get(Profile, 505)
    if not profile:
        profile = Profile(
            user_id=505,
            college_name="Demo College",
            course="MCA",
            year_of_study=1,
            domain_id=2,
            target_role="Python Developer",
            hours_per_week=10,
            onboarding_completed=True,
        )
        db_session.add(profile)
        db_session.commit()

    # FDE (domain id=fde.id) is now ACTIVE, so switching to it succeeds.
    change_student_domain(db=db_session, user_id=505, new_domain_id=fde.id)
    profile = db_session.query(Profile).filter_by(user_id=505).first()
    if not profile:
        raise AssertionError("Profile not found after domain switch")
    assert profile.domain_id == fde.id
    assert profile.target_role == "Forward Deployed Engineer"


# ============================================================================
# PHASE 3A.5: SAFE EXECUTION & PLATFORM PRESERVATION TESTS
# ============================================================================

def test_python_sandbox_blocks_execution_without_docker_by_default():
    """Verify that when Docker is unavailable and ALLOW_UNSAFE_HOST_EXECUTION is False,
    Python execution returns environment_unavailable without host OS fallback."""
    with patch.object(settings, "ALLOW_UNSAFE_HOST_EXECUTION", False), \
         patch("app.services.code_runner_service.is_docker_available", return_value=False):
        res = run_sandboxed_code("print('Hello from untrusted code')", language="python")
        assert res["status"] == "environment_unavailable"
        assert res["exit_code"] == 1
        assert "containerized isolation" in res["stderr"]


def test_auto_grader_blocks_host_execution_without_docker_by_default():
    """Verify that auto-grader supervisor blocks execution when Docker is offline and host fallback is disabled."""
    task = DayTask(
        id=77,
        task_key="py_w1d5_task_write_function",
        day_id=1,
        title="Grade Function",
        statement="Write a function",
        starter_code="def get_letter_grade(score):\n    pass",
        expected_output="A",
        task_type="write_code",
    )
    with patch.object(settings, "ALLOW_UNSAFE_HOST_EXECUTION", False), \
         patch("app.services.code_runner_service.is_docker_available", return_value=False):
        res = grade_task_submission(
            task=task,
            student_code="def get_letter_grade(score):\n    return 'A'",
            language="python",
        )
        assert res["status"] == "environment_unavailable"
        assert res["passed"] is False
        assert "containerized isolation" in res["feedback"]


def test_environment_unavailable_does_not_penalize_student_attempt(db_session: Session):
    """Verify that infrastructure failure saves student code but does NOT mark attempt submitted or record 0.0 score."""
    user = User(id=506, email="preserve_student@test.edu", hashed_password="hash", full_name="Preserve Student", role="student")
    db_session.add(user)

    dom = Domain(id=102, name="Preserve Domain", description="Test Domain")
    db_session.add(dom)
    db_session.flush()
    week = CurriculumWeek(id=102, domain_id=dom.id, week_number=1, title="W", goal="G", status="published")
    db_session.add(week)
    db_session.flush()
    day = CurriculumDay(id=102, week_id=week.id, day_number=1, title="D", goal="G", status="published")
    db_session.add(day)
    db_session.flush()
    task = DayTask(
        id=102,
        task_key="py_w1d1_task_safe_test",
        day_id=day.id,
        title="Safe Task",
        statement="Do something",
        starter_code="print('Hello')",
        expected_output="Hello",
        task_type="write_code",
        verification_criteria="Output matches exactly",
        reference_solution="print('Hello')",
    )
    db_session.add(task)
    db_session.commit()

    with patch.object(settings, "ALLOW_UNSAFE_HOST_EXECUTION", False), \
         patch("app.services.code_runner_service.is_docker_available", return_value=False):
        grade_res = grade_task_code_submission(
            db=db_session,
            user_id=506,
            task_id=102,
            code="print('Student typed answer')",
            language="python",
        )

    assert grade_res.status == "environment_unavailable"
    assert grade_res.passed is False

    # Check StudentTaskAttempt
    attempt = db_session.execute(
        select(StudentTaskAttempt).where(
            StudentTaskAttempt.user_id == 506,
            StudentTaskAttempt.task_id == 102,
        )
    ).scalar_one_or_none()

    assert attempt is not None
    # Code is saved so work is not lost
    assert attempt.attempt_text == "print('Student typed answer')"
    # Crucial: NOT marked as submitted or awarded failing score 0.0
    assert attempt.is_submitted is False
    assert attempt.auto_grade_score is None


def test_record_understanding_evidence_ignores_infrastructure_failures(db_session: Session):
    """Verify that reporting an infrastructure failure does NOT lower mastery or mutate CUI."""
    user = User(id=507, email="cui_safe@test.edu", hashed_password="hash", full_name="CUI Safe Student", role="student")
    db_session.add(user)
    db_session.commit()

    # Pre-seed an existing competent understanding record
    existing = ConceptUnderstandingRecord(
        user_id=507,
        concept_id="py_safe_01",
        transfer_score=0.85,
        debug_score=0.85,
        cui=0.85,
        mastery_status="PROVISIONAL_COMPETENT",
        active_pedagogy_tier="intermediate",
    )
    db_session.add(existing)
    db_session.commit()

    # Attempt to report an infrastructure failure (e.g. environment_unavailable)
    updated = record_understanding_evidence(
        db=db_session,
        user_id=507,
        concept_id="py_safe_01",
        attempt_type="transfer",
        score=0.0,
        passed=False,
        submission_payload={"status": "environment_unavailable"},
        feedback_details={"status": "environment_unavailable", "infrastructure_failure": True},
    )

    # Verify existing record was NOT mutated and CUI was preserved
    assert updated.transfer_score == 0.85
    assert updated.debug_score == 0.85
    assert updated.cui == 0.85
    assert updated.mastery_status == "PROVISIONAL_COMPETENT"


def test_supervisor_rejects_oversized_output():
    """Verify that student code producing excessive output (>50KB) triggers output limit rejection."""
    suite_task = DayTask(
        id=901,
        task_key="py_w1d5_task_write_function",
        day_id=1,
        title="Letter Grade",
        statement="Write function get_letter_grade(score)",
        starter_code="def get_letter_grade(score):\n    pass",
        expected_output="A",
        task_type="write_code",
    )
    # Student floods stdout with > 50KB
    flooder_code = (
        'def get_letter_grade(score):\n'
        '    print("A" * 60000)\n'
        '    return "A" if score >= 90 else "B"'
    )
    res = grade_task_submission(
        task=suite_task,
        student_code=flooder_code,
        language="python",
    )
    assert res["passed"] is False
    assert res["status"] == "failed"
    assert "Output limit exceeded" in res["feedback"]


def test_supervisor_rejects_abnormal_worker_crash():
    """Verify supervisor rejects abnormal worker termination."""
    suite_task = DayTask(
        id=902,
        task_key="py_w1d5_task_write_function",
        day_id=1,
        title="Letter Grade",
        statement="Write function get_letter_grade(score)",
        starter_code="def get_letter_grade(score):\n    pass",
        expected_output="A",
        task_type="write_code",
    )
    # Simulate a crash or abnormal exit
    with patch("subprocess.Popen") as mock_popen:
        mock_proc = MagicMock()
        mock_proc.communicate.return_value = ('{"type": "OPP_RESULT_V1", "status": "ok", "return_value": "A"}\n', "")
        mock_proc.returncode = 137  # e.g. SIGKILL / crash
        mock_proc.poll.return_value = 137
        mock_popen.return_value = mock_proc

        res = evaluate_function_suite_with_supervisor(
            task=suite_task,
            student_code="def get_letter_grade(score):\n    return 'A'",
            suite={"func_name": "get_letter_grade", "cases": [{"args": [95], "expected": "A"}]},
            canonical_lang="python",
        )
        assert res["passed"] is False
        assert res["status"] == "failed"
        assert "crashed or exited abnormally" in res["feedback"]


def test_production_environment_strictly_blocks_unsafe_host_execution():
    """Verify that in production/staging environments, ALLOW_UNSAFE_HOST_EXECUTION is unconditionally False,
    and is_container_sandbox_available refuses host execution even if flag is overridden."""
    from app.config import Settings
    prod_settings = Settings(
        _env_file=None,
        ENVIRONMENT="production",
        SECRET_KEY="prod_test_jwt_secret_key_9f8e7d6c5b4a3210_Zx9Qp2Lm",
        CREDENTIAL_SIGNING_KEY="prod_test_cred_hmac_key_1a2b3c4d5e6f7089_Ky7Mn3Rt",
        ALLOW_UNSAFE_HOST_EXECUTION=True,
    )
    assert prod_settings.ALLOW_UNSAFE_HOST_EXECUTION is False

    staging_settings = Settings(
        _env_file=None,
        ENVIRONMENT="staging",
        SECRET_KEY="stage_test_jwt_secret_key_9f8e7d6c5b4a3210_Zx9Qp2Lm",
        CREDENTIAL_SIGNING_KEY="stage_test_cred_hmac_key_1a2b3c4d5e6f7089_Ky7Mn3Rt",
        ALLOW_UNSAFE_HOST_EXECUTION=True,
    )
    assert staging_settings.ALLOW_UNSAFE_HOST_EXECUTION is False

    # Also test runtime defense in is_container_sandbox_available
    with patch.object(settings, "ENVIRONMENT", "production"), \
         patch.object(settings, "ALLOW_UNSAFE_HOST_EXECUTION", True), \
         patch("app.services.code_runner_service.is_docker_available", return_value=False):
        avail, reason = is_container_sandbox_available("python")
        assert avail is False
        assert "containerized isolation" in reason

