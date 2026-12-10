"""Development-only multi-role demo user seeder.

Blocked in production/staging environments and requires explicit environment-configured
strong passwords (no hardcoded Admin@123456 / Student@123 fallback credentials).
"""

from datetime import datetime, timezone
import os
from pathlib import Path
import sys

backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from app.config import is_production_environment, settings
from app.database import SessionLocal
from app.models.user import User
from app.models.profile import Profile
from app.models.plan import Plan, PlanStep
from app.models.college import College
from app.schemas.auth import validate_password_policy
from app.services.auth_service import hash_password
from scripts.seed_head_admin import validate_privileged_seed_password


def _require_demo_environment() -> None:
    if is_production_environment(settings.ENVIRONMENT):
        raise RuntimeError("Demo seeding is strictly prohibited in production/staging environments.")
    if os.getenv("ALLOW_DEMO_SEEDING", "").strip().lower() != "true":
        raise RuntimeError("Set ALLOW_DEMO_SEEDING=true in development before running demo seeders.")


def seed_demo_users():
    _require_demo_environment()
    admin_pw = validate_privileged_seed_password(os.getenv("DEMO_ADMIN_PASSWORD"))
    student_pw = os.getenv("DEMO_STUDENT_PASSWORD") or ""
    if not student_pw.strip():
        raise ValueError("DEMO_STUDENT_PASSWORD must be explicitly configured for demo seeding.")
    validate_password_policy(student_pw)

    db = SessionLocal()
    college = db.query(College).first()
    college_id = college.id if college else 1

    accounts = [
        ("admin@opportunity.ai", "OpportunityAI Head Admin", admin_pw, "head_admin", None, None),
        ("college.admin@opportunity.ai", "Demo College Admin", admin_pw, "college_admin", college_id, None),
        ("student1@opportunity.ai", "Aarav Sharma", student_pw, "student", college_id, "Full Stack Web Developer"),
        ("student2@opportunity.ai", "Priya Patel", student_pw, "student", college_id, "Full Stack Web Developer"),
        ("student3@opportunity.ai", "Rohan Verma", student_pw, "student", college_id, "Full Stack Web Developer"),
        ("student4@opportunity.ai", "Ananya Singh", student_pw, "student", college_id, "Full Stack Web Developer"),
        ("student5@opportunity.ai", "Vikram Malhotra", student_pw, "student", college_id, "Full Stack Web Developer"),
    ]

    for email, name, pwd, role, col_id, target_role in accounts:
        user = db.query(User).filter(User.email == email).first()
        if not user:
            user = User(
                email=email,
                full_name=name,
                hashed_password=hash_password(pwd),
                role=role,
                college_id=col_id,
                consent_given=True,
                consent_timestamp=datetime.now(timezone.utc),
                must_change_password=False,
                is_active=True,
            )
            db.add(user)
            db.flush()
        else:
            user.hashed_password = hash_password(pwd)
            user.role = role
            user.college_id = col_id
            user.is_active = True
            user.must_change_password = False
            db.flush()

        if role == "student" and target_role:
            prof = db.query(Profile).filter(Profile.user_id == user.id).first()
            if not prof:
                prof = Profile(
                    user_id=user.id,
                    college_name="Demo Institute of Technology",
                    course="Computer Science",
                    year_of_study=3,
                    target_role=target_role,
                    domain_id=3,
                    duration_months=6,
                    hours_per_week=15,
                    onboarding_completed=True,
                    skills=["Python", "Git"],
                    interests=["Technology"],
                )
                db.add(prof)
                db.flush()
            else:
                prof.target_role = target_role
                prof.domain_id = 3
                prof.duration_months = 6
                prof.onboarding_completed = True
                db.flush()

            plan = db.query(Plan).filter(Plan.user_id == user.id).first()
            if not plan:
                plan = Plan(
                    user_id=user.id,
                    target_role=target_role,
                    duration_months=6,
                    roadmap_pattern="pattern_1",
                    starting_level="beginner",
                    checkpoint_schedule=[],
                    result_json={"overview": target_role},
                )
                db.add(plan)
                db.flush()
                step = PlanStep(
                    plan_id=plan.id,
                    phase_name="Core Foundations",
                    checkpoint_index=1,
                    title="Setup Development Environment",
                    description="Install required tools and review fundamentals",
                    estimated_hours=2.0,
                    step_type="theory_drill",
                    order_index=1,
                    is_done=True,
                )
                db.add(step)

    db.commit()
    print("5 demo accounts successfully seeded and ready!")
    db.close()

if __name__ == "__main__":
    seed_demo_users()
