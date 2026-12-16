from unittest.mock import patch
import pytest

from app.ai.base import AIValidationError
from app.config import settings


@pytest.fixture(autouse=True)
def _disable_mock_mode_for_ai_pipeline_unit_tests(monkeypatch):
    """Tests in this file exercise generate_plan's retry/fallback pipeline against mocked GeminiClient."""
    monkeypatch.setattr(settings, "AI_MOCK_MODE", False)
    monkeypatch.setenv("AI_MOCK_MODE", "false")
from app.schemas.plan import (
    PlanResult,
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


SAMPLE_ROLES = RolesAnalysis(
    roles=[
        RoleFit(
            role_name="Full Stack Web Developer",
            fit_level="high",
            reasons=["Strong JavaScript and HTML fundamentals."],
            strengths=["Frontend development", "Component design"],
        ),
        RoleFit(
            role_name="Data Analyst",
            fit_level="medium",
            reasons=["Has Python foundations but needs statistics."],
            strengths=["Scripting and logic"],
        ),
    ]
)

SAMPLE_GAPS = SkillGapsAnalysis(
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

SAMPLE_ROADMAP = Roadmap(
    summary="Personalized 12-week roadmap to build production full-stack engineering skills.",
    total_weeks=12,
    phases=[
        RoadmapPhase(
            name="Phase 1: Backend Architecture",
            goal="Build robust REST APIs with FastAPI.",
            weeks=[1, 2, 3],
            checkpoint_index=1,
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
                RoadmapStep(
                    title="Relational Constraints",
                    description="Implement foreign keys and indexed queries.",
                    estimated_hours=8,
                    type="practice",
                ),
            ],
        ),
        RoadmapPhase(
            name="Phase 2: Authentication & Security",
            goal="Implement secure token auth and role-based access.",
            weeks=[4, 5, 6],
            checkpoint_index=2,
            steps=[
                RoadmapStep(
                    title="JWT Authentication Flow",
                    description="Implement bcrypt hashing and Bearer security.",
                    estimated_hours=8,
                    type="learn",
                ),
                RoadmapStep(
                    title="Session Management",
                    description="Store refresh tokens and build revoke middleware.",
                    estimated_hours=8,
                    type="practice",
                ),
                RoadmapStep(
                    title="Rate Limiting",
                    description="Protect sensitive endpoints against brute force.",
                    estimated_hours=10,
                    type="practice",
                ),
            ],
        ),
        RoadmapPhase(
            name="Phase 3: Production Capstone",
            goal="Deploy and polish full-stack portfolio service.",
            weeks=[7, 8, 9],
            checkpoint_index=3,
            steps=[
                RoadmapStep(
                    title="Frontend Integration",
                    description="Connect React dashboard with authenticated API endpoints.",
                    estimated_hours=8,
                    type="project",
                ),
                RoadmapStep(
                    title="Background Tasks",
                    description="Offload email and report generation asynchronously.",
                    estimated_hours=10,
                    type="project",
                ),
                RoadmapStep(
                    title="Service Layer Pattern",
                    description="Decouple business logic from route handlers.",
                    estimated_hours=6,
                    type="practice",
                ),
            ],
        ),
        RoadmapPhase(
            name="Phase 4: Containerization & CI/CD",
            goal="Containerize backend services and automate test validation.",
            weeks=[10, 11, 12],
            checkpoint_index=4,
            steps=[
                RoadmapStep(
                    title="Dockerization",
                    description="Write multi-stage Dockerfile and docker-compose.",
                    estimated_hours=8,
                    type="practice",
                ),
                RoadmapStep(
                    title="CI/CD Pipeline",
                    description="Configure automated test runs on GitHub Actions.",
                    estimated_hours=8,
                    type="project",
                ),
                RoadmapStep(
                    title="Unit & Integration Tests",
                    description="Write pytest suites for protected routes.",
                    estimated_hours=8,
                    type="project",
                ),
            ],
        ),
    ],
)

SAMPLE_PROJECTS = ProjectSuggestions(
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

SAMPLE_PLAN_RESULT = PlanResult(
    roles_analysis=SAMPLE_ROLES,
    skill_gaps=SAMPLE_GAPS,
    roadmap=SAMPLE_ROADMAP,
    projects=SAMPLE_PROJECTS,
    duration_months=3,
    starting_level="intermediate",
)


def get_auth_headers(client, email: str = "student_plan@example.com") -> dict[str, str]:
    """Helper to register, approve, and login a user, returning Authorization headers."""
    from tests.conftest import TestingSessionLocal
    from app.models.user import User

    signup_data = {
        "email": email,
        "password": "SecurePassword123!",
        "full_name": "Plan Tester",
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
    duration_months: int = 3,
) -> dict:
    payload = {
        "college_name": "BITS Pilani",
        "course": "B.Tech CSE",
        "year_of_study": 3,
        "skills": ["JavaScript", "Python", "HTML"],
        "interests": ["Full Stack", "Distributed Systems"],
        "target_role": target_role,
        "duration_months": duration_months,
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

    if response_schema == PlanResult:
        return SAMPLE_PLAN_RESULT
    elif response_schema == RolesAnalysis:
        return SAMPLE_ROLES
    elif response_schema == SkillGapsAnalysis:
        return SAMPLE_GAPS
    elif response_schema == Roadmap:
        return SAMPLE_ROADMAP
    elif response_schema == ProjectSuggestions:
        return SAMPLE_PROJECTS
    raise ValueError(f"Unexpected schema requested: {response_schema}")


def test_generate_plan_without_profile_fails(client):
    headers = get_auth_headers(client, email="noprofile_plan@example.com")
    res = client.post("/plans/generate", headers=headers)
    assert res.status_code == 400
    assert "complete your student profile" in res.json()["detail"].lower()


@patch("app.ai.gemini_client.GeminiClient.generate_structured", side_effect=mock_generate_structured_success)
def test_generate_plan_success_and_saves_steps(mock_ai, client):
    headers = get_auth_headers(client, email="success_plan@example.com")
    setup_profile(client, headers, target_role="Full Stack Web Developer")

    res = client.post("/plans/generate", headers=headers)
    assert res.status_code == 201
    plan = res.json()

    assert "id" in plan
    assert plan["target_role"] == "Full Stack Web Developer"
    assert "result_json" in plan

    # Verify structured outputs in result_json
    result = plan["result_json"]
    assert "roles_analysis" in result
    assert len(result["roles_analysis"]["roles"]) == 2
    assert "skill_gaps" in result
    assert "roadmap" in result
    assert "projects" in result
    assert len(result["projects"]["projects"]) == 3

    assert mock_ai.call_count == 1  # Verifies SINGLE AI call per plan!

    # Verify steps created and persisted
    assert "steps" in plan
    steps = plan["steps"]
    assert len(steps) == 12  # 3 phases with 4 steps each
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
    assert summary["total_steps"] == 12
    assert summary["completed_steps"] == 0

    # 2. Get plan by ID
    get_res = client.get(f"/plans/{created_id}", headers=headers)
    assert get_res.status_code == 200
    fetched = get_res.json()
    assert fetched["id"] == created_id
    assert len(fetched["steps"]) == 12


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

    # Mastery gate: marking done without any lesson evidence is refused (409)
    # and the step remains not-done. There is no bare "Mark done" bypass.
    res_toggle_1 = client.patch(f"/plan-steps/{step_id}", headers=headers_a)
    assert res_toggle_1.status_code == 409
    assert "lesson" in res_toggle_1.json()["detail"].lower()
    fetched = client.get(f"/plans/{plan_a['id']}", headers=headers_a).json()
    step_after = [s for s in fetched["steps"] if s["id"] == step_id][0]
    assert step_after["is_done"] is False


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
def test_ai_failure_falls_back_to_template_plan_and_persists_steps(mock_ai, client):
    headers = get_auth_headers(client, email="ai_failure_user@example.com")
    setup_profile(client, headers, target_role="Full Stack Web Developer")

    res = client.post("/plans/generate", headers=headers)
    assert res.status_code == 201
    plan = res.json()

    assert plan["source"] == "template"
    assert "steps" in plan
    assert len(plan["steps"]) >= 4
    assert plan["steps"][0]["order_index"] == 1
    assert plan["steps"][0]["is_done"] is False
    assert len(plan["result_json"]["projects"]["projects"]) == 3


def test_get_plan_quota(client):
    headers = get_auth_headers(client, email="quota_user@example.com")
    setup_profile(client, headers)

    quota_res = client.get("/plans/quota", headers=headers)
    assert quota_res.status_code == 200
    data = quota_res.json()
    assert data["used_today"] == 0
    assert data["max_per_day"] == 5
    assert data["remaining"] == 5


def test_generate_plan_direct_call_is_single_ai_call():
    """Verify that plan_service.generate_plan makes exactly one AI call."""
    from unittest.mock import MagicMock
    from app.services.plan_service import generate_plan

    mock_client = MagicMock()
    mock_client.generate_structured.return_value = SAMPLE_PLAN_RESULT
    mock_client.last_token_usage = {
        "prompt_tokens": 450,
        "candidate_tokens": 1200,
        "total_tokens": 1650,
    }

    profile = {
        "college_name": "IIT Bombay",
        "course": "B.Tech",
        "year_of_study": 3,
        "skills": ["Python", "FastAPI"],
        "interests": ["Backend Systems"],
        "target_role": "Full Stack Web Developer",
        "duration_months": 3,
        "hours_per_week": 15,
        "short_goal": "Master backend engineering.",
    }

    plan = generate_plan(profile, ai_client=mock_client)
    assert isinstance(plan, PlanResult)
    assert mock_client.generate_structured.call_count == 1


def test_plain_code_validation_invalid_phase_count_retries_and_falls_back(client):
    """If AI output has phase count that does not match the program duration,
    it retries once, then cleanly falls back to the template plan.
    """
    import copy

    bad_plan = copy.deepcopy(SAMPLE_PLAN_RESULT)
    # 3-month program requires 4 phases, so providing 2 phases triggers validation retry & fallback
    bad_plan.roadmap.phases = bad_plan.roadmap.phases[:2]

    with patch(
        "app.ai.gemini_client.GeminiClient.generate_structured",
        return_value=bad_plan,
    ) as mock_ai:
        headers = get_auth_headers(client, email="phase_retry_user@example.com")
        setup_profile(client, headers, target_role="Full Stack Web Developer")

        res = client.post("/plans/generate", headers=headers)
        assert res.status_code == 201
        plan = res.json()

        assert mock_ai.call_count == 2
        assert plan["source"] == "template"


def test_plain_code_validation_disallowed_url_retries_and_falls_back(client):
    """If AI output contains disallowed external URLs or course platform names,
    it retries once, then cleanly falls back to the template plan.
    """
    import copy

    url_plan = copy.deepcopy(SAMPLE_PLAN_RESULT)
    url_plan.roadmap.phases[0].steps[0].description = (
        "Check out https://coursera.org/learn/fastapi for tutorial basics."
    )

    with patch(
        "app.ai.gemini_client.GeminiClient.generate_structured",
        return_value=url_plan,
    ) as mock_ai:
        headers = get_auth_headers(client, email="url_retry_user@example.com")
        setup_profile(client, headers, target_role="Full Stack Web Developer")

        res = client.post("/plans/generate", headers=headers)
        assert res.status_code == 201
        plan = res.json()

        assert mock_ai.call_count == 2
        assert plan["source"] == "template"


def test_telemetry_logging_privacy_safe(client, caplog):
    """Verify that plan generation logs latency and token usage without personal data or API keys."""
    import logging

    with patch(
        "app.ai.gemini_client.GeminiClient.generate_structured",
        return_value=SAMPLE_PLAN_RESULT,
    ):
        with caplog.at_level(logging.INFO):
            headers = get_auth_headers(client, email="telemetry_user@example.com")
            setup_profile(client, headers, target_role="Full Stack Web Developer")

            res = client.post("/plans/generate", headers=headers)
            assert res.status_code == 201

            log_text = caplog.text
            assert "Plan generation completed in" in log_text
            assert "telemetry_user@example.com" not in log_text


def test_plan_step_curriculum_synchronization(client, db_session):
    """Verify that toggling plan steps automatically synchronizes curriculum progress and dashboard drill."""
    from app.models.curriculum import CurriculumWeek, CurriculumDay

    with patch(
        "app.ai.gemini_client.GeminiClient.generate_structured",
        return_value=SAMPLE_PLAN_RESULT,
    ):
        headers = get_auth_headers(client, email="sync_test_user@example.com")
        profile_data = setup_profile(client, headers, target_role="Full Stack Web Developer")
        domain_id = profile_data["domain_id"]

        # Seed CurriculumWeek and CurriculumDays for this domain in db_session
        week = CurriculumWeek(
            domain_id=domain_id,
            week_number=1,
            title="Web Basics",
            goal="HTML & Web Tools",
            status="published",
        )
        db_session.add(week)
        db_session.flush()

        day1 = CurriculumDay(
            week_id=week.id,
            day_number=1,
            title="Day 1: Web Tools",
            goal="VS Code and Browser",
            estimated_minutes=120,
            status="published",
        )
        day2 = CurriculumDay(
            week_id=week.id,
            day_number=2,
            title="Day 2: HTML Structure",
            goal="Semantic markup",
            estimated_minutes=120,
            status="published",
        )
        day3 = CurriculumDay(
            week_id=week.id,
            day_number=3,
            title="Day 3: Forms and Tables",
            goal="Inputs and forms",
            estimated_minutes=120,
            status="published",
        )
        db_session.add_all([day1, day2, day3])
        db_session.flush()

        # Seed one published concept on Day 1: with the mastery gate, the
        # Day-1 learn step can only be marked done after completing it.
        from app.models.curriculum import Concept as _Concept

        day1_concept = _Concept(
            id="sync_w1d1_c1",
            day_id=day1.id,
            order_index=1,
            title="Web Tools & Browser Setup",
            estimated_minutes=10,
            is_core=True,
            difficulty="basic",
            content_blocks=[],
            status="published",
        )
        db_session.add(day1_concept)
        db_session.commit()

        # 1. Generate plan
        res = client.post("/plans/generate", headers=headers)
        assert res.status_code == 201
        plan = res.json()
        steps = plan["steps"]
        assert len(steps) >= 6

        # 2. Before any step is done, Today's Drill is Week 1 Day 1
        drill_res = client.get("/curriculum/today", headers=headers)
        assert drill_res.status_code == 200
        drill_data = drill_res.json()
        assert drill_data["week_number"] == 1
        assert drill_data["day_number"] == 1

        # 3. Complete Day 1's lesson (mastery evidence), then toggle Step 1
        complete_res = client.post("/curriculum/concepts/sync_w1d1_c1/complete", headers=headers)
        assert complete_res.status_code == 200

        # Toggle Step 1 (order_index=1, HTML concepts)
        step_1_id = steps[0]["id"]
        t1_res = client.patch(f"/plan-steps/{step_1_id}", headers=headers)
        assert t1_res.status_code == 200
        assert t1_res.json()["is_done"] is True

        # Curriculum drill advances to Day 3 (Step 1 maps to Day 2 completed)
        drill_res_2 = client.get("/curriculum/today", headers=headers)
        assert drill_res_2.status_code == 200
        drill_data_2 = drill_res_2.json()
        assert drill_data_2["day_number"] == 3

        # 4. Toggle Step 1 back (undone)
        t2_res = client.patch(f"/plan-steps/{step_1_id}", headers=headers)
        assert t2_res.status_code == 200
        assert t2_res.json()["is_done"] is False

        # Curriculum drill reverts back to Week 1 Day 1
        drill_res_3 = client.get("/curriculum/today", headers=headers)
        assert drill_res_3.status_code == 200
        drill_data_3 = drill_res_3.json()
        assert drill_data_3["week_number"] == 1
        assert drill_data_3["day_number"] == 1


