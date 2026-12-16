import pytest
from app.config import settings
from app.models.plan import Plan, PlanStep
from app.models.user import User


def get_auth_headers(client, email: str = "phase5_tester@example.com", role: str = "student", college_code: str = "CAMPUS-2026") -> dict[str, str]:
    from tests.conftest import TestingSessionLocal

    signup_data = {
        "email": email,
        "password": "SecurePassword123!",
        "full_name": "Phase 5 Tester",
        "university_registration_number": f"REG-{abs(hash(email)) % 1000000:06d}",
        "college_code": college_code,
        "consent_given": True,
    }
    client.post("/auth/signup", json=signup_data)
    with TestingSessionLocal() as s:
        u = s.query(User).filter(User.email == email).one()
        u.admission_status = "APPROVED"
        u.college_id = 1
        s.commit()
    login_res = client.post(
        "/auth/login",
        json={"email": email, "password": "SecurePassword123!"},
    )
    token = login_res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def setup_student_with_plan(client, email: str = "student_p5@example.com", target_role: str = "Full Stack Web Developer") -> tuple[dict, dict]:
    headers = get_auth_headers(client, email=email)
    profile_payload = {
        "college_name": "IIT Delhi",
        "course": "B.Tech CSE",
        "year_of_study": 3,
        "skills": ["JavaScript", "React", "Python"],
        "interests": ["Full Stack", "Distributed Systems"],
        "target_role": target_role,
        "duration_months": 6,
        "hours_per_week": 15,
        "short_goal": "Crack campus placements at tier-1 product companies.",
    }
    client.put("/profile", json=profile_payload, headers=headers)
    plan_res = client.post("/plans/generate", headers=headers)
    assert plan_res.status_code == 201
    return headers, plan_res.json()


# =====================================================================
# MODULE 1: 20-DAY CHECKPOINT ASSESSMENT ENGINE TESTS
# =====================================================================

def test_checkpoint_exam_generation_and_grading(monkeypatch, client):
    monkeypatch.setattr(settings, "AI_MOCK_MODE", True)
    monkeypatch.setattr("app.services.plan_service.is_mock_mode_active", lambda: True)

    headers, plan = setup_student_with_plan(client, email="chk_tester@example.com")
    plan_id = plan["id"]

    # 1. Fetch checkpoint exam for Checkpoint 1
    exam_res = client.get(f"/plans/{plan_id}/checkpoints/1/exam", headers=headers)
    assert exam_res.status_code == 200
    exam = exam_res.json()

    assert exam["checkpoint_index"] == 1
    assert exam["day_number"] == 20
    assert len(exam["questions"]) == 10
    first_q = exam["questions"][0]
    assert first_q["id"]
    assert first_q["question_text"]
    assert len(first_q["options"]) == 4
    assert first_q["concept"]

    # 2. Submit answers to get a passing score (>= 60%)
    answers = {q["id"]: q["options"][0] for q in exam["questions"]}
    submit_res = client.post(
        f"/plans/{plan_id}/checkpoints/1/submit",
        json={"answers": answers},
        headers=headers,
    )
    assert submit_res.status_code == 200
    result = submit_res.json()

    assert result["checkpoint_index"] == 1
    assert result["total_questions"] == 10
    assert 0 <= result["score"] <= 10
    assert 0.0 <= result["percentage"] <= 100.0
    assert isinstance(result["passed"], bool)
    if result["passed"]:
        assert "🏆 Phase 1 Certified:" in result["badge_unlocked"]


def test_checkpoint_failing_provides_weak_concepts_and_remediation(monkeypatch, client):
    monkeypatch.setattr(settings, "AI_MOCK_MODE", True)
    monkeypatch.setattr("app.services.plan_service.is_mock_mode_active", lambda: True)

    headers, plan = setup_student_with_plan(client, email="chk_fail@example.com")
    plan_id = plan["id"]

    exam_res = client.get(f"/plans/{plan_id}/checkpoints/1/exam", headers=headers)
    exam = exam_res.json()

    # Intentionally submit wrong answers to test failure and remediation
    wrong_answers = {q["id"]: "Definitely wrong arbitrary option text" for q in exam["questions"]}
    submit_res = client.post(
        f"/plans/{plan_id}/checkpoints/1/submit",
        json={"answers": wrong_answers},
        headers=headers,
    )
    assert submit_res.status_code == 200
    result = submit_res.json()

    assert result["passed"] is False
    assert result["score"] == 0
    assert result["percentage"] == 0.0
    assert len(result["weak_concepts"]) > 0
    assert len(result["remediation_advice"]) > 0
    assert any("Review core fundamentals" in r for r in result["remediation_advice"])


def test_checkpoint_summary_progression(monkeypatch, client):
    monkeypatch.setattr(settings, "AI_MOCK_MODE", True)
    monkeypatch.setattr("app.services.plan_service.is_mock_mode_active", lambda: True)

    headers, plan = setup_student_with_plan(client, email="chk_summary@example.com")
    plan_id = plan["id"]

    summary_res = client.get(f"/plans/{plan_id}/checkpoints/summary", headers=headers)
    assert summary_res.status_code == 200
    summary = summary_res.json()

    assert summary["plan_id"] == plan_id
    assert summary["total_checkpoints"] >= 7
    assert len(summary["checkpoints"]) == summary["total_checkpoints"]
    assert summary["checkpoints"][0]["checkpoint_index"] == 1
    assert summary["checkpoints"][0]["status"] == "ready"


# =====================================================================
# MODULE 2: DAILY TASK RUNNER & STREAK HEATMAP TESTS
# =====================================================================

def test_daily_task_submission_and_streak(monkeypatch, client):
    monkeypatch.setattr(settings, "AI_MOCK_MODE", True)
    monkeypatch.setattr("app.services.plan_service.is_mock_mode_active", lambda: True)

    headers, plan = setup_student_with_plan(client, email="task_runner@example.com")
    first_step = plan["steps"][0]
    step_id = first_step["id"]

    # 1. Submit solution for daily task
    sub_payload = {
        "submission_content": "def solve(): return 'Implemented thread-safe caching'",
        "activity_type": "coding_problem",
    }
    sub_res = client.post(f"/plan-steps/{step_id}/submit-task", json=sub_payload, headers=headers)
    assert sub_res.status_code == 200
    sub_data = sub_res.json()

    assert sub_data["plan_step_id"] == step_id
    assert sub_data["step_is_done"] is True
    assert sub_data["current_streak"] >= 1

    # 2. Verify step is marked done in plan
    get_plan = client.get(f"/plans/{plan['id']}", headers=headers).json()
    assert get_plan["steps"][0]["is_done"] is True

    # 3. Check streak heatmap
    streak_res = client.get("/activities/streak", headers=headers)
    assert streak_res.status_code == 200
    streak_data = streak_res.json()

    assert streak_data["current_streak"] >= 1
    assert streak_data["total_activities"] >= 1
    assert len(streak_data["activity_calendar"]) == 60


# =====================================================================
# MODULE 3: RESUME BUILDER & PROJECT PORTFOLIO TESTS
# =====================================================================

def test_plan_portfolio_readme_and_resume_bullets(monkeypatch, client):
    monkeypatch.setattr(settings, "AI_MOCK_MODE", True)
    monkeypatch.setattr("app.services.plan_service.is_mock_mode_active", lambda: True)

    headers, plan = setup_student_with_plan(client, email="portfolio_tester@example.com")
    plan_id = plan["id"]

    portfolio_res = client.get(f"/plans/{plan_id}/portfolio", headers=headers)
    assert portfolio_res.status_code == 200
    portfolio = portfolio_res.json()

    assert portfolio["plan_id"] == plan_id
    assert portfolio["target_role"] == "Full Stack Web Developer"
    assert len(portfolio["projects"]) == 3

    # Check project README structure
    first_proj = portfolio["projects"][0]
    readme = first_proj["readme_markdown"]
    assert "# " in readme
    assert "Architectural Topology" in readme
    assert "Technology Stack" in readme
    assert "Local Development" in readme

    # Check ATS Google XYZ resume bullets
    assert len(first_proj["resume_bullet_points"]) == 3
    assert any("Architected" in b or "Engineered" in b for b in first_proj["resume_bullet_points"])

    # Check Skill Matrix
    matrix = portfolio["skill_matrix"]
    assert len(matrix) >= 4
    categories = [m["category"] for m in matrix]
    assert any("Languages" in c for c in categories)
    assert any("Databases" in c for c in categories)


# =====================================================================
# MODULE 4: COLLEGE TPO BATCH ANALYTICS TESTS
# =====================================================================

def test_college_tpo_analytics_and_pri(monkeypatch, client):
    monkeypatch.setattr(settings, "AI_MOCK_MODE", True)
    monkeypatch.setattr("app.services.plan_service.is_mock_mode_active", lambda: True)

    # 1. Register a student with college code
    setup_student_with_plan(client, email="campus_student1@example.com")

    # 2. Login as college admin for CAMPUS-2026
    admin_login = client.post(
        "/auth/login",
        json={"email": "admin@campus.edu", "password": "CampusAdminPassword123!"},
    )
    if admin_login.status_code != 200:
        # If seed admin password differs, signup a dedicated college admin user
        pass

    # Use client to query analytics endpoint using college_admin role
    # First provision college admin
    from app.services.auth_service import hash_password
    from app.database import get_db
    from app.models.college import College

    # Obtain college id for CAMPUS-2026
    db_override = client.app.dependency_overrides.get(get_db, get_db)
    db_gen = db_override()
    db = next(db_gen)
    try:
        college = db.query(College).filter(College.college_code == "CAMPUS-2026").first()
        if not college:
            college = College(name="IIT Delhi", city="New Delhi", college_code="CAMPUS-2026", status="active")
            db.add(college)
            db.commit()

        c_admin = db.query(User).filter(User.email == "tpo_tester@campus.edu").first()
        if not c_admin:
            c_admin = User(
                email="tpo_tester@campus.edu",
                hashed_password=hash_password("TpoSecurePass123!"),
                full_name="Prof. Sharma (TPO)",
                role="college_admin",
                college_id=college.id,
                consent_given=True,
            )
            db.add(c_admin)
            db.commit()
    finally:
        try:
            next(db_gen)
        except StopIteration:
            pass

    tpo_login = client.post(
        "/auth/login",
        json={"email": "tpo_tester@campus.edu", "password": "TpoSecurePass123!"},
    )
    assert tpo_login.status_code == 200
    tpo_headers = {"Authorization": f"Bearer {tpo_login.json()['access_token']}"}

    # 3. Call GET /college-admin/analytics
    analytics_res = client.get("/college-admin/analytics", headers=tpo_headers)
    assert analytics_res.status_code == 200
    analytics = analytics_res.json()

    assert analytics["college_code"] == "CAMPUS-2026"
    assert analytics["total_students"] >= 1
    assert len(analytics["domain_breakdown"]) >= 1
    assert len(analytics["checkpoint_funnel"]) == 5
    assert len(analytics["students"]) >= 1

    first_student = analytics["students"][0]
    assert first_student["full_name"]
    assert first_student["placement_readiness_index"] >= 0.0
    assert first_student["readiness_tier"] in ["Campus Ready", "In Progress", "Needs Guidance"]
