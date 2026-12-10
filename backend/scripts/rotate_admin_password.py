"""SEC-015 Safe Head-Admin Password Rotation & Token Revocation Script.

Safety rules:
- Defaults to --dry-run (performs zero writes unless --execute is passed).
- Never accepts passwords on CLI argv (reads from ROTATE_ADMIN_NEW_PASSWORD env var or getpass prompt).
- Enforces Unicode NFKC password strength policy and bcrypt hashing from auth_service.
- Increments token_version via invalidate_user_tokens() so every prior JWT fails immediately (401).
- Emits an immutable AuditLog entry without recording plaintext credentials or password hashes.
"""

from __future__ import annotations

import argparse
from getpass import getpass
import json
import os
from pathlib import Path
import sys
import unicodedata

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

import app.models  # noqa: F401
from app.models.audit_log import AuditLog
from app.models.user import User
from app.schemas.auth import validate_password_policy
from app.services.auth_service import (
    get_user_token_version,
    hash_password,
    invalidate_user_tokens,
)

MIN_ADMIN_ROTATION_LENGTH = 12


def validate_admin_rotation_password(raw_password: str) -> str:
    """Validate NFKC-normalized password strength suitable for privileged administrator rotation."""
    normalized = validate_password_policy(raw_password)
    if len(normalized) < MIN_ADMIN_ROTATION_LENGTH:
        raise ValueError(
            f"Administrator password must be at least {MIN_ADMIN_ROTATION_LENGTH} characters."
        )
    if len(set(normalized)) < 6:
        raise ValueError("Administrator password must contain at least 6 distinct characters.")
    if len(unicodedata.normalize("NFKC", normalized).encode("utf-8")) > 72:
        raise ValueError("Administrator password must be at most 72 UTF-8 bytes.")
    return normalized


def rotate_admin_password(
    db: Session,
    *,
    email: str | None = None,
    user_id: int | None = None,
    new_password: str | None = None,
    execute: bool = False,
    require_password_change: bool = False,
) -> dict:
    """Inspect or rotate an active administrator password and revoke all prior JWT sessions."""
    if bool(email) == bool(user_id):
        raise ValueError("Specify exactly one of email or user_id.")

    if user_id is not None:
        user = db.execute(select(User).where(User.id == int(user_id))).scalar_one_or_none()
    else:
        norm_email = str(email or "").strip().lower()
        user = db.execute(select(User).where(User.email == norm_email)).scalar_one_or_none()

    if user is None:
        raise ValueError("Target administrator account not found.")
    if user.role != "head_admin":
        raise ValueError(f"Refusing rotation: target account role is '{user.role}', expected 'head_admin'.")
    if not user.is_active:
        raise ValueError("Refusing rotation: target account is deactivated (is_active=False).")

    prior_tv = get_user_token_version(db, user.id)
    summary = {
        "mode": "execute" if execute else "dry_run",
        "user_id": user.id,
        "email": user.email,
        "role": user.role,
        "is_active": bool(user.is_active),
        "token_version_before": prior_tv,
    }
    if not execute:
        summary["token_version_after"] = prior_tv
        summary["changed"] = False
        return summary

    if not new_password:
        raise ValueError("A non-empty new password is required when --execute is specified.")
    validated_password = validate_admin_rotation_password(new_password)

    user.hashed_password = hash_password(validated_password)
    user.must_change_password = bool(require_password_change)
    new_tv = invalidate_user_tokens(db, user.id, commit=False)
    db.add(
        AuditLog(
            actor_user_id=user.id,
            actor_email=user.email,
            actor_role=user.role,
            action="admin_password_rotated",
            target_user_id=user.id,
            details_json={
                "reason": "SEC-015 safe credential rotation",
                "token_version_before": prior_tv,
                "token_version_after": new_tv,
                "must_change_password": bool(user.must_change_password),
            },
        )
    )
    db.commit()
    db.refresh(user)

    summary["token_version_after"] = new_tv
    summary["must_change_password"] = bool(user.must_change_password)
    summary["changed"] = True
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="SEC-015 safe head_admin password rotation tool.")
    parser.add_argument("--db-url", required=True, help="Target SQLAlchemy database URL (use clone first).")
    parser.add_argument("--email", default=None, help="Target head_admin email.")
    parser.add_argument("--user-id", type=int, default=None, help="Target head_admin numeric user ID.")
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Perform password rotation and token revocation (default is read-only dry-run).",
    )
    parser.add_argument(
        "--require-change",
        action="store_true",
        help="Set must_change_password=True after rotation.",
    )
    args = parser.parse_args()

    engine = create_engine(args.db_url, connect_args={"check_same_thread": False} if args.db_url.startswith("sqlite") else {})
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    new_pw = None
    if args.execute:
        new_pw = os.environ.get("ROTATE_ADMIN_NEW_PASSWORD")
        if not new_pw:
            pw1 = getpass("New administrator password (hidden): ")
            pw2 = getpass("Confirm new administrator password (hidden): ")
            if pw1 != pw2:
                print(json.dumps({"error": "Password confirmation mismatch."}))
                return 1
            new_pw = pw1

    with SessionLocal() as db:
        result = rotate_admin_password(
            db,
            email=args.email,
            user_id=args.user_id,
            new_password=new_pw,
            execute=args.execute,
            require_password_change=args.require_change,
        )
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
