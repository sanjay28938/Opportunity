"""Email transport abstraction for transactional security workflows (D12).

Supports:
- ``mock``: in-memory outbox for local development and automated tests (never
  sends external emails and never logs raw reset tokens).
- ``smtp``: free, standard-library ``smtplib`` transport using explicit TLS/SSL
  configuration (supports Gmail SMTP with App Password authentication; zero paid SDKs).
- ``disabled``: fail-closed delivery error without touching the network.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from email.message import EmailMessage
import html
import logging
import smtplib
import ssl
from typing import Protocol
from urllib.parse import quote, urlsplit

from app.config import TEST_ENVIRONMENTS, is_production_environment, settings

logger = logging.getLogger("opportunity.email_service")


class EmailDeliveryError(RuntimeError):
    """Raised when an email cannot be delivered by the active transport."""


@dataclass(frozen=True)
class EmailMessageRecord:
    to_email: str
    subject: str
    body_text: str
    reset_url: str | None = None
    body_html: str | None = None


class EmailTransport(Protocol):
    def send(self, message: EmailMessageRecord) -> None:
        ...


_MOCK_OUTBOX: deque[EmailMessageRecord] = deque(maxlen=50)


def get_mock_email_outbox() -> list[EmailMessageRecord]:
    """Return captured mock-transport messages (test/development inspection only)."""
    return list(_MOCK_OUTBOX)


def clear_mock_email_outbox() -> None:
    """Clear the in-memory mock email outbox."""
    _MOCK_OUTBOX.clear()


def _is_gmail_host(host: str) -> bool:
    lowered = (host or "").strip().lower()
    return lowered == "smtp.gmail.com" or lowered.endswith(".gmail.com")


def _normalize_smtp_password(host: str, raw_password: str | None) -> str:
    """Strip CR/LF and normalize Google's grouped 16-char App Password spacing for Gmail."""
    cleaned = (raw_password or "").replace("\r", "").replace("\n", "").strip()
    if _is_gmail_host(host):
        compact = "".join(cleaned.split())
        if len(compact) == 16 and compact.isalnum():
            return compact
    return cleaned


class MockEmailTransport:
    """Local non-network email transport for development and test suites."""

    def send(self, message: EmailMessageRecord) -> None:
        env = (settings.ENVIRONMENT or "").lower().strip()
        if is_production_environment(env):
            raise EmailDeliveryError("Mock email transport is not permitted in production/staging.")
        _MOCK_OUTBOX.append(message)
        logger.info("Mock email transport recorded message (subject=%r).", message.subject)


class SmtpEmailTransport:
    """Free standard-library SMTP transport with STARTTLS/SSL and Gmail App Password support."""

    def send(self, message: EmailMessageRecord) -> None:
        host = (settings.SMTP_HOST or "").strip()
        from_addr = (settings.SMTP_FROM_EMAIL or "").strip()
        if not host or not from_addr:
            raise EmailDeliveryError("SMTP transport is not configured (missing SMTP_HOST or SMTP_FROM_EMAIL).")

        use_ssl = bool(settings.SMTP_USE_SSL)
        use_tls = bool(settings.SMTP_USE_TLS)
        if use_ssl and use_tls:
            raise EmailDeliveryError("SMTP configuration invalid: enable SMTP_USE_TLS or SMTP_USE_SSL, not both.")

        username = (settings.SMTP_USERNAME or "").strip()
        password = _normalize_smtp_password(host, settings.SMTP_PASSWORD)

        if _is_gmail_host(host):
            if not username or not password:
                raise EmailDeliveryError(
                    "Gmail SMTP requires SMTP_USERNAME and a Gmail App Password in SMTP_PASSWORD."
                )
            if not (use_ssl or use_tls):
                raise EmailDeliveryError("Gmail SMTP requires TLS (port 587) or SSL (port 465).")
        elif username and not password:
            raise EmailDeliveryError("SMTP authentication is incomplete (missing SMTP_PASSWORD).")

        msg = EmailMessage()
        msg["From"] = from_addr
        msg["To"] = message.to_email
        msg["Subject"] = message.subject
        msg.set_content(message.body_text)
        if message.body_html:
            msg.add_alternative(message.body_html, subtype="html")

        timeout = float(settings.SMTP_TIMEOUT_SECONDS or 10.0)
        port = int(settings.SMTP_PORT or (465 if use_ssl else 587))
        context = ssl.create_default_context()

        try:
            if use_ssl:
                with smtplib.SMTP_SSL(host, port, timeout=timeout, context=context) as server:
                    server.ehlo()
                    if username:
                        server.login(username, password)
                    server.send_message(msg)
            else:
                with smtplib.SMTP(host, port, timeout=timeout) as server:
                    server.ehlo()
                    if use_tls:
                        server.starttls(context=context)
                        server.ehlo()
                    if username:
                        server.login(username, password)
                    server.send_message(msg)
        except smtplib.SMTPAuthenticationError:
            logger.warning(
                "SMTP authentication failed during password reset delivery; verify SMTP_USERNAME and Gmail App Password."
            )
            raise EmailDeliveryError("SMTP authentication failed.") from None
        except (smtplib.SMTPException, OSError, ssl.SSLError) as exc:
            logger.warning("SMTP password reset delivery failed (%s).", type(exc).__name__)
            raise EmailDeliveryError(f"SMTP delivery failed ({type(exc).__name__}).") from None


class DisabledEmailTransport:
    """Fail-closed transport when email delivery is intentionally disabled."""

    def send(self, message: EmailMessageRecord) -> None:
        raise EmailDeliveryError("Email delivery is disabled.")


def get_email_transport() -> EmailTransport:
    mode = (settings.EMAIL_TRANSPORT or "mock").strip().lower()
    if mode == "smtp":
        return SmtpEmailTransport()
    if mode == "mock":
        return MockEmailTransport()
    return DisabledEmailTransport()


def build_password_reset_url(raw_token: str) -> str:
    base = (settings.APP_PUBLIC_URL or "http://localhost:3000").strip().rstrip("/")
    parsed = urlsplit(base)
    scheme = (parsed.scheme or "").lower()
    if scheme not in ("http", "https") or not parsed.netloc:
        raise EmailDeliveryError("APP_PUBLIC_URL must be a valid http or https origin.")
    if is_production_environment(settings.ENVIRONMENT) and scheme != "https":
        raise EmailDeliveryError("APP_PUBLIC_URL must use https:// in production/staging.")
    return f"{base}/reset-password?token={quote(raw_token, safe='')}"


def send_password_reset_email(to_email: str, raw_token: str, expires_minutes: int) -> None:
    """Dispatch a password-reset email via the configured transport.

    Never logs the raw reset token, SMTP credentials, or recipient PII.
    """
    reset_url = build_password_reset_url(raw_token)
    ttl = int(expires_minutes)
    body_text = (
        "OpportunityAI Password Reset Request\n\n"
        "A password reset was requested for your OpportunityAI account.\n"
        f"This link expires in {ttl} minutes and can only be used once:\n\n"
        f"{reset_url}\n\n"
        "If you did not request this reset, you can safely ignore this message.\n"
    )
    safe_url = html.escape(reset_url, quote=True)
    body_html = (
        "<html><body style=\"font-family:Segoe UI,Arial,sans-serif;color:#0f172a;background:#f8fafc;padding:24px;\">"
        "<div style=\"max-width:520px;margin:0 auto;background:#ffffff;border:1px solid #e2e8f0;border-radius:12px;padding:24px;\">"
        "<h2 style=\"margin:0 0 12px;color:#0f172a;\">OpportunityAI Password Reset</h2>"
        "<p style=\"margin:0 0 16px;font-size:14px;line-height:1.5;color:#334155;\">"
        f"A password reset was requested for your account. This link expires in <strong>{ttl} minutes</strong> and can only be used once."
        "</p>"
        f"<p style=\"margin:0 0 16px;\"><a href=\"{safe_url}\" style=\"display:inline-block;padding:10px 18px;background:#4f46e5;color:#ffffff;text-decoration:none;border-radius:8px;font-weight:600;font-size:14px;\">Reset Password</a></p>"
        f"<p style=\"margin:0 0 12px;font-size:12px;color:#64748b;word-break:break-all;\">Direct link: {safe_url}</p>"
        "<p style=\"margin:0;font-size:12px;color:#64748b;\">If you did not request this reset, you can safely ignore this email.</p>"
        "</div></body></html>"
    )
    record = EmailMessageRecord(
        to_email=to_email,
        subject="OpportunityAI — Password Reset Instructions",
        body_text=body_text,
        reset_url=reset_url,
        body_html=body_html,
    )
    transport = get_email_transport()
    transport.send(record)


def is_token_response_echo_allowed() -> bool:
    """Only allow returning reset_token in API JSON in test env (or explicit dev flag)."""
    env = (settings.ENVIRONMENT or "").lower().strip()
    if is_production_environment(env):
        return False
    return env in TEST_ENVIRONMENTS or bool(settings.PASSWORD_RESET_EXPOSE_TOKEN_IN_DEV)
