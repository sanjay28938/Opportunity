"""Security Batch 7 (SEC-012): CSV Formula Injection Regression Tests.

Covers:
1. Direct formula triggers (=, +, -, @, tab, CR, LF) and obfuscated leading whitespace/control chars.
2. Embedded quotes, commas, and CR/LF delimiter round-tripping through csv.reader.
3. Preservation of normal names, emails, URLs, dates, IDs, and ordinary negative numbers.
4. Full HTTP tests on /college-admin/export/students.csv and /admin/export/all-colleges.csv
   including column/row integrity, non-mutation of stored DB values, and cross-tenant isolation.
"""

import csv
import io
import pytest

from app.models.college import College
from app.models.profile import Profile
from app.models.user import User
from app.services import auth_service
from app.services.csv_utils import sanitize_csv_cell, write_sanitized_csv


def _create_user(
    db_session,
    *,
    email: str,
    full_name: str,
    role: str,
    college_id: int | None = None,
) -> tuple[User, dict[str, str]]:
    user = User(
        email=email,
        hashed_password=auth_service.hash_password("SecurePass123!"),
        full_name=full_name,
        role=role,
        college_id=college_id,
        consent_given=True,
        must_change_password=False,
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    token = auth_service.create_access_token(subject=user.id)
    return user, {"Authorization": f"Bearer {token}"}


# ============================================================================
# 1. UNIT TESTS: FORMULA SANITIZER & CSV ROUND-TRIPPING
# ============================================================================


@pytest.mark.parametrize(
    "payload",
    [
        "=CMD|' /C calc'!A0",
        "=HYPERLINK(\"http://evil.example\",\"Click\")",
        "+SUM(1,1)",
        "+cmd|'/C calc'!A0",
        "-2+3+cmd|' /C calc'!A0",
        "-SUM(A1:A5)",
        "@SUM(1+1)*cmd|' /C calc'!A0",
        "\t=1+1",
        "\r=1+1",
        "\n+1+1",
        "\r\n-1+1",
        "   =HYPERLINK(\"http://evil.example\",\"Click\")",
        " \t @SUM(1,2)",
        "\x0b=1+1",
        "\ufeff=1+1",
    ],
)
def test_sanitize_csv_cell_escapes_formula_and_obfuscated_triggers(payload: str):
    sanitized = sanitize_csv_cell(payload)
    assert isinstance(sanitized, str)
    assert sanitized == "'" + payload


@pytest.mark.parametrize(
    "safe_val",
    [
        42,
        0,
        -42,
        -3.14,
        "-42",
        "-3.14",
        "2026-12-09 12:30",
        "Priya Sharma",
        "priya@college.edu",
        "https://opportunity.ai/portfolio",
        "",
        "'=1+1",  # Already prefixed with leading apostrophe
    ],
)
def test_sanitize_csv_cell_preserves_normal_values_and_negative_numbers(safe_val):
    assert sanitize_csv_cell(safe_val) == safe_val


def test_write_sanitized_csv_handles_quotes_commas_and_newlines_cleanly():
    headers = ["ID", "Name", "Notes", "Score"]
    rows = [
        [1, 'Alice, "The Coder"', "Line 1\r\n=CMD()", -15.5],
        [2, "=SUM(1,1)", "Normal note, with comma", 95.0],
    ]
    csv_text = write_sanitized_csv(headers, rows)
    parsed = list(csv.reader(io.StringIO(csv_text)))

    assert len(parsed) == 3
    assert parsed[0] == headers
    assert parsed[1] == ["1", 'Alice, "The Coder"', "Line 1\r\n=CMD()", "-15.5"]
    assert parsed[2] == ["2", "'=SUM(1,1)", "Normal note, with comma", "95.0"]


# ============================================================================
# 2. HTTP TESTS: BOTH EXPORT ENDPOINTS, DB INTEGRITY & TENANT ISOLATION
# ============================================================================


def test_csv_export_endpoints_sanitize_formulas_preserve_db_and_enforce_isolation(client, db_session):
    c1 = db_session.query(College).filter(College.id == 1).first()
    assert c1 is not None

    c2 = College(
        name="+Zenith=College",
        city="@EvilCity",
        college_code="ZENITH-02",
        status="active",
    )
    db_session.add(c2)
    db_session.commit()
    db_session.refresh(c2)

    _, ca1_headers = _create_user(
        db_session, email="ca1_sec012@c1.edu", full_name="CA One", role="college_admin", college_id=c1.id
    )
    _, ha_headers = _create_user(
        db_session, email="ha_sec012@opp.ai", full_name="Head Admin", role="head_admin", college_id=None
    )

    s1_raw_name = '=HYPERLINK("http://evil.example","Malicious Student")'
    s1_raw_course = "\t+SUM(1,2)"
    s1_raw_role = '   -1+cmd|"/C calc"!A0'
    s1, s1_headers = _create_user(
        db_session, email="s1_sec012@c1.edu", full_name=s1_raw_name, role="student", college_id=c1.id
    )
    db_session.add(
        Profile(
            user_id=s1.id,
            college_name=c1.name,
            course=s1_raw_course,
            year_of_study=2,
            skills=["Python"],
            interests=["Backend"],
            target_role=s1_raw_role,
            domain_id=2,
            duration_months=6,
            hours_per_week=15,
            onboarding_completed=True,
        )
    )

    s2_raw_name = '@SUM(1,1)*cmd|"/C calc"!A0'
    s2, _ = _create_user(
        db_session, email="s2_sec012@c2.edu", full_name=s2_raw_name, role="student", college_id=c2.id
    )
    db_session.add(
        Profile(
            user_id=s2.id,
            college_name=c2.name,
            course='BCA, "Hons"\r\nTrack',
            year_of_study=3,
            skills=["Java"],
            interests=["APIs"],
            target_role="Java Developer",
            domain_id=1,
            duration_months=6,
            hours_per_week=12,
            onboarding_completed=True,
        )
    )
    db_session.commit()

    # Student blocked from both CSV exports
    assert client.get("/college-admin/export/students.csv", headers=s1_headers).status_code == 403
    assert client.get("/admin/export/all-colleges.csv", headers=s1_headers).status_code == 403

    # College 1 Admin blocked from cross-college export
    assert client.get("/admin/export/all-colleges.csv", headers=ca1_headers).status_code == 403

    # 1. College Admin export (/college-admin/export/students.csv)
    res_c1 = client.get("/college-admin/export/students.csv", headers=ca1_headers)
    assert res_c1.status_code == 200
    assert "text/csv" in res_c1.headers["content-type"]

    c1_rows = list(csv.reader(io.StringIO(res_c1.text)))
    assert len(c1_rows) >= 2
    assert len(c1_rows[0]) == 16
    assert all(len(r) == 16 for r in c1_rows)

    s1_row = next((r for r in c1_rows[1:] if r[2] == "s1_sec012@c1.edu"), None)
    assert s1_row is not None
    assert s1_row[1] == "'" + s1_raw_name
    assert s1_row[3] == "'" + s1_raw_course
    assert s1_row[5] == "'" + s1_raw_role
    # Strict college isolation: College 2 student must not appear
    assert not any(r[2] == "s2_sec012@c2.edu" for r in c1_rows[1:])

    # 2. Head Admin export (/admin/export/all-colleges.csv)
    res_all = client.get("/admin/export/all-colleges.csv", headers=ha_headers)
    assert res_all.status_code == 200
    assert "text/csv" in res_all.headers["content-type"]

    all_rows = list(csv.reader(io.StringIO(res_all.text)))
    assert len(all_rows) >= 3
    assert len(all_rows[0]) == 19
    assert all(len(r) == 19 for r in all_rows)

    all_s1_row = next((r for r in all_rows[1:] if r[5] == "s1_sec012@c1.edu"), None)
    all_s2_row = next((r for r in all_rows[1:] if r[5] == "s2_sec012@c2.edu"), None)
    assert all_s1_row is not None
    assert all_s2_row is not None
    assert all_s1_row[4] == "'" + s1_raw_name
    assert all_s2_row[0] == "'+" + "Zenith=College"
    assert all_s2_row[2] == "'@" + "EvilCity"
    assert all_s2_row[4] == "'" + s2_raw_name
    assert all_s2_row[6] == 'BCA, "Hons"\r\nTrack'

    # 3. Stored DB values were NOT mutated
    db_session.refresh(s1)
    db_session.refresh(s2)
    assert s1.full_name == s1_raw_name
    assert s2.full_name == s2_raw_name
