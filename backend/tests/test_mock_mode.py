import pytest
from app.config import settings


def get_auth_headers(client, email: str = "mock_test@example.com") -> dict[str, str]:
    """Helper to register, approve, and login a user, returning Authorization headers."""
    from tests.conftest import TestingSessionLocal
    from app.models.user import User

    signup_data = {
        "email": email,
        "password": "SecurePassword123!",
        "full_name": "Mock Mode Tester",
        "university_registration_number": f"REG-{abs(hash(email)) % 1000000:06d}",
        "college_code": "CAMPUS-2026",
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


def setup_profile(
    client,
    headers: dict[str, str],
    target_role: str = "Full Stack Web Developer",
    skills: list[str] = None,
    hours_per_week: int = 15,
) -> dict:
    payload = {
        "college_name": "IIT Delhi",
        "course": "B.Tech Computer Science",
        "year_of_study": 3,
        "skills": skills if skills is not None else ["JavaScript", "Python", "React"],
        "interests": ["Full Stack Development", "Distributed Systems"],
        "target_role": target_role,
        "hours_per_week": hours_per_week,
        "short_goal": "Prepare for tier-1 product internships.",
    }
    res = client.put("/profile", json=payload, headers=headers)
    assert res.status_code == 200
    return res.json()


def test_ai_mock_mode_default_is_false():
    """Verify that mock mode is strictly disabled by default."""
    from app.config import Settings
    fresh = Settings(_env_file=None)
    assert fresh.AI_MOCK_MODE is False


def test_mock_mode_generates_full_tailored_plan_for_web_developer(monkeypatch, client):
    """When AI_MOCK_MODE=True, generate plan returns a full, realistic 4-part plan without Gemini."""
    monkeypatch.setattr(settings, "AI_MOCK_MODE", True)
    monkeypatch.setattr("app.services.plan_service.is_mock_mode_active", lambda: True)

    headers = get_auth_headers(client, email="web_student@example.com")
    setup_profile(
        client,
        headers,
        target_role="Full Stack Web Developer",
        skills=["JavaScript", "React", "HTML"],
        hours_per_week=20,
    )

    # Call POST /plans/generate without mocking GeminiClient (AI_MOCK_MODE handles it)
    res = client.post("/plans/generate", headers=headers)
    assert res.status_code == 201
    plan = res.json()

    assert plan["target_role"] == "Full Stack Web Developer"
    assert "result_json" in plan

    result = plan["result_json"]

    # 1. Roles Analysis
    assert "roles_analysis" in result
    roles = result["roles_analysis"]["roles"]
    assert len(roles) == 2
    role_names = [r["role_name"] for r in roles]
    assert "Full Stack Web Developer" in role_names
    assert "Data Analyst" in role_names
    web_role = next(r for r in roles if r["role_name"] == "Full Stack Web Developer")
    assert web_role["fit_level"] in ["high", "medium"]
    assert len(web_role["reasons"]) >= 2
    assert len(web_role["strengths"]) >= 1

    # 2. Skill Gaps
    assert "skill_gaps" in result
    gaps = result["skill_gaps"]
    assert len(gaps["existing_strengths"]) >= 1
    assert any("JavaScript" in s["skill"] for s in gaps["existing_strengths"])
    assert len(gaps["missing_skills"]) >= 2
    assert any(s["priority"] == "high" for s in gaps["missing_skills"])
    assert len(gaps["partial_skills"]) >= 1

    # 3. Roadmap
    assert "roadmap" in result
    roadmap = result["roadmap"]
    assert roadmap["total_weeks"] >= 8
    assert len(roadmap["phases"]) >= 3
    total_steps = sum(len(p["steps"]) for p in roadmap["phases"])
    assert total_steps >= 6
    # Check that steps have realistic pacing and types
    for phase in roadmap["phases"]:
        assert len(phase["steps"]) >= 2
        for s in phase["steps"]:
            assert s["type"] in ["learn", "practice", "project"]
            assert 1 <= s["estimated_hours"] <= 20

    # 4. Project Suggestions
    assert "projects" in result
    projects = result["projects"]["projects"]
    assert len(projects) == 3
    for p in projects:
        assert p["title"]
        assert p["problem_statement"]
        assert p["real_world_use_case"]
        assert len(p["required_skills"]) >= 1
        assert len(p["suggested_stack"]) >= 1
        assert len(p["key_features"]) >= 2
        assert len(p["milestones"]) >= 2
        assert p["why_resume_worthy"]

    # 5. Persisted Plan Steps in DB
    assert "steps" in plan
    assert len(plan["steps"]) == total_steps
    assert plan["steps"][0]["is_done"] is False
    assert plan["steps"][0]["order_index"] == 1

    # 6. Mastery gate: steps cannot be toggled done without lesson evidence
    first_step_id = plan["steps"][0]["id"]
    toggle_res = client.patch(f"/plan-steps/{first_step_id}", headers=headers)
    assert toggle_res.status_code == 409
    assert "lesson" in toggle_res.json()["detail"].lower()


def test_mock_mode_generates_full_plan_for_data_ai_beginner(monkeypatch, client):
    """When AI_MOCK_MODE=True, generates a plan tailored for Data Analyst."""
    monkeypatch.setattr(settings, "AI_MOCK_MODE", True)
    monkeypatch.setattr("app.services.plan_service.is_mock_mode_active", lambda: True)

    headers = get_auth_headers(client, email="data_student@example.com")
    setup_profile(
        client,
        headers,
        target_role="Data Analyst",
        skills=["Python", "SQL", "Statistics"],
        hours_per_week=12,
    )

    res = client.post("/plans/generate", headers=headers)
    assert res.status_code == 201
    plan = res.json()

    assert plan["target_role"] == "Data Analyst"
    result = plan["result_json"]

    # Roles
    data_role = next(r for r in result["roles_analysis"]["roles"] if r["role_name"] == "Data Analyst")
    assert data_role["fit_level"] == "high"

    # Skill gaps reflect data track
    missing_names = [s["skill"] for s in result["skill_gaps"]["missing_skills"]]
    assert any("Pandas" in name or "ML" in name or "SQL" in name for name in missing_names)

    # Roadmap reflects data track
    phase_names = [p["name"] for p in result["roadmap"]["phases"]]
    assert any("Data" in name or "Machine Learning" in name for name in phase_names)

    # Projects reflect data track
    project_titles = [p["title"] for p in result["projects"]["projects"]]
    assert any("Analytics" in t or "RAG" in t or "Forecaster" in t for t in project_titles)


def test_mock_mode_never_runs_when_disabled(monkeypatch, client):
    """When AI_MOCK_MODE=False and API key is missing or invalid, it does NOT use mock mode."""
    monkeypatch.setattr(settings, "AI_MOCK_MODE", False)
    monkeypatch.setattr("app.services.plan_service.is_mock_mode_active", lambda: False)
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "")

    headers = get_auth_headers(client, email="disabled_mock@example.com")
    setup_profile(client, headers)

    # Direct generate_plan attempts Gemini and fails with AIServiceError when mock mode is off
    from app.services.plan_service import generate_plan
    from app.ai.base import AIServiceError
    with pytest.raises(AIServiceError):
        generate_plan({"target_role": "Full Stack Web Developer"})

    # POST /plans/generate falls back cleanly to the curated template plan (source="template")
    res = client.post("/plans/generate", headers=headers)
    assert res.status_code == 201
    assert res.json()["source"] == "template"

