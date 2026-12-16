"""Security Batch 9 (SEC-014): Throttling, Password Policy, Exception Mapping & Error Hygiene Tests.

Covers:
1. Persistent SQLite login throttling shared across processes (no raw in-memory-only _login_failures).
2. Dual-key (IP+email pair and per-IP) anti-brute-force + anti-DoS lockout protection + safe normalization.
3. Legitimate login recovery after the lockout window expires.
4. Account enumeration resistance (identical 401/429 responses & constant-time dummy hash verification).
5. Consistent >=8 / <=100 / weak-password policy across HR signup, student signup, and password change.
6. Global SecurityViolationException HTTP 403 mapping and zero raw internal str(e) exception leakage.
"""

import json
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace

from fastapi import APIRouter
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.config import BACKEND_DIR, settings
from app.database import Base, get_db
from app.main import app
from app.models.college import College
from app.models.domain import Domain
from app.models.project import ProjectMilestoneAttempt, ProjectTemplate, StudentProject
from app.models.user import User
from app.services import auth_service, rate_limit_service
from app.services.error_utils import safe_validation_detail
from app.services.portfolio_verification_service import CredentialVerificationException
from app.services.project_storage_service import SecurityViolationException


def _create_user(
    db_session,
    *,
    email: str,
    password: str = "StrongPass!2026",
    role: str = "student",
    college_id: int | None = 1,
    is_active: bool = True,
) -> User:
    user = User(
        email=email,
        hashed_password=auth_service.hash_password(password),
        full_name=f"{role.title()} Tester",
        role=role,
        college_id=college_id,
        consent_given=True,
        is_active=is_active,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


# ============================================================================
# A. PERSISTENT MULTI-WORKER LOGIN THROTTLING & ANTI-LOCKOUT
# ============================================================================


def test_login_throttling_and_safe_email_normalization(client, db_session):
    _create_user(db_session, email="throttle_target@example.com")

    # 5 failures across casing/whitespace variants map to same normalized pair key
    variants = [
        "throttle_target@example.com",
        "THROTTLE_TARGET@example.com",
        "  Throttle_Target@Example.COM ",
        "throttle_target@EXAMPLE.com",
        "throttle_target@example.com ",
    ]
    for email_variant in variants:
        res = client.post(
            "/auth/login",
            json={"email": email_variant, "password": "WrongPassword!9"},
        )
        assert res.status_code == 401
        assert res.json()["detail"] == "Invalid email or password"

    blocked = client.post(
        "/auth/login",
        json={"email": "throttle_target@example.com", "password": "StrongPass!2026"},
    )
    assert blocked.status_code == 429
    assert blocked.headers.get("retry-after") == str(rate_limit_service.LOGIN_LOCKOUT_SECONDS)
    assert "too many failed login attempts" in blocked.json()["detail"].lower()


def test_attacker_cannot_lock_out_legitimate_user_from_another_ip(client, db_session, monkeypatch):
    _create_user(db_session, email="victim_user@example.com")
    monkeypatch.setattr(settings, "TRUST_PROXY_HEADERS", True)
    monkeypatch.setattr(settings, "TRUSTED_PROXY_IPS", "testclient,127.0.0.1")

    attacker_headers = {"X-Forwarded-For": "198.51.100.10"}
    legit_headers = {"X-Forwarded-For": "203.0.113.55"}

    # Attacker exhausts 5 attempts from attacker IP
    for _ in range(5):
        res = client.post(
            "/auth/login",
            json={"email": "victim_user@example.com", "password": "WrongPassword!"},
            headers=attacker_headers,
        )
        assert res.status_code == 401

    attacker_blocked = client.post(
        "/auth/login",
        json={"email": "victim_user@example.com", "password": "StrongPass!2026"},
        headers=attacker_headers,
    )
    assert attacker_blocked.status_code == 429

    # Legitimate user from their own IP can still authenticate cleanly
    legit_ok = client.post(
        "/auth/login",
        json={"email": "victim_user@example.com", "password": "StrongPass!2026"},
        headers=legit_headers,
    )
    assert legit_ok.status_code == 200
    assert "access_token" in legit_ok.json()


def test_xff_spoofing_ignored_when_trust_proxy_headers_disabled(client, db_session, monkeypatch):
    _create_user(db_session, email="xff_target@example.com")
    monkeypatch.setattr(settings, "TRUST_PROXY_HEADERS", False)

    for idx in range(5):
        res = client.post(
            "/auth/login",
            json={"email": "xff_target@example.com", "password": "WrongPassword!"},
            headers={"X-Forwarded-For": f"198.51.100.{idx + 1}"},
        )
        assert res.status_code == 401

    blocked = client.post(
        "/auth/login",
        json={"email": "xff_target@example.com", "password": "WrongPassword!"},
        headers={"X-Forwarded-For": "198.51.100.250"},
    )
    assert blocked.status_code == 429


def test_per_ip_spray_limit_blocks_enumeration_across_emails(client, monkeypatch):
    monkeypatch.setattr(settings, "TRUST_PROXY_HEADERS", True)
    monkeypatch.setattr(settings, "TRUSTED_PROXY_IPS", "testclient,127.0.0.1")
    spray_headers = {"X-Forwarded-For": "198.51.100.77"}

    for idx in range(rate_limit_service.MAX_LOGIN_FAILURES_PER_IP):
        res = client.post(
            "/auth/login",
            json={"email": f"spray_probe_{idx}@example.com", "password": "WrongPassword!"},
            headers=spray_headers,
        )
        assert res.status_code == 401

    blocked = client.post(
        "/auth/login",
        json={"email": "spray_probe_final@example.com", "password": "WrongPassword!"},
        headers=spray_headers,
    )
    assert blocked.status_code == 429


def test_legitimate_login_recovers_after_throttle_window(tmp_path, monkeypatch):
    db_file = tmp_path / "window_throttle.db"
    monkeypatch.setattr(settings, "AUTH_THROTTLE_DB_PATH", str(db_file))
    t0 = 1_700_000_000.0
    ip = "203.0.113.99"
    email = "recovery@example.com"

    for i in range(rate_limit_service.MAX_LOGIN_FAILURES_PER_PAIR):
        rate_limit_service.record_login_attempt(ip, email, success=False, now_ts=t0 + i)

    assert rate_limit_service.is_login_throttled(ip, email, now_ts=t0 + 10) is True

    # After 300s sliding window expires, login is allowed again and success clears state
    after_window = t0 + rate_limit_service.LOGIN_LOCKOUT_SECONDS + 10
    assert rate_limit_service.is_login_throttled(ip, email, now_ts=after_window) is False
    rate_limit_service.record_login_attempt(ip, email, success=True, now_ts=after_window)
    assert rate_limit_service.is_login_throttled(ip, email, now_ts=after_window + 1) is False


def test_account_enumeration_resistance_and_constant_time_dummy_check(client, db_session, monkeypatch):
    _create_user(db_session, email="inactive_enum@example.com", is_active=False)

    dummy_calls = []
    orig_verify = auth_service.verify_password

    def tracked_verify(plain: str, hashed: str) -> bool:
        dummy_calls.append(hashed == auth_service._DUMMY_BCRYPT_HASH)
        return orig_verify(plain, hashed)

    monkeypatch.setattr(auth_service, "verify_password", tracked_verify)

    # Nonexistent account still runs dummy bcrypt hash check and returns generic 401
    res_missing = client.post(
        "/auth/login",
        json={"email": "nobody_here@example.com", "password": "AnyPassword!1"},
    )
    assert res_missing.status_code == 401
    assert res_missing.json()["detail"] == "Invalid email or password"
    assert dummy_calls == [True]

    # Wrong password on deactivated account also returns generic 401 (not 403 deactivated)
    res_deact_wrong = client.post(
        "/auth/login",
        json={"email": "inactive_enum@example.com", "password": "WrongPassword!1"},
    )
    assert res_deact_wrong.status_code == 401
    assert res_deact_wrong.json()["detail"] == "Invalid email or password"

    # Nonexistent account throttles identically after 5 failures without leaking absence
    for _ in range(4):
        r = client.post(
            "/auth/login",
            json={"email": "nobody_here@example.com", "password": "AnyPassword!1"},
        )
        assert r.status_code == 401
    throttled = client.post(
        "/auth/login",
        json={"email": "nobody_here@example.com", "password": "AnyPassword!1"},
    )
    assert throttled.status_code == 429


def test_multi_worker_sqlite_throttle_shared_across_subprocesses(tmp_path):
    throttle_db = tmp_path / "multiworker_throttle.db"
    worker_script = f"""
import sys
sys.path.insert(0, {repr(str(BACKEND_DIR))})
from app.config import settings
settings.AUTH_THROTTLE_DB_PATH = {repr(str(throttle_db))}
from app.services import rate_limit_service

mode = sys.argv[1]
if mode == "w1":
    for _ in range(3):
        rate_limit_service.record_login_attempt("198.51.100.8", "multi@example.com", success=False)
elif mode == "w2":
    for _ in range(2):
        rate_limit_service.record_login_attempt("198.51.100.8", "multi@example.com", success=False)
elif mode == "check":
    print("THROTTLED=" + str(rate_limit_service.is_login_throttled("198.51.100.8", "multi@example.com")))
"""
    script_file = tmp_path / "worker.py"
    script_file.write_text(worker_script, encoding="utf-8")

    # Run two separate worker processes concurrently writing to the shared throttle DB
    p1 = subprocess.Popen([sys.executable, str(script_file), "w1"])
    p2 = subprocess.Popen([sys.executable, str(script_file), "w2"])
    assert p1.wait(timeout=15) == 0
    assert p2.wait(timeout=15) == 0

    check = subprocess.run(
        [sys.executable, str(script_file), "check"],
        capture_output=True,
        text=True,
        timeout=15,
        check=True,
    )
    assert "THROTTLED=True" in check.stdout


# ============================================================================
# B. CONSISTENT PASSWORD POLICY ACROSS HR, STUDENT & PASSWORD CHANGE
# ============================================================================


def test_password_policy_rejects_weak_and_short_passwords_across_flows(client, db_session):
    bad_passwords = ["short", "123456", "7chars!", "        ", "password", "12345678", "qwerty123", "A" * 101]

    # 1. HR signup must reject <8 (previously 6!), >100, whitespace, and common breached passwords
    for idx, bad_pw in enumerate(bad_passwords):
        res_hr = client.post(
            "/recruitment/hr-signup",
            json={
                "name": "HR Candidate",
                "email": f"bad_hr_{idx}@corp.example",
                "password": bad_pw,
                "company_name": "Corp Example",
            },
        )
        assert res_hr.status_code == 422, f"HR signup unexpectedly accepted {bad_pw!r}"

    # Valid HR signup succeeds (consent_given required since Batch C M-SEC-16)
    ok_hr = client.post(
        "/recruitment/hr-signup",
        json={
            "name": "Valid HR",
            "email": "valid_hr_sec014@corp.example",
            "password": "StrongHRPass!2026",
            "company_name": "Valid Corp",
            "consent_given": True,
        },
    )
    assert ok_hr.status_code == 201

    # 2. Student signup rejects same weak/short/long passwords
    for idx, bad_pw in enumerate(bad_passwords):
        res_stu = client.post(
            "/auth/signup",
            json={
                "email": f"bad_stu_{idx}@example.com",
                "password": bad_pw,
                "full_name": "Student Tester",
                "university_registration_number": f"REG-S014-{idx}",
                "college_code": "CAMPUS-2026",
                "consent_given": True,
            },
        )
        assert res_stu.status_code == 422, f"Student signup unexpectedly accepted {bad_pw!r}"

    # 3. Password change rejects same weak/short/long passwords
    _create_user(db_session, email="pw_change_sec014@example.com", password="CurrentStrong!1")
    token = client.post(
        "/auth/login",
        json={"email": "pw_change_sec014@example.com", "password": "CurrentStrong!1"},
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    for bad_pw in bad_passwords:
        res_chg = client.post(
            "/auth/change-password",
            json={"current_password": "CurrentStrong!1", "new_password": bad_pw},
            headers=headers,
        )
        assert res_chg.status_code == 422, f"Change password unexpectedly accepted {bad_pw!r}"


# ============================================================================
# C & D. SecurityViolationException MAPPING & RAW ERROR SANITIZATION
# ============================================================================


def test_global_security_violation_exception_maps_to_safe_403_with_headers():
    probe_router = APIRouter()

    @probe_router.get("/__test_sec014_unhandled_sec_violation")
    def trigger_sec_violation():
        raise SecurityViolationException("C:\\secret\\internal\\blob_deadbeef leak")

    orig_routes = list(app.router.routes)
    app.include_router(probe_router)
    try:
        with TestClient(app, raise_server_exceptions=False) as probe_client:
            res = probe_client.get("/__test_sec014_unhandled_sec_violation")
            assert res.status_code == 403
            assert res.json()["detail"] == "Operation rejected by workspace security policy."
            assert "blob_deadbeef" not in res.text
            assert "C:\\secret" not in res.text
            assert res.headers.get("x-content-type-options") == "nosniff"
            assert res.headers.get("x-frame-options") == "DENY"
    finally:
        app.router.routes[:] = orig_routes


def test_projects_and_api_routes_never_leak_raw_internal_exceptions(monkeypatch):
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSession()

    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    rate_limit_service.reset_login_throttle_state()
    try:
        db.add(College(id=1, name="SEC014 College", city="Pune", college_code="SEC014-C", status="active"))
        db.add(Domain(id=1, name="Python Developer", description="Python track"))
        db.flush()

        owner = _create_user(db, email="proj_owner_sec014@example.com", role="student")
        attacker = _create_user(db, email="proj_attacker_sec014@example.com", role="student")

        tmpl = ProjectTemplate(
            slug="sec014-safe-proj",
            domain_id=1,
            title="SEC014 Project",
            summary="Summary",
            problem_statement="Problem",
            prerequisites=[],
            milestones=[{"title": "M1"}],
            rubrics={},
            defense_questions=[],
            is_active=True,
        )
        db.add(tmpl)
        db.flush()

        proj = StudentProject(
            user_id=owner.id,
            template_id=tmpl.id,
            status="in_progress",
            current_milestone_index=0,
            workspace_manifest={},
            workspace_version=1,
        )
        db.add(proj)
        db.flush()

        attempt = ProjectMilestoneAttempt(
            student_project_id=proj.id,
            milestone_index=0,
            milestone_version=1,
            test_suite_version="v1.0.0",
            passed=True,
            is_infrastructure_failure=False,
            test_output={"passed": True},
        )
        db.add(attempt)
        db.commit()

        with TestClient(app) as local_client:
            attacker_token = local_client.post(
                "/auth/login",
                json={"email": attacker.email, "password": "StrongPass!2026"},
            ).json()["access_token"]
            attacker_headers = {"Authorization": f"Bearer {attacker_token}"}

            # 1. Milestone submit ownership violation -> safe 403 without internal exception details
            res_ms = local_client.post(
                f"/projects/{proj.id}/milestones/0/submit?attempt_id={attempt.id}",
                headers=attacker_headers,
            )
            assert res_ms.status_code == 403
            assert res_ms.json()["detail"] == "Not authorized to submit this milestone attempt."

            # 2. Autosave SecurityViolationException (e.g. Windows path / UNC) -> safe 400 without path reflection
            owner_token = local_client.post(
                "/auth/login",
                json={"email": owner.email, "password": "StrongPass!2026"},
            ).json()["access_token"]
            owner_headers = {"Authorization": f"Bearer {owner_token}"}

            res_save = local_client.post(
                f"/projects/{proj.id}/files",
                json={
                    "path": "C:\\Users\\admin\\secret.py",
                    "content": "print(1)",
                    "expected_workspace_version": 1,
                },
                headers=owner_headers,
            )
            assert res_save.status_code == 400
            assert res_save.json()["detail"] == "Invalid file path or project workspace restriction."
            assert "Users\\admin" not in res_save.text

            # 3. Simulated raw SQL/path leak inside portfolio credential issuance -> scrubbed cleanly
            from app.api import portfolio as portfolio_api

            proj.status = "verified"
            db.commit()

            def leaky_issue(*args, **kwargs):
                raise CredentialVerificationException(
                    "SQL SELECT * FROM users failed at D:\\Opportunity\\backend\\hmac_secret_key"
                )

            monkeypatch.setattr(portfolio_api, "issue_project_credential", leaky_issue)
            res_cred = local_client.post(f"/portfolio/credentials/issue/{proj.id}", headers=owner_headers)
            assert res_cred.status_code == 400
            assert res_cred.json()["detail"] == "Unable to issue portfolio credential for this project."
            assert "hmac_secret_key" not in res_cred.text
            assert "SELECT *" not in res_cred.text

            # 4. safe_validation_detail preserves benign validation strings while blocking paths/SQL
            assert (
                safe_validation_detail(
                    ValueError("Hints must be unlocked sequentially."),
                    fallback="Invalid request.",
                    logger=portfolio_api.logger,
                    context="test",
                )
                == "Hints must be unlocked sequentially."
            )
            assert (
                safe_validation_detail(
                    ValueError("SELECT * FROM users at C:\\secret\\file.py"),
                    fallback="Invalid request.",
                    logger=portfolio_api.logger,
                    context="test",
                )
                == "Invalid request."
            )
    finally:
        app.dependency_overrides.clear()
        rate_limit_service.reset_login_throttle_state()
        db.close()
