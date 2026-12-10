"""Seed script to initialize or update a platform Head Admin account securely.

Requires explicit environment variables (fails closed if missing, weak, or default):
- HEAD_ADMIN_EMAIL (must be a valid admin email address)
- HEAD_ADMIN_PASSWORD (strong password >= 12 chars with mixed classes; max 72 UTF-8 bytes)
- HEAD_ADMIN_FULL_NAME (optional, default: OpportunityAI Head Admin)

SECURITY RULE: Never falls back to predictable passwords and never prints plain-text passwords.
"""

import argparse
import os
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from app.config import is_production_environment, settings
from app.database import SessionLocal
from app.models.user import User
from app.schemas.auth import validate_password_policy
from app.services.auth_service import get_user_by_email, hash_password

_FORBIDDEN_SEED_PASSWORDS = frozenset(
    {
        "adminsecure2026!",
        "admin@123456",
        "demopassword123!",
        "student@123",
        "password123!",
        "changeme123!",
    }
)
_MIN_ADMIN_SEED_PASSWORD_LEN = 12


def validate_privileged_seed_password(raw_password: str | None) -> str:
    """Validate an explicitly configured Head Admin seed password; raise ValueError if weak or default."""
    if raw_password is None or not raw_password.strip():
        raise ValueError("HEAD_ADMIN_PASSWORD must be explicitly configured and non-empty.")

    # Reuse canonical signup policy (NFKC weak-password checks, non-whitespace, <= 72 UTF-8 bytes)
    validate_password_policy(raw_password)

    normalized_lower = unicodedata.normalize("NFKC", raw_password).strip().lower()
    if normalized_lower in _FORBIDDEN_SEED_PASSWORDS:
        raise ValueError("HEAD_ADMIN_PASSWORD cannot use a default or documented placeholder password.")

    if len(raw_password) < _MIN_ADMIN_SEED_PASSWORD_LEN:
        raise ValueError(
            f"HEAD_ADMIN_PASSWORD must be at least {_MIN_ADMIN_SEED_PASSWORD_LEN} characters long."
        )

    classes = sum(
        [
            any(ch.islower() for ch in raw_password),
            any(ch.isupper() for ch in raw_password),
            any(ch.isdigit() for ch in raw_password),
            any(not ch.isalnum() for ch in raw_password),
        ]
    )
    if classes < 3:
        raise ValueError(
            "HEAD_ADMIN_PASSWORD must combine at least 3 character types (uppercase, lowercase, digit, symbol)."
        )

    return raw_password


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Securely seed a Head Admin account.")
    parser.add_argument(
        "--confirm-promote",
        action="store_true",
        help="Explicitly allow promoting an existing non-head_admin user to head_admin.",
    )
    parser.add_argument(
        "--no-force-password-change",
        action="store_true",
        help="Skip setting must_change_password=True (disallowed in production/staging).",
    )
    return parser.parse_args(argv or [])


def seed_head_admin(argv: list[str] | None = None) -> None:
    args = _parse_args(argv)
    email = unicodedata.normalize("NFKC", os.getenv("HEAD_ADMIN_EMAIL") or "").strip().lower()
    raw_password = os.getenv("HEAD_ADMIN_PASSWORD")
    full_name = (os.getenv("HEAD_ADMIN_FULL_NAME") or "OpportunityAI Head Admin").strip()

    if not email or "@" not in email or "." not in email.split("@")[-1]:
        print("ERROR: HEAD_ADMIN_EMAIL must be explicitly set to a valid email address.")
        sys.exit(1)

    try:
        validated_password = validate_privileged_seed_password(raw_password)
    except ValueError as exc:
        print(f"ERROR: {exc}")
        sys.exit(1)

    in_prod = is_production_environment(settings.ENVIRONMENT)
    force_change = True if in_prod else (not args.no_force_password_change)
    allow_promote = args.confirm_promote or (
        os.getenv("ALLOW_ADMIN_ROLE_PROMOTION", "").strip().lower() == "true"
    )

    db = SessionLocal()
    try:
        user = get_user_by_email(db, email)
        if user:
            if user.role != "head_admin" and not allow_promote:
                print(
                    "ERROR: Existing account is not a head_admin. "
                    "Pass --confirm-promote to authorize role elevation."
                )
                sys.exit(1)
            user.role = "head_admin"
            user.college_id = None
            user.hashed_password = hash_password(validated_password)
            user.consent_given = True
            user.is_active = True
            user.must_change_password = force_change
            db.commit()
            print(f"Updated Head Admin account '{email}' successfully (must_change_password={force_change}).")
        else:
            new_admin = User(
                email=email,
                full_name=full_name,
                hashed_password=hash_password(validated_password),
                role="head_admin",
                college_id=None,
                consent_given=True,
                consent_timestamp=datetime.now(timezone.utc),
                must_change_password=force_change,
                is_active=True,
            )
            db.add(new_admin)
            db.commit()
            print(f"Head admin account created successfully (email: {email}, must_change_password={force_change}).")
    except Exception as exc:
        db.rollback()
        print(f"ERROR: Failed to seed head admin ({type(exc).__name__}).")
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    seed_head_admin(sys.argv[1:])
