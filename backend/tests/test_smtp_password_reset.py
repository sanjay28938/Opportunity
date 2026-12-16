"""Gmail SMTP & Password-Reset End-to-End Tests (Disposable Test DB Only)."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import logging
import re
import smtplib
from urllib.parse import unquote

from sqlalchemy import select

from app.config import settings
from app.models.auth_security import PasswordResetToken
from app.models.user import User
from app.services import auth_service, email_service


def _seed_approved_user(db_session, email: str, password: str = "InitialStrong!2026") -> User:
    user = User(
        email=email,
        full_name="SMTP Reset Test User",
        hashed_password=auth_service.hash_password(password),
        role="student",
        college_id=1,
        admission_status="APPROVED",
        university_registration_number=f"REG-{abs(hash(email)) % 1000000:06d}",
        consent_given=True,
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


def test_gmail_smtp_full_password_reset_flow_on_disposable_db(
    client, db_session, monkeypatch, caplog
):
    caplog.set_level(logging.INFO)
    email = "smtp_student@example.com"
    _seed_approved_user(db_session, email)

    # Log in first to obtain access & refresh tokens that must be revoked after reset
    login_before = client.post(
        "/auth/login",
        json={"email": email, "password": "InitialStrong!2026"},
    )
    assert login_before.status_code == 200
    old_access = login_before.json()["access_token"]
    old_refresh = login_before.json()["refresh_token"]

    sent_sessions: list[dict] = []

    class FakeSmtpServer:
        def __init__(self, host, port, timeout=10.0, **_kwargs):
            self.session = {
                "host": host,
                "port": port,
                "timeout": timeout,
                "starttls": False,
                "logged_in_user": None,
                "logged_in_secret": None,
                "message": None,
            }

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

        def ehlo(self):
            return (250, b"ok")

        def starttls(self, context=None):
            assert context is not None
            self.session["starttls"] = True

        def login(self, user, password):
            self.session["logged_in_user"] = user
            self.session["logged_in_secret"] = password

        def send_message(self, msg):
            self.session["message"] = msg
            sent_sessions.append(self.session)

    grouped_app_pw = "abcd efgh ijkl mnop"
    monkeypatch.setattr(smtplib, "SMTP", FakeSmtpServer)
    monkeypatch.setattr(settings, "EMAIL_TRANSPORT", "smtp")
    monkeypatch.setattr(settings, "SMTP_HOST", "smtp.gmail.com")
    monkeypatch.setattr(settings, "SMTP_PORT", 587)
    monkeypatch.setattr(settings, "SMTP_USE_TLS", True)
    monkeypatch.setattr(settings, "SMTP_USE_SSL", False)
    monkeypatch.setattr(settings, "SMTP_USERNAME", "sender@gmail.com")
    monkeypatch.setattr(settings, "SMTP_PASSWORD", grouped_app_pw)
    monkeypatch.setattr(settings, "SMTP_FROM_EMAIL", "sender@gmail.com")
    monkeypatch.setattr(settings, "APP_PUBLIC_URL", "https://opportunity.example.edu")

    # 1. Request reset -> triggers real SmtpEmailTransport path with grouped 16-char Gmail App Password
    res_req = client.post("/auth/password-reset/request", json={"email": email})
    assert res_req.status_code == 200
    assert len(sent_sessions) == 1

    sess = sent_sessions[0]
    assert sess["host"] == "smtp.gmail.com"
    assert sess["port"] == 587
    assert sess["starttls"] is True
    assert sess["logged_in_user"] == "sender@gmail.com"
    assert sess["logged_in_secret"] == "abcdefghijklmnop"

    msg = sess["message"]
    assert msg["To"] == email
    assert msg["From"] == "sender@gmail.com"
    assert "Password Reset" in msg["Subject"]

    plain_part = msg.get_body(preferencelist=("plain",)).get_content()
    html_part = msg.get_body(preferencelist=("html",)).get_content()
    assert "https://opportunity.example.edu/reset-password?token=" in plain_part
    assert "30 minutes" in plain_part
    assert "https://opportunity.example.edu/reset-password?token=" in html_part

    match = re.search(r"https://opportunity\.example\.edu/reset-password\?token=([^\s<\"']+)", plain_part)
    assert match is not None
    raw_token = unquote(match.group(1))

    # 2. Verify DB stores only SHA-256 hash and ~30-minute expiry window
    token_row = db_session.execute(
        select(PasswordResetToken).where(
            PasswordResetToken.token_hash == hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
        )
    ).scalar_one()
    assert token_row.token_hash != raw_token
    assert token_row.used_at is None
    ttl_seconds = (token_row.expires_at.replace(tzinfo=timezone.utc) - token_row.created_at.replace(tzinfo=timezone.utc)).total_seconds()
    assert 29 * 60 <= ttl_seconds <= 31 * 60

    # 3. Never leak raw token or Gmail App Password in logs
    log_text = caplog.text
    assert raw_token not in log_text
    assert grouped_app_pw not in log_text
    assert "abcdefghijklmnop" not in log_text

    # 4. Confirm new password -> succeeds, invalidates prior sessions, consumes token single-use
    confirm_res = client.post(
        "/auth/password-reset/confirm",
        json={"token": raw_token, "new_password": "ResetGmailStrong!2026"},
    )
    assert confirm_res.status_code == 200
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {old_access}"}).status_code == 401
    assert client.post("/auth/refresh", json={"refresh_token": old_refresh}).status_code == 401

    # Single-use: replaying consumed token fails with 400
    assert (
        client.post(
            "/auth/password-reset/confirm",
            json={"token": raw_token, "new_password": "SecondTryStrong!2026"},
        ).status_code
        == 400
    )

    # New password works for login
    login_after = client.post(
        "/auth/login",
        json={"email": email, "password": "ResetGmailStrong!2026"},
    )
    assert login_after.status_code == 200


def test_gmail_smtp_validation_https_enforcement_and_safe_failure_logging(
    client, db_session, monkeypatch, caplog
):
    caplog.set_level(logging.WARNING)
    email = "smtp_fail_safe@example.com"
    _seed_approved_user(db_session, email)

    # 1. Production enforces https:// for APP_PUBLIC_URL (blocks http://)
    monkeypatch.setattr(settings, "ENVIRONMENT", "production")
    monkeypatch.setattr(settings, "APP_PUBLIC_URL", "http://portal.example.edu")
    try:
        email_service.build_password_reset_url("tok123")
        raise AssertionError("Expected EmailDeliveryError for non-HTTPS APP_PUBLIC_URL in production")
    except email_service.EmailDeliveryError as exc:
        assert "https://" in str(exc).lower()

    # 2. Gmail SMTP rejects missing App Password cleanly
    monkeypatch.setattr(settings, "ENVIRONMENT", "development")
    monkeypatch.setattr(settings, "EMAIL_TRANSPORT", "smtp")
    monkeypatch.setattr(settings, "SMTP_HOST", "smtp.gmail.com")
    monkeypatch.setattr(settings, "SMTP_FROM_EMAIL", "sender@gmail.com")
    monkeypatch.setattr(settings, "SMTP_USERNAME", "sender@gmail.com")
    monkeypatch.setattr(settings, "SMTP_PASSWORD", "")
    monkeypatch.setattr(settings, "SMTP_USE_TLS", True)
    monkeypatch.setattr(settings, "SMTP_USE_SSL", False)
    monkeypatch.setattr(settings, "APP_PUBLIC_URL", "https://opportunity.example.edu")

    missing_pw_known = client.post("/auth/password-reset/request", json={"email": email})
    missing_pw_unknown = client.post("/auth/password-reset/request", json={"email": "missing_nobody@example.com"})
    assert missing_pw_known.status_code == 200
    assert missing_pw_unknown.status_code == 200
    assert missing_pw_known.json()["detail"] == missing_pw_unknown.json()["detail"]
    assert "Password reset email delivery failed" in caplog.text

    # 3. SMTPAuthenticationError (wrong Gmail App Password) never exposes password or account existence
    secret_pw = "SuperSecretAppPw99"
    monkeypatch.setattr(settings, "SMTP_PASSWORD", secret_pw)

    class AuthFailSmtp:
        def __init__(self, *args, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

        def ehlo(self):
            pass

        def starttls(self, context=None):
            pass

        def login(self, user, pw):
            raise smtplib.SMTPAuthenticationError(535, b"5.7.8 Username and Password not accepted")

        def send_message(self, msg):
            raise AssertionError("Must not send when authentication fails")

    monkeypatch.setattr(smtplib, "SMTP", AuthFailSmtp)
    auth_fail_res = client.post("/auth/password-reset/request", json={"email": email})
    assert auth_fail_res.status_code == 200
    assert auth_fail_res.json()["detail"] == missing_pw_unknown.json()["detail"]
    assert auth_fail_res.json()["reset_token"] is None
    assert secret_pw not in caplog.text
    assert email not in caplog.text
    assert "SMTP authentication failed" in caplog.text

    # 4. Expired token fails cleanly
    row = db_session.execute(
        select(PasswordResetToken)
        .join(User, User.id == PasswordResetToken.user_id)
        .where(User.email == email)
        .order_by(PasswordResetToken.id.desc())
    ).scalars().first()
    assert row is not None
    row.expires_at = datetime.now(timezone.utc) - timedelta(seconds=1)
    db_session.commit()
    assert (
        client.post(
            "/auth/password-reset/confirm",
            json={"token": "any-token", "new_password": "ValidStrong!2026"},
        ).status_code
        == 400
    )
