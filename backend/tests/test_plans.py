from unittest.mock import patch
import pytest

from app.ai.base import AIValidationError
from app.schemas.plan import (
    RolesAnalysis,
    RoleFit,
    SkillGapsAnalysis,
    SkillItem,
    Roadmap,
    RoadmapPhase,
    RoadmapStep,
    ProjectSuggestions,
    ProjectIdea,
)


def get_auth_headers(client, email: str = "student_plan@example.com") -> dict[str, str]:
    """Helper to register and login a user, returning Authorization headers."""
    signup_data = {
        "email": email,
        "password": "SecurePassword123!",
        "full_name": "Plan Tester",
    }
    client.post("/auth/signup", json=signup_data)
    login_res = client.post(
        "/auth/login",
        json={"email": email, "password": "SecurePassword123!"},
    )
    token = login_res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def setup_profile(client, headers: dict[str, str], target_role: str = "Web Developer") -> dict:
    payload = {
        "college_name": "BITS Pilani",
        "course": "B.Tech CSE",
        "year_of_study": 3,
        "skills": ["JavaScript", "Python", "HTML"],
        "interests": ["Full Stack", "Distributed Systems"],
        "target_role": target_role,
        "hours_per_week": 15,
        "short_goal": "Secure a summer software engineering internship.",
    }
    res = client.put("/profile", json=payload, headers=headers)
    assert res.status_code == 200
    return res.json()


def mock_generate_structured_success(*args, **kwargs):
    """Mock dispatcher returning validated Pydantic instances matching the requested schema."""
    response_schema = kwargs.get("response_schema")
    if response_schema is None and args:
        response_schema = args[-1]

    if response_schema == RolesAnalysis:
        return RolesAnalysis(
            roles=[
                RoleFit(
                    role_name="Web Developer",
                    fit_level="high",
                    reasons=["Strong JavaScript and HTML fundamentals."],
                    strengths=["Frontend development", "Component design"],
                ),
                RoleFit(
                    role_name="Data/AI Beginner",
                    fit_level="medium",
                    reasons=["Has Python foundations but needs statistics."],
                    strengths=["Scripting and logic"],
                ),
            ]
        )
    elif response_schema == SkillGapsAnalysis:
        return SkillGapsAnalysis(
            existing_strengths=[
                SkillItem(skill="JavaScript", priority="high", reason="Core web language"),
                SkillItem(skill="Python", priority="medium", reason="Backend scripting"),
            ],
            missing_skills=[
                SkillItem(skill="FastAPI", priority="high", reason="Modern API framework"),
                SkillItem(skill="PostgreSQL", priority="high", reason="Relational persistence"),
            ],
            partial_skills=[
                SkillItem(skill="HTML/CSS", priority="low", reason="Needs responsive layouts"),
            ],
        )
    elif response_schema == Roadmap:
        return Roadmap(
            summary="Personalized 10-week roadmap to build production full-stack engineering skills.",
            total_weeks=10,
            phases=[
                RoadmapPhase(
                    name="Phase 1: Backend Architecture",
                    goal="Build robust REST APIs with FastAPI.",
                    weeks=[1, 2, 3],
                    steps=[
                        RoadmapStep(
                            title="FastAPI CRUD Models",
                            description="Design REST endpoints with Pydantic validation.",
                            estimated_hours=6,
                            type="learn",
                        ),
                        RoadmapStep(
                            title="SQLAlchemy Persistence",
                            description="Configure models and Alembic migrations.",
                            estimated_hours=8,
                            type="practice",
                        ),
                    ],
                ),
                RoadmapPhase(
                    name="Phase 2: Authentication & Capstone",
                    goal="Implement secure auth and complete project.",
                    weeks=[4, 5],
                    steps=[
                        RoadmapStep(
                            title="JWT Authentication Flow",
                            description="Implement bcrypt hashing and Bearer security.",
                            estimated_hours=6,
                            type="project",
                        ),
                    ],
                ),
            ],
        )
    elif response_schema == ProjectSuggestions:
        return ProjectSuggestions(
            projects=[
                ProjectIdea(
                    title="Campus Gear Hub",
                    problem_statement="Peer-to-peer equipment sharing for college labs.",
                    real_world_use_case="Student equipment reservation system.",
                    required_skills=["FastAPI", "SQLAlchemy", "React"],
                    suggested_stack=["FastAPI", "SQLite", "Next.js"],
                    key_features=["Authentication", "Item catalog", "Booking calendar"],
                    milestones=["API setup", "Database schema", "Frontend UI"],
                    why_resume_worthy="Proves full-stack proficiency with relational constraints.",
                ),
                ProjectIdea(
                    title="Real-Time Bus Telemetry",
                    problem_statement="Live college transit tracking with latency compensation.",
                    real_world_use_case="Campus transport fleet management.",
                    required_skills=["Python", "WebSockets", "FastAPI"],
                    suggested_stack=["FastAPI", "Redis/In-Memory", "Leaflet"],
                    key_features=["WebSocket streaming", "Map visualization", "ETA computation"],
                    milestones=["Stream generator", "Frontend map", "ETA engine"],
                    why_resume_worthy="Demonstrates asynchronous streaming and real-time event handling.",
                ),
                ProjectIdea(
                    title="Resume ATS Analyzer",
                    problem_statement="Parsing academic resumes against placement rubrics.",
                    real_world_use_case="Placement preparation diagnostic tool.",
                    required_skills=["Python", "Regex", "Pydantic"],
                    suggested_stack=["Python", "Pydantic", "PyPDF"],
                    key_features=["PDF extraction", "Skill matching", "Score report"],
                    milestones=["Parser setup", "Rubric matcher", "Report generator"],
                    why_resume_worthy="Showcases data parsing, validation, and domain tooling.",
                ),
            ]
        )
    raise ValueError(f"Unexpected schema requested: {response_schema}")


def test_generate_plan_without_profile_fails(client):
    headers = get_auth_headers(client, email="noprofile_plan@example.com")
    res = client.post("/plans/generate", headers=headers)
    assert res.status_code == 400
    assert "complete your student profile" in res.json()["detail"].lower()


@patch("app.ai.gemini_client.GeminiClient.generate_structured", side_effect=mock_generate_structured_success)
def test_generate_plan_success_and_saves_steps(mock_ai, client):
    headers = get_auth_headers(client, email="success_plan@example.com")
    setup_profile(client, headers, target_role="Web Developer")

    res = client.post("/plans/generate", headers=headers)
    assert res.status_code == 201
    plan = res.json()

    assert "id" in plan
    assert plan["target_role"] == "Web Developer"
    assert "result_json" in plan

    # Verify structured outputs in result_json
    result = plan["result_json"]
    assert "roles_analysis" in result
    assert len(result["roles_analysis"]["roles"]) == 2
    assert "skill_gaps" in result
    assert "roadmap" in result
    assert "projects" in result
    assert len(result["projects"]["projects"]) == 3

    # Verify steps created and persisted
    assert "steps" in plan
    steps = plan["steps"]
    assert len(steps) == 3  # 2 steps in phase 1 + 1 step in phase 2
    assert steps[0]["order_index"] == 1
    assert steps[0]["is_done"] is False
    assert steps[0]["completed_at"] is None
    assert steps[0]["title"] == "FastAPI CRUD Models"


@patch("app.ai.gemini_client.GeminiClient.generate_structured", side_effect=mock_generate_structured_success)
def test_list_plans_and_get_by_id(mock_ai, client):
    headers = get_auth_headers(client, email="list_plan@example.com")
    setup_profile(client, headers)

    create_res = client.post("/plans/generate", headers=headers)
    created_id = create_res.json()["id"]

    # 1. List plans
    list_res = client.get("/plans", headers=headers)
    assert list_res.status_code == 200
    summaries = list_res.json()
    assert len(summaries) >= 1
    summary = summaries[0]
    assert summary["id"] == created_id
    assert summary["total_steps"] == 3
    assert summary["completed_steps"] == 0

    # 2. Get plan by ID
    get_res = client.get(f"/plans/{created_id}", headers=headers)
    assert get_res.status_code == 200
    fetched = get_res.json()
    assert fetched["id"] == created_id
    assert len(fetched["steps"]) == 3


@patch("app.ai.gemini_client.GeminiClient.generate_structured", side_effect=mock_generate_structured_success)
def test_user_cannot_access_another_users_plan(mock_ai, client):
    headers_a = get_auth_headers(client, email="owner_plan@example.com")
    headers_b = get_auth_headers(client, email="stranger_plan@example.com")

    setup_profile(client, headers_a)
    setup_profile(client, headers_b)

    # User A creates plan
    plan_a = client.post("/plans/generate", headers=headers_a).json()
    plan_a_id = plan_a["id"]

    # User B attempts to read User A's plan
    res_b = client.get(f"/plans/{plan_a_id}", headers=headers_b)
    assert res_b.status_code == 404
    assert "plan not found" in res_b.json()["detail"].lower()


@patch("app.ai.gemini_client.GeminiClient.generate_structured", side_effect=mock_generate_structured_success)
def test_toggle_plan_step_and_isolation(mock_ai, client):
    headers_a = get_auth_headers(client, email="toggle_a@example.com")
    headers_b = get_auth_headers(client, email="toggle_b@example.com")

    setup_profile(client, headers_a)
    setup_profile(client, headers_b)

    plan_a = client.post("/plans/generate", headers=headers_a).json()
    step_id = plan_a["steps"][0]["id"]

    # User B attempts to toggle User A's step -> 404
    hack_res = client.patch(f"/plan-steps/{step_id}", headers=headers_b)
    assert hack_res.status_code == 404

    # User A toggles their own step -> becomes done
    res_toggle_1 = client.patch(f"/plan-steps/{step_id}", headers=headers_a)
    assert res_toggle_1.status_code == 200
    step_data = res_toggle_1.json()
    assert step_data["is_done"] is True
    assert step_data["completed_at"] is not None

    # User A toggles again -> becomes undone
    res_toggle_2 = client.patch(f"/plan-steps/{step_id}", headers=headers_a)
    assert res_toggle_2.status_code == 200
    step_data_2 = res_toggle_2.json()
    assert step_data_2["is_done"] is False
    assert step_data_2["completed_at"] is None


@patch("app.ai.gemini_client.GeminiClient.generate_structured", side_effect=mock_generate_structured_success)
def test_plan_generation_rate_limit(mock_ai, client):
    headers = get_auth_headers(client, email="rate_limit_user@example.com")
    setup_profile(client, headers)

    # Generate 5 plans (allowed quota)
    for _ in range(5):
        res = client.post("/plans/generate", headers=headers)
        assert res.status_code == 201

    # 6th attempt should be blocked by rate limit dependency
    blocked_res = client.post("/plans/generate", headers=headers)
    assert blocked_res.status_code == 429
    assert "daily plan generation limit reached" in blocked_res.json()["detail"].lower()


@patch("app.ai.gemini_client.GeminiClient.generate_structured", side_effect=AIValidationError("Mocked AI failure"))
def test_ai_failure_returns_friendly_503(mock_ai, client):
    headers = get_auth_headers(client, email="ai_failure_user@example.com")
    setup_profile(client, headers)

    res = client.post("/plans/generate", headers=headers)
    assert res.status_code == 503
    assert res.json()["detail"] == "Our AI is busy, please try again in a minute."
