from datetime import datetime, timezone
from app.database import SessionLocal
from app.models.user import User
from app.models.profile import Profile
from app.models.plan import Plan, PlanStep
from app.models.college import College
from app.services.auth_service import hash_password

def seed_demo_users():
    db = SessionLocal()
    college = db.query(College).first()
    college_id = college.id if college else 1

    accounts = [
        ("admin@opportunity.ai", "OpportunityAI Head Admin", "Admin@123456", "head_admin", None, None),
        ("college.admin@opportunity.ai", "Demo College Admin", "Admin@123456", "college_admin", college_id, None),
        ("student1@opportunity.ai", "Aarav Sharma", "Student@123", "student", college_id, "Full Stack Web Developer"),
        ("student2@opportunity.ai", "Priya Patel", "Student@123", "student", college_id, "Full Stack Web Developer"),
        ("student3@opportunity.ai", "Rohan Verma", "Student@123", "student", college_id, "Full Stack Web Developer"),
        ("student4@opportunity.ai", "Ananya Singh", "Student@123", "student", college_id, "Full Stack Web Developer"),
        ("student5@opportunity.ai", "Vikram Malhotra", "Student@123", "student", college_id, "Full Stack Web Developer"),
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
