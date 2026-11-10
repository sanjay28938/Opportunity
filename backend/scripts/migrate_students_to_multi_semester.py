"""Migrate existing student accounts to Multi-Semester Curriculum Engine.

Deterministically assigns BCA / MCA programs and generates semester sets without
altering or deleting any existing plans, concept progress, or daily drill records.
Refuses execution if ENVIRONMENT=production.
"""

import os
import sys
from pathlib import Path

backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app.config import settings
from app.database import SessionLocal
from app.models.curriculum_engine import StudentPath
from app.models.profile import Profile
from app.models.user import User
from app.services.curriculum_splitter_service import generate_student_path
from sqlalchemy.orm import Session
from sqlalchemy import select

# Refuse execution in production environment
if (
    getattr(settings, "ENVIRONMENT", "").lower() == "production"
    or os.getenv("ENVIRONMENT", "").lower() == "production"
):
    print("ERROR: Migration scripts are strictly prohibited when ENVIRONMENT=production.")
    sys.exit(1)


def migrate_all_students(db: Session | None = None) -> tuple[int, int]:
    """Finds students without active StudentPath and generates their multi-semester sets."""
    should_close = False
    if db is None:
        db = SessionLocal()
        should_close = True

    migrated_count = 0
    skipped_count = 0

    try:
        students = db.execute(
            select(User).where(User.role == "student")
        ).scalars().all()

        print(f"Discovered {len(students)} total student accounts.")

        for s in students:
            # Check if active path already exists
            existing_path = db.execute(
                select(StudentPath).where(
                    StudentPath.student_id == s.id,
                    StudentPath.status == "active",
                )
            ).scalar_one_or_none()

            if existing_path:
                skipped_count += 1
                continue

            profile = db.execute(
                select(Profile).where(Profile.user_id == s.id)
            ).scalar_one_or_none()

            course_str = profile.course if profile and profile.course else "BCA"
            p_code = "MCA" if "mca" in course_str.lower() else "BCA"
            max_yr = 2 if p_code == "MCA" else 3
            raw_yr = profile.year_of_study if profile and profile.year_of_study else 1
            clamped_yr = min(max_yr, max(1, raw_yr))
            target_domain_id = (profile.domain_id if profile and profile.domain_id else 3)

            try:
                generate_student_path(
                    db=db,
                    student_id=s.id,
                    domain_id=target_domain_id,
                    program_code=p_code,
                    year_of_study=clamped_yr,
                    college_id=s.college_id,
                )
                migrated_count += 1
                print(f"Migrated student {s.id} ({s.email}): {p_code} Year {clamped_yr}, Domain ID {target_domain_id}")
            except Exception as exc:
                print(f"Warning: Failed to migrate student {s.id} ({s.email}): {exc}")

        return migrated_count, skipped_count
    finally:
        if should_close:
            db.close()


def main():
    print("Starting Multi-Semester Engine student migration...")
    migrated, skipped = migrate_all_students()
    print(f"Migration completed: {migrated} students migrated, {skipped} students already had active paths.")


if __name__ == "__main__":
    main()
