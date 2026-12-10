"""Curriculum Engine Phase 6 Tests: Sandboxed CodeRunner & Auto-Grader Infrastructure."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.domain import Domain
from app.models.user import User
from app.models.profile import Profile
from app.models.curriculum import (
    CurriculumWeek,
    CurriculumDay,
    DayTask,
    StudentTaskAttempt,
)
from app.services.auth_service import create_access_token, hash_password
from app.services.code_runner_service import (
    run_sandboxed_code,
    validate_code_safety,
)
from app.services.auto_grader_service import (
    grade_task_submission,
    normalize_output,
    generate_diff_feedback,
)


def create_auth_headers(db: Session, email: str = "phase6_student@example.com") -> tuple[User, dict[str, str]]:
    """Helper to provision a test student and return User model and Authorization headers."""
    user = User(
        email=email,
        full_name="Phase6 Student",
        hashed_password=hash_password("SecurePassword123!"),
        role="student",
        college_id=1,
        is_active=True,
        consent_given=True,
    )
    db.add(user)
    db.flush()

    domain = db.execute(select(Domain).where(Domain.name == "Python Developer")).scalar_one_or_none()
    domain_id = domain.id if domain else 2

    profile = Profile(
        user_id=user.id,
        college_name="Demo Institute of Technology",
        course="Computer Science",
        year_of_study=3,
        hours_per_week=20,
        domain_id=domain_id,
        target_role="Python Developer",
        duration_months=3,
        onboarding_completed=True,
    )
    db.add(profile)
    db.commit()
    db.refresh(user)

    token = create_access_token(str(user.id))
    return user, {"Authorization": f"Bearer {token}"}


def create_test_task(db: Session) -> DayTask:
    """Helper to provision a CurriculumWeek, CurriculumDay, and DayTask for testing."""
    domain = db.execute(select(Domain).where(Domain.name == "Python Developer")).scalar_one_or_none()
    if not domain:
        domain = Domain(name="Python Developer", description="Python track")
        db.add(domain)
        db.flush()

    week = CurriculumWeek(
        domain_id=domain.id,
        week_number=99,
        title="Test Week",
        goal="Testing runner",
        status="published",
    )
    db.add(week)
    db.flush()

    day = CurriculumDay(
        week_id=week.id,
        day_number=1,
        title="Test Day",
        goal="Test day",
        estimated_minutes=150,
        prepare_items=[],
        recap_questions=[],
        status="published",
    )
    db.add(day)
    db.flush()

    task = DayTask(
        day_id=day.id,
        task_key="py_test_task_square",
        task_type="write_code",
        title="Square Function Drill",
        statement="Write a script that computes 7 squared and prints 'Square: 49'.",
        requires_concepts=[],
        verification_criteria="Print 'Square: 49'.",
        reference_solution="print('Square: 49')",
        starter_code="# Print Square: 49",
        expected_output="Square: 49",
        order_index=1,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


# ============================================================================
# 1. SANDBOX CODE RUNNER UNIT TESTS
# ============================================================================

def test_code_runner_clean_execution():
    """Validates that standard Python code executes cleanly with stdout and exit code 0."""
    code = "numbers = [1, 2, 3, 4]\nprint('Sum:', sum(numbers))"
    res = run_sandboxed_code(code, language="python")

    assert res["status"] == "success"
    assert res["exit_code"] == 0
    assert "Sum: 10" in res["stdout"]
    assert res["stderr"] == ""
    assert res["execution_time_ms"] > 0.0
    assert res["error_detail"] is None


def test_code_runner_timeout_infinite_loop():
    """Validates that infinite loops are hard-terminated by the timeout killer."""
    code = "while True:\n    pass"
    res = run_sandboxed_code(code, language="python", timeout_seconds=0.5)

    assert res["status"] == "timeout"
    assert res["exit_code"] == 124
    assert "Time Limit Exceeded" in (res["error_detail"] or "")


def test_code_runner_runtime_error_and_traceback():
    """Validates that runtime exceptions produce status='error' with captured traceback."""
    code = "data = {'name': 'Alice'}\nprint(data['age'])"
    res = run_sandboxed_code(code, language="python")

    assert res["status"] == "error"
    assert res["exit_code"] != 0
    assert "KeyError" in res["stderr"]
    assert "KeyError: 'age'" in (res["error_detail"] or "")


def test_code_runner_ast_security_analysis():
    """Validates that AST security rules reject dangerous system calls and modules."""
    # 1. Direct dangerous imports
    bad_codes = [
        "import os\nos.system('dir')",
        "import subprocess\nsubprocess.run(['ls'])",
        "import socket\ns = socket.socket()",
        "import pty",
        "import ctypes",
        "import shutil\nshutil.rmtree('/')",
        "from os import path, system",
        "from subprocess import Popen",
        "eval('2 + 2')",
        "exec('print(1)')",
        "__import__('os')",
    ]

    for bad in bad_codes:
        is_safe, error = validate_code_safety(bad, language="python")
        assert is_safe is False, f"Expected security violation for: {bad}"
        assert error is not None
        assert "Security Violation" in error

        # Ensure run_sandboxed_code blocks it immediately
        run_res = run_sandboxed_code(bad, language="python")
        assert run_res["status"] == "security_violation"
        assert run_res["exit_code"] == 1

    # 2. Allowed standard library modules
    safe_codes = [
        "import json\nx = json.dumps({'a': 1})\nprint(x)",
        "import csv, io\nprint('CSV ready')",
        "import math\nprint(math.sqrt(16))",
        "import functools\nprint('Functools ready')",
        "from abc import ABC, abstractmethod\nprint('ABC ready')",
        "import datetime\nprint(datetime.date.today())",
    ]

    for safe in safe_codes:
        is_safe, error = validate_code_safety(safe, language="python")
        assert is_safe is True, f"Legitimate code was falsely rejected: {safe} ({error})"


# ============================================================================
# 2. AUTO-GRADER UNIT TESTS
# ============================================================================

def test_auto_grader_matching_output():
    """Auto-grader awards 100% and passed=True when output matches expected_output."""
    task = DayTask(
        task_key="test_1",
        title="Test",
        statement="Print numbers",
        verification_criteria="Output 1, 2, 3",
        reference_solution="print('1\\n2\\n3')",
        expected_output="1\n2\n3",
    )

    student_code = "for i in [1, 2, 3]:\n    print(i)"
    grade = grade_task_submission(task, student_code)

    assert grade["status"] == "passed"
    assert grade["passed"] is True
    assert grade["score"] == 100.0
    assert "passed" in grade["feedback"].lower()


def test_auto_grader_mismatched_output_with_diff():
    """Auto-grader returns 0% score and diagnostic diff on mismatched output."""
    task = DayTask(
        task_key="test_2",
        title="Test",
        statement="Print numbers",
        verification_criteria="Output 1, 2, 3",
        reference_solution="print('1\\n2\\n3')",
        expected_output="1\n2\n3",
    )

    student_code = "print('1')\nprint('5')\nprint('3')"
    grade = grade_task_submission(task, student_code)

    assert grade["status"] == "failed"
    assert grade["passed"] is False
    assert grade["score"] == 0.0
    assert "Line 2 mismatch" in grade["feedback"]
    assert "Expected: \"2\"" in grade["feedback"]
    assert "Got:      \"5\"" in grade["feedback"]


def test_auto_grader_incomplete_output_feedback():
    """Auto-grader diagnoses incomplete output when student produces fewer lines."""
    task = DayTask(
        task_key="test_3",
        title="Test",
        statement="Print 3 lines",
        verification_criteria="Output 3 lines",
        reference_solution="print('A\\nB\\nC')",
        expected_output="A\nB\nC",
    )

    student_code = "print('A')"
    grade = grade_task_submission(task, student_code)

    assert grade["passed"] is False
    assert "incomplete" in grade["feedback"].lower()
    assert "missing 2 line(s)" in grade["feedback"]


# ============================================================================
# 3. END-TO-END API ENDPOINTS (/tasks/{id}/run and /tasks/{id}/grade)
# ============================================================================

def test_api_task_run_endpoint(client: TestClient, db_session: Session):
    """Verifies POST /curriculum/tasks/{task_id}/run executes code live in sandbox."""
    user, headers = create_auth_headers(db_session, email="runner_api@example.com")
    task = create_test_task(db_session)

    # 1. Run valid code
    res = client.post(
        f"/curriculum/tasks/{task.id}/run",
        json={"code": "val = 7 * 7\nprint(f'Square: {val}')", "language": "python"},
        headers=headers,
    )
    assert res.status_code == 200, f"Run code failed: {res.text}"
    data = res.json()
    assert data["status"] == "success"
    assert "Square: 49" in data["stdout"]
    assert data["exit_code"] == 0
    assert data["execution_time_ms"] > 0

    # 2. Run code with security violation
    res_bad = client.post(
        f"/curriculum/tasks/{task.id}/run",
        json={"code": "import subprocess\nsubprocess.run('ls')", "language": "python"},
        headers=headers,
    )
    assert res_bad.status_code == 200
    data_bad = res_bad.json()
    assert data_bad["status"] == "security_violation"
    assert "Security Violation" in data_bad["stderr"]


def test_api_task_grade_endpoint(client: TestClient, db_session: Session):
    """Verifies POST /curriculum/tasks/{task_id}/grade evaluates, grades, and records attempt."""
    user, headers = create_auth_headers(db_session, email="grader_api@example.com")
    task = create_test_task(db_session)

    # 1. Grade wrong code
    res_fail = client.post(
        f"/curriculum/tasks/{task.id}/grade",
        json={"code": "print('Square: 100')", "language": "python"},
        headers=headers,
    )
    assert res_fail.status_code == 200
    data_fail = res_fail.json()
    assert data_fail["status"] == "failed"
    assert data_fail["passed"] is False
    assert data_fail["score"] == 0.0
    assert data_fail["reference_solution"] is not None  # Unlocked since attempt is submitted

    # Verify attempt recorded in DB
    attempt_fail = db_session.execute(
        select(StudentTaskAttempt).where(
            StudentTaskAttempt.user_id == user.id,
            StudentTaskAttempt.task_id == task.id,
        )
    ).scalar_one_or_none()
    assert attempt_fail is not None
    assert attempt_fail.is_submitted is True
    assert attempt_fail.auto_grade_score == 0.0
    assert attempt_fail.self_check_passed is False

    # 2. Grade correct code
    res_pass = client.post(
        f"/curriculum/tasks/{task.id}/grade",
        json={"code": "val = 7 * 7\nprint(f'Square: {val}')", "language": "python"},
        headers=headers,
    )
    assert res_pass.status_code == 200
    data_pass = res_pass.json()
    assert data_pass["status"] == "passed"
    assert data_pass["passed"] is True
    assert data_pass["score"] == 100.0
    assert data_pass["reference_solution"] == task.reference_solution

    # Verify attempt updated in DB
    db_session.refresh(attempt_fail)
    assert attempt_fail.auto_grade_score == 100.0
    assert attempt_fail.self_check_passed is True
