"""Security remediation Batch B regression tests (Main backend).

Covers M-SEC-05 (generic duplicate-signup response), M-SEC-06 (pending HR is
inactive until approval), M-SEC-07 (agent errors never leak raw exception
text), M-SEC-15 (no email addresses in backend log statements).
"""
import re
from pathlib import Path

import pytest

BACKEND_DIR = Path(__file__).resolve().parent.parent


def test_sqlite_foreign_keys_enforced_on_engine_connections():
    from sqlalchemy import text

    from app.database import engine

    with engine.connect() as conn:
        assert conn.execute(text("PRAGMA foreign_keys")).scalar() == 1


def test_no_email_addresses_in_backend_log_calls():
    pattern = re.compile(r"logger\.\w+\([^)]*\{[^}]*\.email")
    offenders = []
    for path in (BACKEND_DIR / "app").rglob("*.py"):
        for lineno, line in enumerate(path.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            if pattern.search(line):
                offenders.append(f"{path.relative_to(BACKEND_DIR)}:{lineno}")
    assert offenders == [], offenders


def test_agents_api_never_returns_raw_exception_text():
    src = (BACKEND_DIR / "app" / "api" / "agents.py").read_text(encoding="utf-8")
    assert "detail=str(exc)" not in src
    assert "safe_http_exception" in src


def test_duplicate_signup_message_is_generic(client, db_session):
    payload = {
        "email": "batchb-dup@example.com",
        "password": "BatchBPass123!",
        "full_name": "Batch B",
        "university_registration_number": "REG-BATCHB-01",
        "college_code": "CAMPUS-2026",
        "consent_given": True,
    }
    first = client.post("/auth/signup", json=payload)
    assert first.status_code == 201
    second = client.post("/auth/signup", json=payload)
    assert second.status_code == 400
    detail = second.json()["detail"].lower()
    assert "already exists" not in detail
    assert "registration could not be completed" in detail


def test_pending_hr_account_is_inactive_until_approval(db_session):
    from app.schemas.recruitment import HRRegisterRequest
    from app.services import recruitment_service

    req = recruitment_service.register_hr(
        db_session,
        HRRegisterRequest(
            name="Pending HR", email="pending-hr@example.com", password="SecureHRPass123!",
            company_name="Pending Corp", contact_phone="+91 9876543210",
            company_website="https://corp.example.com", industry="Tech",
            consent_given=True,  # M-SEC-16 (Batch C): consent required at schema layer
        ),
    )
    user = db_session.get(__import__("app.models.user", fromlist=["User"]).User, req.user_id)
    assert user.role == "hr_pending"
    assert user.is_active is False

    admin = db_session.query(__import__("app.models.user", fromlist=["User"]).User).filter_by(role="head_admin").first()
    if admin is None:
        from app.models.user import User as UserModel
        admin = UserModel(email="batchb-admin@example.com", hashed_password="pw",
                          full_name="BatchB Admin", role="head_admin", is_active=True)
        db_session.add(admin)
        db_session.commit()
    recruitment_service.approve_hr_request(db_session, req.id, admin, "ok")
    db_session.refresh(user)
    assert user.role == "hr"
    assert user.is_active is True
