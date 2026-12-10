"""Multi-Language Sandbox Execution Engine Tests.

Validates:
1. Python runner: normal execution, timeout, syntax error, AST security checks, secret scrubbing.
2. JavaScript (Node.js) runner: normal execution, timeout, syntax error, module security checks, secret scrubbing, V8 string eval restriction.
3. SQL (SQLite) runner: queries, table creation, joins, indexes, syntax errors, timeout (recursive CTE), ATTACH/PRAGMA security restrictions.
4. Auto-Grader: multi-language evaluation, JSON structural comparison (key order agnostic), tabular SQL row matching.
5. Environment & Docker fallback: secret purges, Docker detection, unsupported language rejection.
6. API Endpoints: /tasks/{id}/run and /tasks/{id}/grade across languages.
"""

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
    normalize_language,
    is_docker_available,
    get_sanitized_env,
)
from app.services.auto_grader_service import (
    grade_task_submission,
    check_output_match,
    normalize_output,
)


# ============================================================================
# TEST FIXTURES & HELPERS
# ============================================================================

def create_auth_headers(db: Session, email: str = "multilang_student@example.com") -> tuple[User, dict[str, str]]:
    """Helper to provision a test student and return User model and Authorization headers."""
    user = User(
        email=email,
        full_name="MultiLang Student",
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
        target_role="Fullstack Developer",
        duration_months=3,
        onboarding_completed=True,
    )
    db.add(profile)
    db.commit()
    db.refresh(user)

    token = create_access_token(str(user.id))
    return user, {"Authorization": f"Bearer {token}"}


def create_task_fixture(
    db: Session,
    task_key: str,
    title: str,
    starter_code: str,
    expected_output: str,
) -> DayTask:
    """Helper to provision a curriculum task for auto-grader testing."""
    domain = db.execute(select(Domain).where(Domain.name == "Python Developer")).scalar_one_or_none()
    if not domain:
        domain = Domain(name="Python Developer", description="Python track")
        db.add(domain)
        db.flush()

    week = db.execute(
        select(CurriculumWeek).where(
            CurriculumWeek.domain_id == domain.id,
            CurriculumWeek.week_number == 98,
        )
    ).scalar_one_or_none()
    if not week:
        week = CurriculumWeek(
            domain_id=domain.id,
            week_number=98,
            title="Multi-Language Test Week",
            goal="Testing sandbox engine",
            status="published",
        )
        db.add(week)
        db.flush()

    day = db.execute(
        select(CurriculumDay).where(
            CurriculumDay.week_id == week.id,
            CurriculumDay.day_number == 1,
        )
    ).scalar_one_or_none()
    if not day:
        day = CurriculumDay(
            week_id=week.id,
            day_number=1,
            title="Multi-Language Test Day",
            goal="Test day",
            estimated_minutes=120,
            prepare_items=[],
            recap_questions=[],
            status="published",
        )
        db.add(day)
        db.flush()

    task = DayTask(
        day_id=day.id,
        task_key=task_key,
        task_type="write_code",
        title=title,
        statement=f"Implement solution for {title}",
        requires_concepts=[],
        verification_criteria=f"Output matching: {expected_output}",
        reference_solution=starter_code,
        starter_code=starter_code,
        expected_output=expected_output,
        order_index=1,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


# ============================================================================
# 1. ENVIRONMENT & DOCKER ENGINE TESTS
# ============================================================================

def test_docker_detection_and_fallback():
    """Validates that Docker detection runs without error and returns boolean."""
    avail = is_docker_available()
    assert isinstance(avail, bool)


def test_language_normalization():
    """Validates that language aliases map to canonical identifiers."""
    assert normalize_language("Python") == "python"
    assert normalize_language("py") == "python"
    assert normalize_language("python3") == "python"
    assert normalize_language("javascript") == "javascript"
    assert normalize_language("js") == "javascript"
    assert normalize_language("nodejs") == "javascript"
    assert normalize_language("node") == "javascript"
    assert normalize_language("sql") == "sql"
    assert normalize_language("sqlite") == "sql"
    assert normalize_language("sqlite3") == "sql"


def test_unsupported_language_rejection():
    """Validates that unsupported languages are rejected with clear error."""
    is_safe, error = validate_code_safety("puts 'hello'", language="ruby")
    assert is_safe is False
    assert "Unsupported language" in error

    res = run_sandboxed_code("puts 'hello'", language="ruby")
    assert res["status"] == "security_violation"
    assert "Unsupported language" in res["stderr"]


def test_environment_sanitization_purges_secrets():
    """Validates that sanitized env contains no application keys or database secrets."""
    sanitized = get_sanitized_env()
    for key in sanitized.keys():
        key_upper = key.upper()
        assert "SECRET" not in key_upper
        assert "KEY" not in key_upper
        assert "DATABASE" not in key_upper
        assert "GEMINI" not in key_upper
        assert "TOKEN" not in key_upper
        assert "PASSWORD" not in key_upper
        assert "API" not in key_upper


# ============================================================================
# 2. PYTHON SANDBOX TESTS
# ============================================================================

def test_python_normal_execution():
    """Validates standard Python code execution."""
    code = "vals = [10, 20, 30]\nprint('Total:', sum(vals))"
    res = run_sandboxed_code(code, language="python")

    assert res["status"] == "success"
    assert res["exit_code"] == 0
    assert "Total: 60" in res["stdout"]
    assert res["stderr"] == ""
    assert res["execution_time_ms"] > 0


def test_python_timeout():
    """Validates Python timeout killing infinite loops."""
    code = "while True:\n    pass"
    res = run_sandboxed_code(code, language="python", timeout_seconds=0.5)

    assert res["status"] == "timeout"
    assert res["exit_code"] == 124
    assert "Time Limit Exceeded" in (res["error_detail"] or "")


def test_python_runtime_error():
    """Validates Python syntax and runtime error handling."""
    code = "def bad():\n    return 1 / 0\nbad()"
    res = run_sandboxed_code(code, language="python")

    assert res["status"] == "error"
    assert res["exit_code"] != 0
    assert "ZeroDivisionError" in res["stderr"]


def test_python_secret_isolation():
    """Validates that Python code inside sandbox cannot read host secrets."""
    code = """
import os
secret = os.environ.get('SECRET_KEY')
db = os.environ.get('DATABASE_URL')
gemini = os.environ.get('GEMINI_API_KEY')
print(f"SECRET:{secret}, DB:{db}, GEMINI:{gemini}")
"""
    # Note: 'import os' is blocked by AST safety
    is_safe, err = validate_code_safety(code, language="python")
    assert is_safe is False
    assert "os" in err


# ============================================================================
# 3. JAVASCRIPT / NODE.JS SANDBOX TESTS
# ============================================================================

def test_javascript_normal_execution():
    """Validates standard JavaScript/Node.js code execution."""
    code = """
const items = [1, 2, 3, 4];
const doubled = items.map(n => n * 2);
console.log('Result:', doubled.join(', '));
"""
    res = run_sandboxed_code(code, language="javascript")

    assert res["status"] == "success"
    assert res["exit_code"] == 0
    assert "Result: 2, 4, 6, 8" in res["stdout"]
    assert res["stderr"] == ""
    assert res["execution_time_ms"] > 0


def test_javascript_timeout():
    """Validates JavaScript timeout killing infinite loops."""
    code = "while (true) {}"
    res = run_sandboxed_code(code, language="javascript", timeout_seconds=0.5)

    assert res["status"] == "timeout"
    assert res["exit_code"] == 124
    assert "Time Limit Exceeded" in (res["error_detail"] or "")


def test_javascript_syntax_error():
    """Validates JavaScript syntax error handling."""
    code = "const invalid = ;"
    res = run_sandboxed_code(code, language="javascript")

    assert res["status"] == "error"
    assert res["exit_code"] != 0
    assert "SyntaxError" in res["stderr"]


def test_javascript_security_module_rejection():
    """Validates that dangerous Node modules (child_process, fs, net, http) are rejected."""
    bad_codes = [
        "const cp = require('child_process'); cp.execSync('dir');",
        "const fs = require('fs'); fs.readFileSync('.env');",
        "const net = require('net');",
        "import fs from 'fs';",
        "process.exit(1);",
    ]

    for bad in bad_codes:
        is_safe, error = validate_code_safety(bad, language="javascript")
        assert is_safe is False, f"Expected security violation for: {bad}"
        assert error is not None
        assert "Security Violation" in error

        run_res = run_sandboxed_code(bad, language="javascript")
        assert run_res["status"] == "security_violation"
        assert run_res["exit_code"] == 1


def test_javascript_secret_isolation():
    """Validates that JavaScript code inside sandbox cannot read host secrets."""
    code = """
console.log('SECRET_KEY:', process.env.SECRET_KEY || 'NONE');
console.log('DATABASE_URL:', process.env.DATABASE_URL || 'NONE');
console.log('GEMINI_API_KEY:', process.env.GEMINI_API_KEY || 'NONE');
"""
    res = run_sandboxed_code(code, language="javascript")
    assert res["status"] == "success"
    assert "SECRET_KEY: NONE" in res["stdout"]
    assert "DATABASE_URL: NONE" in res["stdout"]
    assert "GEMINI_API_KEY: NONE" in res["stdout"]


# ============================================================================
# 4. SQL (SQLITE) SANDBOX TESTS
# ============================================================================

def test_sql_bootstrap_query():
    """Validates querying the pre-seeded educational schema (customers)."""
    sql = "SELECT id, full_name, email FROM customers WHERE is_active = 1 LIMIT 3;"
    res = run_sandboxed_code(sql, language="sql")

    assert res["status"] == "success"
    assert res["exit_code"] == 0
    assert "id | full_name | email" in res["stdout"]
    assert "Alice Smith" in res["stdout"]
    assert "Bob Jones" in res["stdout"]
    assert "(3 rows returned)" in res["stdout"]


def test_sql_custom_table_and_join():
    """Validates creating custom tables, inserting records, and performing joins."""
    sql = """
CREATE TABLE departments (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE employees (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    dept_id INTEGER,
    salary REAL
);

INSERT INTO departments VALUES (1, 'Engineering'), (2, 'Design');
INSERT INTO employees VALUES (10, 'Carol', 1, 95000), (11, 'Dan', 2, 80000);

SELECT e.name, d.name AS dept, e.salary
FROM employees e
JOIN departments d ON e.dept_id = d.id
WHERE e.salary > 85000;
"""
    res = run_sandboxed_code(sql, language="sql")

    assert res["status"] == "success"
    assert res["exit_code"] == 0
    assert "name | dept | salary" in res["stdout"]
    assert "Carol | Engineering | 95000" in res["stdout"]
    assert "(1 rows returned)" in res["stdout"]


def test_sql_create_index():
    """Validates that CREATE INDEX statements execute cleanly and produce expected feedback."""
    sql = "CREATE INDEX idx_orders_customer ON orders (customer_id);"
    res = run_sandboxed_code(sql, language="sql")

    assert res["status"] == "success"
    assert res["exit_code"] == 0
    assert "CREATE INDEX" in res["stdout"]


def test_sql_syntax_error():
    """Validates SQL syntax error handling."""
    sql = "SELEC * FORM customers;"
    res = run_sandboxed_code(sql, language="sql")

    assert res["status"] == "error"
    assert res["exit_code"] == 1
    assert "syntax error" in res["stderr"].lower()


def test_sql_security_attach_and_pragma_rejection():
    """Validates that ATTACH DATABASE and PRAGMA statements are blocked."""
    bad_sqls = [
        "ATTACH DATABASE 'host_production.db' AS prod;",
        "ATTACH 'secret.db' AS sec;",
        "DETACH DATABASE prod;",
        "PRAGMA database_list;",
        "PRAGMA table_info(customers);",
    ]

    for bad in bad_sqls:
        is_safe, error = validate_code_safety(bad, language="sql")
        assert is_safe is False, f"Expected security violation for: {bad}"
        assert "Security Violation" in error

        run_res = run_sandboxed_code(bad, language="sql")
        assert run_res["status"] == "security_violation"
        assert run_res["exit_code"] == 1


def test_sql_timeout_recursive_cte():
    """Validates that infinite recursive queries are terminated by progress handler."""
    sql = """
WITH RECURSIVE infinite_loop(n) AS (
    SELECT 1
    UNION ALL
    SELECT n + 1 FROM infinite_loop
)
SELECT * FROM infinite_loop;
"""
    res = run_sandboxed_code(sql, language="sql", timeout_seconds=0.5)

    assert res["status"] == "timeout"
    assert res["exit_code"] == 124
    assert "Time Limit Exceeded" in (res["error_detail"] or "")


# ============================================================================
# 5. AUTO-GRADER MULTI-LANGUAGE EVALUATION TESTS
# ============================================================================

def test_auto_grader_python(db_session: Session):
    """Validates auto-grader for Python code."""
    task = create_task_fixture(
        db_session,
        task_key="test_ag_py",
        title="Python Task",
        starter_code="print('Hello Python')",
        expected_output="Hello Python",
    )

    grade = grade_task_submission(task, "print('Hello Python')", language="python")
    assert grade["passed"] is True
    assert grade["score"] == 100.0


def test_auto_grader_javascript_json_comparison(db_session: Session):
    """Validates that JSON outputs in JavaScript are compared structurally (key-order agnostic)."""
    task = create_task_fixture(
        db_session,
        task_key="test_ag_js_json",
        title="JavaScript JSON Task",
        starter_code="console.log(JSON.stringify({ a: 1, b: 2 }));",
        expected_output='{"b": 2, "a": 1}',  # Reversed key order
    )

    code = "console.log(JSON.stringify({ a: 1, b: 2 }));"
    grade = grade_task_submission(task, code, language="javascript")

    assert grade["passed"] is True
    assert grade["score"] == 100.0
    assert "Structured JSON output matches" in grade["feedback"]


def test_auto_grader_sql_matching_rows_and_summary(db_session: Session):
    """Validates that SQL queries match against expected rows and summary counts."""
    # 1. Matching row count summary
    task1 = create_task_fixture(
        db_session,
        task_key="test_ag_sql_count",
        title="SQL Row Count Task",
        starter_code="SELECT id, email FROM customers WHERE is_active = 1 LIMIT 5;",
        expected_output="5 rows returned",
    )

    code1 = "SELECT id, email FROM customers WHERE is_active = 1 LIMIT 5;"
    grade1 = grade_task_submission(task1, code1, language="sql")
    assert grade1["passed"] is True
    assert grade1["score"] == 100.0

    # 2. Matching specific rows
    task2 = create_task_fixture(
        db_session,
        task_key="test_ag_sql_rows",
        title="SQL Row Matching Task",
        starter_code="SELECT full_name FROM customers WHERE id = 1;",
        expected_output="Alice Smith",
    )

    code2 = "SELECT full_name FROM customers WHERE id = 1;"
    grade2 = grade_task_submission(task2, code2, language="sql")
    assert grade2["passed"] is True
    assert grade2["score"] == 100.0


# ============================================================================
# 6. API ENDPOINTS INTEGRATION TESTS
# ============================================================================

def test_api_task_run_javascript(client: TestClient, db_session: Session):
    """Validates POST /curriculum/tasks/{task_id}/run with language='javascript'."""
    user, headers = create_auth_headers(db_session, email="js_api_student@example.com")
    task = create_task_fixture(
        db_session,
        task_key="api_js_run",
        title="API JS Run Task",
        starter_code="console.log('API JS Running')",
        expected_output="API JS Running",
    )

    res = client.post(
        f"/curriculum/tasks/{task.id}/run",
        json={"code": "console.log('API JS OK: ' + (5 + 5));", "language": "javascript"},
        headers=headers,
    )
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "success"
    assert "API JS OK: 10" in data["stdout"]
    assert data["exit_code"] == 0


def test_api_task_grade_javascript(client: TestClient, db_session: Session):
    """Validates POST /curriculum/tasks/{task_id}/grade with language='javascript'."""
    user, headers = create_auth_headers(db_session, email="js_grade_student@example.com")
    task = create_task_fixture(
        db_session,
        task_key="api_js_grade",
        title="API JS Grade Task",
        starter_code="console.log('Target JS Output');",
        expected_output="Target JS Output",
    )

    # 1. Incorrect solution
    res_fail = client.post(
        f"/curriculum/tasks/{task.id}/grade",
        json={"code": "console.log('Wrong Output');", "language": "javascript"},
        headers=headers,
    )
    assert res_fail.status_code == 200
    assert res_fail.json()["passed"] is False

    # 2. Correct solution
    res_pass = client.post(
        f"/curriculum/tasks/{task.id}/grade",
        json={"code": "console.log('Target JS Output');", "language": "javascript"},
        headers=headers,
    )
    assert res_pass.status_code == 200
    data_pass = res_pass.json()
    assert data_pass["passed"] is True
    assert data_pass["score"] == 100.0


def test_api_task_run_sql(client: TestClient, db_session: Session):
    """Validates POST /curriculum/tasks/{task_id}/run with language='sql'."""
    user, headers = create_auth_headers(db_session, email="sql_api_student@example.com")
    task = create_task_fixture(
        db_session,
        task_key="api_sql_run",
        title="API SQL Run Task",
        starter_code="SELECT * FROM customers;",
        expected_output="Alice Smith",
    )

    res = client.post(
        f"/curriculum/tasks/{task.id}/run",
        json={"code": "SELECT full_name FROM customers WHERE id = 1;", "language": "sql"},
        headers=headers,
    )
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "success"
    assert "Alice Smith" in data["stdout"]


def test_api_task_grade_sql(client: TestClient, db_session: Session):
    """Validates POST /curriculum/tasks/{task_id}/grade with language='sql'."""
    user, headers = create_auth_headers(db_session, email="sql_grade_student@example.com")
    task = create_task_fixture(
        db_session,
        task_key="api_sql_grade",
        title="API SQL Grade Task",
        starter_code="SELECT full_name FROM customers WHERE id = 2;",
        expected_output="Bob Jones",
    )

    res = client.post(
        f"/curriculum/tasks/{task.id}/grade",
        json={"code": "SELECT full_name FROM customers WHERE id = 2;", "language": "sql"},
        headers=headers,
    )
    assert res.status_code == 200
    data = res.json()
    assert data["passed"] is True
    assert data["score"] == 100.0
