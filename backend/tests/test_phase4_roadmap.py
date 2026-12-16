import pytest
from unittest.mock import patch
from app.ai.base import AIValidationError
from app.ai.template_generator import generate_template_plan
from app.services.plan_service import validate_plan_result, generate_and_save_plan
from app.models.user import User
from app.models.profile import Profile
from app.models.diagnostic_test import DiagnosticTest
from app.models.question import TestSet
from app.models.domain import Domain
from app.schemas.plan import (
    PlanResult,
    Roadmap,
    RoadmapPhase,
    RoadmapStep,
    RolesAnalysis,
    RoleFit,
    SkillGapsAnalysis,
    SkillItem,
    ProjectSuggestions,
    ProjectIdea,
)


def _build_dummy_roles(role_name: str) -> RolesAnalysis:
    return RolesAnalysis(
        roles=[
            RoleFit(
                role_name=role_name,
                fit_level="high",
                reasons=["Profile matches core track prerequisites."],
                strengths=["Analytical problem solving", "Core algorithms"],
            )
        ]
    )


def _build_dummy_gaps() -> SkillGapsAnalysis:
    return SkillGapsAnalysis(
        existing_strengths=[
            SkillItem(skill="Syntax & Fundamentals", priority="high", reason="Mastered"),
        ],
        missing_skills=[
            SkillItem(skill="Production Architecture", priority="high", reason="Needs mastery"),
        ],
        partial_skills=[
            SkillItem(skill="Testing & Automation", priority="medium", reason="Needs practice"),
        ],
    )


def _build_dummy_projects() -> ProjectSuggestions:
    return ProjectSuggestions(
        projects=[
            ProjectIdea(
                title="Distributed Task Processing Platform",
                problem_statement="Reliable background task execution across worker pools.",
                real_world_use_case="Enterprise event-driven job distribution.",
                required_skills=["Architecture", "Databases", "Concurrency"],
                suggested_stack=["FastAPI", "PostgreSQL", "Docker"],
                key_features=["Job scheduling", "Idempotency", "Metrics dashboard"],
                milestones=["Schema design", "Worker pool", "Failure recovery"],
                why_resume_worthy="Demonstrates concurrent system design.",
            ),
            ProjectIdea(
                title="Event Streaming Metric Pipeline",
                problem_statement="High throughput metric ingestion and processing.",
                real_world_use_case="Real-time IoT data aggregation.",
                required_skills=["Streams", "Partitioning", "Metrics"],
                suggested_stack=["Python", "FastAPI", "Prometheus"],
                key_features=["Buffer queues", "Time-series charts"],
                milestones=["Streaming ingestion", "Window aggregation"],
                why_resume_worthy="Production-grade distributed pipelines.",
            ),
            ProjectIdea(
                title="Secure Identity Gateway",
                problem_statement="Multi-tenant role-based access token broker.",
                real_world_use_case="Federated auth across distributed services.",
                required_skills=["OAuth2", "Cryptography", "FastAPI"],
                suggested_stack=["FastAPI", "PostgreSQL", "Bcrypt"],
                key_features=["JWT rotation", "Revocation list"],
                milestones=["Auth flow", "Audit logging"],
                why_resume_worthy="Core backend security foundation.",
            ),
        ]
    )


def get_auth_headers(client, email: str = "p4_tester@example.com") -> dict[str, str]:
    from tests.conftest import TestingSessionLocal
    from app.models.user import User

    signup_data = {
        "email": email,
        "password": "SecurePassword123!",
        "full_name": "Phase4 Tester",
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


def setup_profile(client, headers: dict[str, str], target_role: str = "Java Developer", duration_months: int = 6):
    payload = {
        "college_name": "Demo College",
        "course": "B.Tech Computer Science",
        "year_of_study": 3,
        "target_role": target_role,
        "duration_months": duration_months,
        "skills": ["Java", "OOP"],
        "interests": ["Backend Systems"],
        "hours_per_week": 15,
        "short_goal": "Master enterprise backend engineering.",
    }
    res = client.put("/profile", json=payload, headers=headers)
    assert res.status_code == 200
    return res.json()


def test_template_generator_3_month_structure():
    """Verify 3-month roadmap produces 4 phases, 12 weeks, and 4 checkpoints on days 20, 40, 60, 80."""
    profile_data = {
        "target_role": "Python Developer",
        "duration_months": 3,
        "starting_level": "beginner",
    }
    plan_result = generate_template_plan(profile_data)
    assert plan_result.duration_months == 3
    assert plan_result.starting_level == "beginner"
    assert len(plan_result.roadmap.phases) == 4
    assert plan_result.roadmap.total_weeks == 12
    assert plan_result.checkpoint_schedule is not None
    assert len(plan_result.checkpoint_schedule) == 4

    expected_days = [20, 40, 60, 80]
    for i, cp in enumerate(plan_result.checkpoint_schedule):
        assert cp.checkpoint_index == i + 1
        assert cp.day_number == expected_days[i]
        assert len(cp.target_concepts) > 0
        assert cp.phase_name is not None


def test_template_generator_6_month_structure():
    """Verify 6-month roadmap produces 9 phases, 24 weeks, and 9 checkpoints."""
    profile_data = {
        "target_role": "Java Developer",
        "duration_months": 6,
        "starting_level": "intermediate",
    }
    plan_result = generate_template_plan(profile_data)
    assert plan_result.duration_months == 6
    assert plan_result.starting_level == "intermediate"
    assert len(plan_result.roadmap.phases) == 9
    assert plan_result.roadmap.total_weeks == 24
    assert plan_result.checkpoint_schedule is not None
    assert len(plan_result.checkpoint_schedule) == 9

    expected_days = [20, 40, 60, 80, 100, 120, 140, 160, 180]
    for i, cp in enumerate(plan_result.checkpoint_schedule):
        assert cp.checkpoint_index == i + 1
        assert cp.day_number == expected_days[i]
        assert len(cp.target_concepts) > 0


def test_template_generator_all_domains():
    """Verify all 4 domains generate valid template plans that pass validation for 3m and 6m."""
    domains = [
        "Java Developer",
        "Python Developer",
        "Full Stack Web Developer",
        "Data Analyst",
    ]
    for dom in domains:
        for dur in [3, 6]:
            profile_data = {
                "target_role": dom,
                "duration_months": dur,
                "starting_level": "intermediate",
            }
            plan_result = generate_template_plan(profile_data)
            expected_phases = 4 if dur == 3 else 9
            assert len(plan_result.roadmap.phases) == expected_phases
            # Must pass plain-code validation
            is_valid, reason = validate_plan_result(plan_result, profile_data)
            assert is_valid, f"Validation failed for {dom} ({dur}m): {reason}"


def test_plain_code_validation_phase_count_mismatch():
    """Validator must reject plans where phase count doesn't match duration."""
    plan_result = generate_template_plan({
        "target_role": "Python Developer",
        "duration_months": 3,
    })

    # A 3-month plan should have 4 phases. If profile says 6 months, it must fail validation.
    is_valid, reason = validate_plan_result(plan_result, {"duration_months": 6, "target_role": "Python Developer"})
    assert not is_valid
    assert "Expected exactly 9 phases" in reason

    # A 6-month plan should have 9 phases. If profile says 3 months, it must fail validation.
    plan_6m = generate_template_plan({
        "target_role": "Python Developer",
        "duration_months": 6,
    })
    is_valid_3m, reason_3m = validate_plan_result(plan_6m, {"duration_months": 3, "target_role": "Python Developer"})
    assert not is_valid_3m
    assert "Expected exactly 4 phases" in reason_3m


def test_plain_code_validation_prohibited_urls():
    """Validator must reject external URLs or tutorial links in step descriptions."""
    plan_result = generate_template_plan({
        "target_role": "Python Developer",
        "duration_months": 3,
    })
    plan_result.roadmap.phases[0].steps[0].description += " Check out https://udemy.com/python-course for tutorials."

    is_valid, reason = validate_plan_result(plan_result, {"duration_months": 3, "target_role": "Python Developer"})
    assert not is_valid
    assert "disallowed external link or course mention" in reason


def test_plain_code_validation_unrealistic_salary_claims():
    """Validator must reject plans promising guaranteed jobs or packages."""
    plan_result = generate_template_plan({
        "target_role": "Python Developer",
        "duration_months": 3,
    })
    plan_result.roadmap.summary += " This program comes with a 15 LPA guaranteed placement!"

    is_valid, reason = validate_plan_result(plan_result, {"duration_months": 3, "target_role": "Python Developer"})
    assert not is_valid
    assert "disallowed salary or job guarantee claim" in reason


def test_plain_code_validation_core_concepts_coverage():
    """Validator must reject plans that omit foundational domain concepts."""
    phases = [
        RoadmapPhase(
            name=f"Phase {i}",
            goal="Generic goal",
            weeks=[i * 3 + 1, i * 3 + 2, i * 3 + 3],
            checkpoint_index=i + 1,
            steps=[
                RoadmapStep(
                    title="Generic Concept",
                    description="Study generic things and abstract components.",
                    estimated_hours=10,
                    type="learn",
                ),
                RoadmapStep(
                    title="Generic Practice",
                    description="Practice solving generic puzzles.",
                    estimated_hours=10,
                    type="practice",
                ),
            ],
        )
        for i in range(4)
    ]
    invalid_plan = PlanResult(
        roles_analysis=_build_dummy_roles("Python Developer"),
        skill_gaps=_build_dummy_gaps(),
        roadmap=Roadmap(
            summary="Generic roadmap with no domain-specific skills.",
            total_weeks=12,
            phases=phases,
        ),
        projects=_build_dummy_projects(),
        duration_months=3,
    )

    core_skills = ["FastAPI", "Django", "SQLAlchemy", "Asyncio"]
    is_valid, reason = validate_plan_result(
        invalid_plan,
        {"duration_months": 3, "target_role": "Python Developer"},
        domain_core_skills=core_skills,
    )
    assert not is_valid
    assert "fails core concept coverage" in reason


def test_generate_and_save_plan_with_diagnostic_starting_level(db_session):
    """Verify generate_and_save_plan integrates diagnostic test level and duration."""
    # 1. Create user
    user = User(
        email="p4_level_tester@example.com",
        hashed_password="hashed_pw",
        full_name="Level Tester",
        role="student",
        college_id=1,
    )
    db_session.add(user)
    db_session.flush()

    # 2. Setup profile with duration 3
    profile = Profile(
        user_id=user.id,
        college_name="Demo College",
        course="B.Tech Computer Science",
        year_of_study=4,
        target_role="Full Stack Web Developer",
        duration_months=3,
        hours_per_week=15,
        onboarding_completed=True,
    )
    db_session.add(profile)
    db_session.flush()

    # 3. Add domain and completed diagnostic test with intermediate level
    domain = Domain(name="Full Stack Web Developer Track", description="Track for tests")
    db_session.add(domain)
    db_session.flush()

    test_set = TestSet(domain_id=domain.id, name="Full Stack Web Test Set", version=1, status="active")
    db_session.add(test_set)
    db_session.flush()

    from datetime import datetime, timezone

    diag = DiagnosticTest(
        user_id=user.id,
        domain_id=domain.id,
        test_set_id=test_set.id,
        random_seed=42,
        total_questions=30,
        score=19,
        percentage=63.3,
        starting_level="intermediate",
        is_completed=True,
        completed_at=datetime.now(timezone.utc),
        skill_scores={"React": 80.0, "Node.js": 50.0, "CSS": 40.0},
    )
    db_session.add(diag)
    profile.domain_id = domain.id
    db_session.commit()

    # 4. Generate plan in mock mode
    with patch("app.config.settings.AI_MOCK_MODE", True):
        plan = generate_and_save_plan(db_session, user, profile)

    assert plan.duration_months == 6
    assert plan.starting_level == "intermediate"
    assert plan.checkpoint_schedule is not None
    assert len(plan.checkpoint_schedule) == 9
    assert len(plan.steps) > 0
    for step in plan.steps:
        assert step.checkpoint_index is not None
        assert 1 <= step.checkpoint_index <= 9


def test_api_plan_endpoints_next_checkpoint(client):
    """Verify /plans/generate and /plans/{id} return next_checkpoint and duration metadata."""
    headers = get_auth_headers(client, email="api_next_cp@example.com")
    setup_profile(client, headers, target_role="Java Developer", duration_months=6)

    with patch("app.config.settings.AI_MOCK_MODE", True):
        res = client.post("/plans/generate", headers=headers)
        assert res.status_code == 201
        data = res.json()
        assert data["duration_months"] == 6
        assert "checkpoint_schedule" in data
        assert len(data["checkpoint_schedule"]) == 9
        assert data["next_checkpoint"] is not None
        assert data["next_checkpoint"]["checkpoint_index"] == 1
        assert data["next_checkpoint"]["day_number"] == 20

        plan_id = data["id"]
        # Fetch single plan
        get_res = client.get(f"/plans/{plan_id}", headers=headers)
        assert get_res.status_code == 200
        get_data = get_res.json()
        assert get_data["duration_months"] == 6
        assert get_data["next_checkpoint"] is not None
        assert get_data["next_checkpoint"]["checkpoint_index"] == 1
        assert "roadmap_pattern" in get_data


def test_score_based_roadmap_pattern_routing(db_session):
    """Verifies that score >= 50% assigns Pattern 1 (Mastery) and score < 50% or None assigns Pattern 2 (Foundation)."""
    from datetime import datetime, timezone

    # 1. High score user (>= 50%) -> pattern_1
    user_high = User(
        email="high_scorer@example.com",
        hashed_password="fakehash",
        full_name="High Scorer",
        role="student",
        consent_given=True,
    )
    db_session.add(user_high)
    db_session.flush()

    domain = Domain(name="Java Track", description="Java")
    db_session.add(domain)
    db_session.flush()

    profile_high = Profile(
        user_id=user_high.id,
        college_name="IIT",
        course="B.Tech CS",
        year_of_study=3,
        target_role="Java Developer",
        duration_months=3,
        domain_id=domain.id,
        hours_per_week=15,
        onboarding_completed=True,
    )
    db_session.add(profile_high)
    db_session.flush()

    test_set = TestSet(domain_id=domain.id, name="Java TS", version=1, status="active")
    db_session.add(test_set)
    db_session.flush()

    diag_high = DiagnosticTest(
        user_id=user_high.id,
        domain_id=domain.id,
        test_set_id=test_set.id,
        random_seed=12,
        total_questions=30,
        score=22,
        percentage=73.3,
        starting_level="intermediate",
        is_completed=True,
        completed_at=datetime.now(timezone.utc),
    )
    db_session.add(diag_high)
    db_session.commit()

    with patch("app.config.settings.AI_MOCK_MODE", True):
        plan_high = generate_and_save_plan(db_session, user_high, profile_high)

    assert plan_high.roadmap_pattern == "pattern_1"
    assert plan_high.result_json["roadmap_pattern"] == "pattern_1"
    assert "Pattern 1" in plan_high.result_json["roadmap"]["summary"]
    assert len(plan_high.result_json["roadmap"]["phases"]) == 7

    # 2. Low score user (< 50%) -> pattern_2
    user_low = User(
        email="low_scorer@example.com",
        hashed_password="fakehash",
        full_name="Low Scorer",
        role="student",
        consent_given=True,
    )
    db_session.add(user_low)
    db_session.flush()

    profile_low = Profile(
        user_id=user_low.id,
        college_name="NIT",
        course="B.Tech CS",
        year_of_study=2,
        target_role="Python Developer",
        duration_months=6,
        domain_id=domain.id,
        hours_per_week=15,
        onboarding_completed=True,
    )
    db_session.add(profile_low)
    db_session.flush()

    diag_low = DiagnosticTest(
        user_id=user_low.id,
        domain_id=domain.id,
        test_set_id=test_set.id,
        random_seed=15,
        total_questions=30,
        score=11,
        percentage=36.7,
        starting_level="beginner",
        is_completed=True,
        completed_at=datetime.now(timezone.utc),
    )
    db_session.add(diag_low)
    db_session.commit()

    with patch("app.config.settings.AI_MOCK_MODE", True):
        plan_low = generate_and_save_plan(db_session, user_low, profile_low)

    assert plan_low.roadmap_pattern == "pattern_2"
    assert plan_low.result_json["roadmap_pattern"] == "pattern_2"
    assert "Pattern 2" in plan_low.result_json["roadmap"]["summary"]
    assert len(plan_low.result_json["roadmap"]["phases"]) == 9


def test_dual_pattern_template_all_domains_and_durations():
    """Verify deterministic generation for all 4 domains across 3M/6M and both pattern tiers."""
    domains = ["Java Developer", "Python Developer", "Full Stack Web Developer", "Data Analyst"]
    for domain in domains:
        for duration in (3, 6):
            # High score -> Pattern 1
            p1 = generate_template_plan({
                "target_role": domain,
                "duration_months": duration,
                "diagnostic_score": 75.0,
            })
            assert p1.roadmap_pattern == "pattern_1"
            assert len(p1.roadmap.phases) == (4 if duration == 3 else 9)
            assert len(p1.projects.projects) == 3

            # Low score -> Pattern 2
            p2 = generate_template_plan({
                "target_role": domain,
                "duration_months": duration,
                "diagnostic_score": 40.0,
            })
            assert p2.roadmap_pattern == "pattern_2"
            assert len(p2.roadmap.phases) == (4 if duration == 3 else 9)
            assert len(p2.projects.projects) == 3


def test_dynamic_duration_min_5_months_and_step_tasks():
    """Verify calibrated durations are >= 5 months and steps include Theory Q&A and Coding Challenges."""
    from app.ai.template_generator import DOMAIN_TRACK_SPECS, get_domain_track_spec

    # 1. Full Stack Web Developer: Pattern 1 = 6M (9 phases), Pattern 2 = 8M (12 phases)
    spec_web_p1 = get_domain_track_spec("Full Stack Web Developer", "pattern_1")
    assert spec_web_p1["duration_months"] == 6
    assert spec_web_p1["phases"] == 9

    spec_web_p2 = get_domain_track_spec("Full Stack Web Developer", "pattern_2")
    assert spec_web_p2["duration_months"] == 8
    assert spec_web_p2["phases"] == 12

    # 2. Java Developer: Pattern 1 = 5M (7 phases), Pattern 2 = 7M (10 phases)
    spec_java_p1 = get_domain_track_spec("Java Developer", "pattern_1")
    assert spec_java_p1["duration_months"] == 5
    assert spec_java_p1["phases"] == 7

    spec_java_p2 = get_domain_track_spec("Java Developer", "pattern_2")
    assert spec_java_p2["duration_months"] == 7
    assert spec_java_p2["phases"] == 10

    # 3. Verify generated Full Stack 8M plan has 12 phases and Theory Q&A / Coding Challenges
    plan_fs = generate_template_plan({
        "target_role": "Full Stack Web Developer",
        "diagnostic_score": 42.0,  # Pattern 2
    })
    assert plan_fs.duration_months == 8
    assert len(plan_fs.roadmap.phases) == 12
    assert len(plan_fs.checkpoint_schedule) == 12

    # Check step duality on Phase 1
    p1_steps = plan_fs.roadmap.phases[0].steps
    learn_steps = [s for s in p1_steps if s.type == "learn"]
    practice_steps = [s for s in p1_steps if s.type == "practice"]

    assert len(learn_steps) > 0
    assert learn_steps[0].theory_question is not None
    assert learn_steps[0].theory_answer is not None

    assert len(practice_steps) > 0
    assert practice_steps[0].coding_problem is not None



