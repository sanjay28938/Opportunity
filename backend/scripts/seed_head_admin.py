"""Seed script to initialize or update the platform Head Admin account.
Reads credentials strictly from environment variables:
- HEAD_ADMIN_EMAIL (default: admin@opportunityai.com)
- HEAD_ADMIN_PASSWORD (default: AdminSecure2026!)
- HEAD_ADMIN_FULL_NAME (default: OpportunityAI Head Admin)

SECURITY RULE: Never prints or logs the plain-text password to output.
"""
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app.database import SessionLocal
from app.models.user import User
from app.services.auth_service import hash_password, get_user_by_email


def seed_head_admin() -> None:
    email = os.getenv("HEAD_ADMIN_EMAIL", "admin@opportunityai.com").strip().lower()
    raw_password = os.getenv("HEAD_ADMIN_PASSWORD", "AdminSecure2026!")
    full_name = os.getenv("HEAD_ADMIN_FULL_NAME", "OpportunityAI Head Admin").strip()

    if not raw_password:
        print("ERROR: HEAD_ADMIN_PASSWORD environment variable cannot be empty.")
        sys.exit(1)

    db = SessionLocal()
    try:
        user = get_user_by_email(db, email)
        if user:
            # Upgrade existing user to head_admin
            user.role = "head_admin"
            user.college_id = None
            user.hashed_password = hash_password(raw_password)
            user.consent_given = True
            user.must_change_password = False
            db.commit()
            print(f"Updated existing user '{email}' to Head Admin role successfully.")
        else:
            new_admin = User(
                email=email,
                full_name=full_name,
                hashed_password=hash_password(raw_password),
                role="head_admin",
                college_id=None,
                consent_given=True,
                consent_timestamp=datetime.now(timezone.utc),
                must_change_password=False,
            )
            db.add(new_admin)
            db.commit()
            print(f"Head admin account created successfully (email: {email}).")
    except Exception as exc:
        db.rollback()
        print(f"ERROR: Failed to seed head admin: {exc}")
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    seed_head_admin()
