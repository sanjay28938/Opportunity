"""Development-only Demo User Script for OpportunityAI.

Requires ALLOW_DEMO_SEEDING=true in non-production environments and an explicit
DEMO_USER_PASSWORD matching password policy (never runs in production/staging).
"""
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from app.config import is_production_environment, settings
from app.database import SessionLocal
from app.models.user import User
from app.models.profile import Profile
from app.models.plan import Plan, PlanStep
from app.schemas.auth import validate_password_policy
from app.services.auth_service import hash_password, get_user_by_email
from app.ai.template_generator import generate_template_plan
from app.services.plan_service import save_plan
from app.prompts.plan_prompt import PLAN_PROMPT_VERSION, ROADMAP_PROMPT_VERSION


def seed_demo_data():
    if is_production_environment(settings.ENVIRONMENT):
        raise RuntimeError("Demo seeding is strictly prohibited in production/staging environments.")
    if os.getenv("ALLOW_DEMO_SEEDING", "").strip().lower() != "true":
        raise RuntimeError("Set ALLOW_DEMO_SEEDING=true in development before running demo seeders.")

    demo_email = os.getenv("DEMO_USER_EMAIL", "demo@opportunityai.org").strip().lower()
    demo_password = os.getenv("DEMO_USER_PASSWORD") or ""
    if not demo_password.strip() or demo_password.strip().lower() == "demopassword123!":
        raise ValueError("DEMO_USER_PASSWORD must be explicitly configured with a non-default strong password.")
    validate_password_policy(demo_password)

    db = SessionLocal()
    try:

        # 1. Clean existing demo user if present to ensure clean state
        existing = get_user_by_email(db, demo_email)
        if existing:
            print(f"Removing existing user {demo_email} to refresh demo data...")
            db.delete(existing)
            db.commit()

        # 2. Create User
        print(f"Creating demo user: {demo_email}...")
        user = User(
            email=demo_email,
            full_name="Rahul Verma",
            hashed_password=hash_password(demo_password),
        )
        db.add(user)
        db.commit()
        db.refresh(user)

        # 3. Create Profile
        print("Creating profile for demo user...")
        profile = Profile(
            user_id=user.id,
            college_name="National Institute of Technology",
            course="B.Tech Computer Science and Engineering",
            year_of_study=3,
            skills=["Python", "JavaScript", "HTML", "CSS", "Git", "SQL"],
            interests=["Full Stack Web Development", "Cloud Systems", "REST APIs"],
            target_role="Web Developer",
            hours_per_week=15,
            short_goal="Secure a full-time software engineer role at a tech product company.",
        )
        db.add(profile)
        db.commit()
        db.refresh(profile)

        # 4. Generate & Save Plan using template generator (always works offline)
        print("Generating career plan using curated template generator...")
        plan_result = generate_template_plan(profile)
        plan = save_plan(
            db=db,
            user_id=user.id,
            target_role=profile.target_role,
            plan_result=plan_result,
            prompt_version=ROADMAP_PROMPT_VERSION,
            source="template",
        )

        # 5. Mark first 2 steps as done to demonstrate progress tracking
        steps = db.query(PlanStep).filter(PlanStep.plan_id == plan.id).order_by(PlanStep.order_index).all()
        if len(steps) >= 2:
            steps[0].is_done = True
            steps[0].completed_at = datetime.now(timezone.utc)
            steps[1].is_done = True
            steps[1].completed_at = datetime.now(timezone.utc)
            db.commit()

        print("\n" + "=" * 60)
        print("[OK] Demo user seeded successfully!")
        print(f"   Email:    {demo_email}")
        print(f"   Profile:  Year 3 CSE, Target Role: Web Developer")
        print(f"   Plan ID:  {plan.id} ({len(steps)} steps, 2 completed)")
        print("=" * 60 + "\n")


    finally:
        db.close()


if __name__ == "__main__":
    seed_demo_data()
