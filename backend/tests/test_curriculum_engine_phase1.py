import pytest
from datetime import datetime, timezone
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.models.college import College
from app.models.domain import Domain
from app.models.curriculum import (
    CurriculumWeek,
    CurriculumDay,
    Concept,
    QuickCheckQuestion,
    DayTask,
    TaskHint,
    StudentTaskAttempt,
    StudentReflection,
)
from app.models.plan import Plan, PlanStep
from app.models.user import User
from app.models.profile import Profile
from app.services.curriculum_assembly_service import (
    assemble_curriculum_roadmap,
    assemble_full_plan,
    migrate_legacy_plan,
    get_target_weeks_for_duration,
    get_start_week_for_level,
)
from scripts.validate_curriculum import validate_curriculum_data


# ============================================================================
# 1. ASSEMBLY TESTS (Levels & Durations)
# ============================================================================

def test_assembly_durations(db_session: Session):
    """Verifies that roadmaps assembled for 3M, 6M, and 8M durations match 13, 26, and 34 weeks."""
    assert get_target_weeks_for_duration(3) == 13
    assert get_target_weeks_for_duration(6) == 26
    assert get_target_weeks_for_duration(8) == 34

    roadmap_3m = assemble_curriculum_roadmap(
        db=db_session,
        domain_id=2,
        domain_name="Python Developer",
        starting_level="beginner",
        duration_months=3,
        allow_draft=True,
    )
    assert roadmap_3m.total_weeks == 13
    assert len(roadmap_3m.phases) == 13

    roadmap_6m = assemble_curriculum_roadmap(
        db=db_session,
        domain_id=2,
        domain_name="Python Developer",
        starting_level="beginner",
        duration_months=6,
        allow_draft=True,
    )
    assert roadmap_6m.total_weeks == 26
    assert len(roadmap_6m.phases) == 26

    roadmap_8m = assemble_curriculum_roadmap(
        db=db_session,
        domain_id=2,
        domain_name="Python Developer",
        starting_level="beginner",
        duration_months=8,
        allow_draft=True,
    )
    assert roadmap_8m.total_weeks == 34
    assert len(roadmap_8m.phases) == 34


def test_assembly_starting_levels(db_session: Session):
    """Verifies that starting levels configure the correct start week offsets:
    beginner -> 1, beginner_plus -> 5, intermediate -> 10, advanced -> 18.
    """
    assert get_start_week_for_level("beginner") == 1
    assert get_start_week_for_level("beginner_plus") == 5
    assert get_start_week_for_level("intermediate") == 10
    assert get_start_week_for_level("advanced") == 18

    # Assemble beginner track
    rm_beg = assemble_curriculum_roadmap(
        db=db_session,
        domain_id=2,
        domain_name="Python Developer",
        starting_level="beginner",
        duration_months=3,
        allow_draft=True,
    )
    assert "Week 1" in rm_beg.phases[0].name

    # Assemble intermediate track
    rm_int = assemble_curriculum_roadmap(
        db=db_session,
        domain_id=2,
        domain_name="Python Developer",
        starting_level="intermediate",
        duration_months=3,
        allow_draft=True,
    )
    assert "Week 10" in rm_int.phases[0].name


def test_assemble_full_plan_structure(db_session: Session):
    """Verifies that assemble_full_plan produces a complete, schema-compliant PlanResult."""
    profile_dict = {
        "target_role": "Python Developer",
        "duration_months": 6,
        "starting_level": "beginner",
        "diagnostic_score": 75.0,
    }
    plan_result = assemble_full_plan(
        db=db_session,
        profile_dict=profile_dict,
        domain_id=2,
        allow_draft=True,
    )
    assert plan_result.duration_months == 6
    assert plan_result.roadmap.total_weeks == 26
    assert len(plan_result.projects.projects) == 3
    assert len(plan_result.roles_analysis.roles) >= 1
    assert len(plan_result.skill_gaps.missing_skills) >= 1
    assert len(plan_result.checkpoint_schedule) >= 3


# ============================================================================
# 2. VALIDATION FAILURES (Strict Validation Rules)
# ============================================================================

def test_validator_detects_urls():
    """Rule 1: External URLs, website links, or course platforms are forbidden."""
    bad_week = {
        "week_number": 1,
        "title": "Bad Week",
        "goal": "Check https://www.coursera.org for tutorials.",
        "days": [],
    }
    _, errors, _, _ = validate_curriculum_data(bad_week)
    assert any("URL" in err and "coursera.org" in err for err in errors)


def test_validator_detects_program_block_missing_output():
    """Rule 4: Program blocks must have code, expected_output, and step explanations."""
    bad_week = {
        "week_number": 1,
        "title": "Bad Program Week",
        "goal": "Test program validations.",
        "days": [
            {
                "day_number": 1,
                "title": "Day 1",
                "goal": "Learn loops",
                "prepare_items": ["Laptop"],
                "recap_questions": [{"question": "Q?", "answer": "A"}],
                "concepts": [
                    {
                        "id": "c1",
                        "title": "Loops",
                        "estimated_minutes": 8,
                        "content_blocks": [
                            {
                                "type": "program",
                                "title": "For loop",
                                "goal": "Demonstrate iteration",
                                "code": "for i in range(3): print(i)",
                                "expected_output": "",  # Empty output!
                                "steps": [],
                            }
                        ],
                        "quick_checks": [
                            {"question": "Q?", "options": ["A", "B", "C", "D"], "correct_option_index": 0, "explanation": "Exp"}
                        ],
                    }
                ],
                "tasks": [
                    {
                        "task_key": "t1",
                        "task_type": "write_code",
                        "title": "Task 1",
                        "statement": "Write code",
                        "requires_concepts": ["c1"],
                        "verification_criteria": "Works",
                        "starter_code": "x = 1",
                        "reference_solution": "x = 1",
                        "hints": [{"hint_level": 1, "content": "Hint 1"}],
                    }
                ],
            }
        ],
    }
    _, errors, _, _ = validate_curriculum_data(bad_week)
    assert any("expected_output" in err or "schema error" in err for err in errors)


def test_validator_detects_invalid_task_requires_concepts():
    """Rule 5: DayTask requires_concepts must be a subset of that day's concept IDs."""
    bad_week = {
        "week_number": 1,
        "title": "Bad Requires Week",
        "goal": "Test task concept subset rule.",
        "days": [
            {
                "day_number": 1,
                "title": "Day 1",
                "goal": "Learn variables",
                "prepare_items": ["Laptop"],
                "recap_questions": [{"question": "Q?", "answer": "A"}],
                "concepts": [
                    {
                        "id": "c_known",
                        "title": "Variables",
                        "estimated_minutes": 8,
                        "visual_waived": True,
                        "visual_waived_reason": "Simple definition.",
                        "content_blocks": [{"type": "points", "items": [{"text": "Variables store data"}]}],
                        "quick_checks": [
                            {"question": "Q?", "options": ["A", "B", "C", "D"], "correct_option_index": 0, "explanation": "Exp"}
                        ],
                    }
                ],
                "tasks": [
                    {
                        "task_key": "t1",
                        "task_type": "write_code",
                        "title": "Task 1",
                        "statement": "Write code",
                        "requires_concepts": ["c_known", "c_unknown_xyz"],  # c_unknown_xyz does not exist!
                        "verification_criteria": "Works",
                        "starter_code": "x = 1",
                        "reference_solution": "x = 1",
                        "hints": [{"hint_level": 1, "content": "Hint 1"}],
                    }
                ],
            }
        ],
    }
    _, errors, _, _ = validate_curriculum_data(bad_week)
    assert any("requires concept 'c_unknown_xyz'" in err for err in errors)


def test_validator_detects_time_bounds():
    """Rule 6: Concepts must be <= 10 min; Days 1-5 must be 120-220 min."""
    bad_week = {
        "week_number": 1,
        "title": "Bad Time Week",
        "goal": "Test time estimates.",
        "days": [
            {
                "day_number": 1,
                "title": "Day 1",
                "goal": "Too short day",
                "estimated_minutes": 25,  # Too short for day!
                "prepare_items": ["Laptop"],
                "recap_questions": [{"question": "Q?", "answer": "A"}],
                "concepts": [
                    {
                        "id": "c1",
                        "title": "Heavy Concept",
                        "estimated_minutes": 25,  # Exceeds 10 minutes!
                        "visual_waived": True,
                        "visual_waived_reason": "No visual.",
                        "content_blocks": [{"type": "points", "items": [{"text": "P1"}]}],
                        "quick_checks": [
                            {"question": "Q?", "options": ["A", "B", "C", "D"], "correct_option_index": 0, "explanation": "Exp"}
                        ],
                    }
                ],
                "tasks": [
                    {
                        "task_key": "t1",
                        "task_type": "write_code",
                        "title": "Task 1",
                        "statement": "Write code",
                        "requires_concepts": ["c1"],
                        "verification_criteria": "Works",
                        "starter_code": "x = 1",
                        "reference_solution": "x = 1",
                        "hints": [{"hint_level": 1, "content": "Hint 1"}],
                    }
                ],
            }
        ],
    }
    _, errors, _, _ = validate_curriculum_data(bad_week)
    assert any("must be <= 10 minutes" in err for err in errors)
    assert any("must be between 120 and 220" in err for err in errors)


def test_validator_detects_unregistered_visualizer():
    """Rule 7: Visualizers must be registered in the registry."""
    bad_week = {
        "week_number": 1,
        "title": "Bad Visual Week",
        "goal": "Test visualizer registry check.",
        "days": [
            {
                "day_number": 1,
                "title": "Day 1",
                "goal": "Test visual",
                "prepare_items": ["Laptop"],
                "recap_questions": [{"question": "Q?", "answer": "A"}],
                "concepts": [
                    {
                        "id": "c1",
                        "title": "Visual Test",
                        "estimated_minutes": 8,
                        "content_blocks": [
                            {
                                "type": "visual",
                                "visualizer": "non_existent_3d_engine_xyz",
                                "alt_text": "A test visualizer",
                                "params": {},
                                "steps": [],
                            }
                        ],
                        "quick_checks": [
                            {"question": "Q?", "options": ["A", "B", "C", "D"], "correct_option_index": 0, "explanation": "Exp"}
                        ],
                    }
                ],
                "tasks": [],
            }
        ],
    }
    _, errors, _, _ = validate_curriculum_data(bad_week)
    assert any("unknown visualizer 'non_existent_3d_engine_xyz'" in err for err in errors)


# ============================================================================
# 3. PERMISSION & SECURITY BOUNDARIES
# ============================================================================

def test_draft_content_visibility(client: TestClient, db_session: Session):
    """Verifies that draft curriculum content is hidden when ALLOW_DRAFT_CONTENT=false,
    and visible when ALLOW_DRAFT_CONTENT=true.
    """
    # Create test student
    signup_data = {
        "email": "draft_tester@example.com",
        "password": "SecurePassword123!",
        "full_name": "Draft Tester",
        "university_registration_number": "REG-CE1-001",
        "college_code": "CAMPUS-2026",
        "consent_given": True,
    }
    client.post("/auth/signup", json=signup_data)
    u = db_session.query(User).filter(User.email == "draft_tester@example.com").one()
    u.admission_status = "APPROVED"
    u.college_id = 1
    db_session.commit()
    login_res = client.post(
        "/auth/login",
        json={"email": "draft_tester@example.com", "password": "SecurePassword123!"},
    )
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Add draft week in domain 2
    draft_week = CurriculumWeek(
        domain_id=2,
        week_number=99,
        title="Draft Test Week",
        goal="Test draft filtering",
        status="draft",
        reviewer_note="NEEDS HUMAN REVIEW",
    )
    db_session.add(draft_week)
    db_session.commit()

    # 1. With ALLOW_DRAFT_CONTENT = False
    original_setting = settings.ALLOW_DRAFT_CONTENT
    try:
        settings.ALLOW_DRAFT_CONTENT = False
        res = client.get("/curriculum/weeks?domain_id=2", headers=headers)
        assert res.status_code == 200
        weeks = res.json()
        assert not any(w["week_number"] == 99 for w in weeks)

        # 2. With ALLOW_DRAFT_CONTENT = True
        settings.ALLOW_DRAFT_CONTENT = True
        res_allowed = client.get("/curriculum/weeks?domain_id=2", headers=headers)
        assert res_allowed.status_code == 200
        weeks_allowed = res_allowed.json()
        assert any(w["week_number"] == 99 for w in weeks_allowed)
    finally:
        settings.ALLOW_DRAFT_CONTENT = original_setting


def test_quick_checks_hide_correct_option_index(client: TestClient, db_session: Session):
    """Security check: GET curriculum endpoints MUST NEVER reveal correct_option_index."""
    # Seed a published week, day, concept, and quick check
    week = CurriculumWeek(domain_id=2, week_number=101, title="Test Week", goal="Goal", status="published")
    db_session.add(week)
    db_session.flush()

    day = CurriculumDay(week_id=week.id, day_number=1, title="Day 1", goal="Goal", estimated_minutes=150, status="published")
    db_session.add(day)
    db_session.flush()

    concept = Concept(
        id="c_sec_test",
        day_id=day.id,
        order_index=1,
        title="Concept 1",
        estimated_minutes=8,
        status="published",
        content_blocks=[{"type": "points", "items": [{"text": "Content"}]}],
    )
    db_session.add(concept)
    db_session.flush()

    qc = QuickCheckQuestion(
        concept_id="c_sec_test",
        order_index=1,
        question="What is 2 + 2?",
        options=["3", "4", "5", "6"],
        correct_option_index=1,
        explanation="2 + 2 equals 4.",
    )
    db_session.add(qc)
    db_session.commit()

    # Login student
    signup_data = {
        "email": "sec_tester@example.com",
        "password": "SecurePassword123!",
        "full_name": "Sec Tester",
        "university_registration_number": "REG-CE1-002",
        "college_code": "CAMPUS-2026",
        "consent_given": True,
    }
    client.post("/auth/signup", json=signup_data)
    u = db_session.query(User).filter(User.email == "sec_tester@example.com").one()
    u.admission_status = "APPROVED"
    u.college_id = 1
    db_session.commit()
    login_res = client.post("/auth/login", json={"email": "sec_tester@example.com", "password": "SecurePassword123!"})
    headers = {"Authorization": f"Bearer {login_res.json()['access_token']}"}

    # Fetch day detail
    res = client.get(f"/curriculum/days/101/1?domain_id=2", headers=headers)
    assert res.status_code == 200
    day_data = res.json()

    # Verify quick checks do NOT contain correct_option_index or explanation
    qc_data = day_data["concepts"][0]["quick_checks"][0]
    assert "correct_option_index" not in qc_data
    assert "explanation" not in qc_data
    assert qc_data["question"] == "What is 2 + 2?"


def test_tasks_hide_reference_solution_until_attempt(client: TestClient, db_session: Session):
    """Security check: Tasks MUST NOT expose reference_solution until an attempt is submitted."""
    week = CurriculumWeek(domain_id=2, week_number=102, title="Test Week 102", goal="Goal", status="published")
    db_session.add(week)
    db_session.flush()

    day = CurriculumDay(week_id=week.id, day_number=1, title="Day 102", goal="Goal", estimated_minutes=150, status="published")
    db_session.add(day)
    db_session.flush()

    task = DayTask(
        day_id=day.id,
        task_key="t_sec_102",
        task_type="write_code",
        title="Secret Solution Task",
        statement="Calculate sum",
        requires_concepts=[],
        verification_criteria="sum == 10",
        starter_code="def solve(): pass",
        reference_solution="def solve(): return 10",
        order_index=1,
    )
    db_session.add(task)
    db_session.commit()

    signup_data = {
        "email": "task_sec@example.com",
        "password": "SecurePassword123!",
        "full_name": "Task Sec Tester",
        "university_registration_number": "REG-CE1-003",
        "college_code": "CAMPUS-2026",
        "consent_given": True,
    }
    client.post("/auth/signup", json=signup_data)
    u = db_session.query(User).filter(User.email == "task_sec@example.com").one()
    u.admission_status = "APPROVED"
    u.college_id = 1
    db_session.commit()
    login_res = client.post("/auth/login", json={"email": "task_sec@example.com", "password": "SecurePassword123!"})
    headers = {"Authorization": f"Bearer {login_res.json()['access_token']}"}

    # 1. Day view: reference_solution is None
    res = client.get("/curriculum/days/102/1?domain_id=2", headers=headers)
    assert res.status_code == 200
    assert res.json()["tasks"][0]["reference_solution"] is None

    # 2. Submit attempt
    attempt_res = client.post(
        f"/curriculum/tasks/{task.id}/attempt",
        json={"attempt_text": "def solve(): return 10"},
        headers=headers,
    )
    assert attempt_res.status_code == 200
    # Reference solution is now revealed in attempt response!
    assert attempt_res.json()["reference_solution"] == "def solve(): return 10"

    # 3. Subsequent day view now has reference_solution visible for this student
    res_after = client.get("/curriculum/days/102/1?domain_id=2", headers=headers)
    assert res_after.json()["tasks"][0]["reference_solution"] == "def solve(): return 10"


def test_cross_student_progress_isolation(client: TestClient, db_session: Session):
    """Students can only access their own attempts, progress, and reflections."""
    # Setup two students
    for idx, email in enumerate(["student_iso_a@example.com", "student_iso_b@example.com"], 4):
        client.post(
            "/auth/signup",
            json={
                "email": email,
                "password": "SecurePassword123!",
                "full_name": email.split("@")[0],
                "university_registration_number": f"REG-CE1-00{idx}",
                "college_code": "CAMPUS-2026",
                "consent_given": True,
            },
        )
        u = db_session.query(User).filter(User.email == email).one()
        u.admission_status = "APPROVED"
        u.college_id = 1
        db_session.commit()

    token_a = client.post("/auth/login", json={"email": "student_iso_a@example.com", "password": "SecurePassword123!"}).json()["access_token"]
    token_b = client.post("/auth/login", json={"email": "student_iso_b@example.com", "password": "SecurePassword123!"}).json()["access_token"]

    # Student A submits reflection for day 1
    # Find day id for day 1
    day = db_session.execute(select(CurriculumDay)).scalars().first()
    if not day:
        week = CurriculumWeek(domain_id=2, week_number=201, title="Week 201", goal="Goal", status="published")
        db_session.add(week)
        db_session.flush()
        day = CurriculumDay(week_id=week.id, day_number=1, title="Day 1", goal="Goal", estimated_minutes=150, status="published")
        db_session.add(day)
        db_session.commit()

    headers_a = {"Authorization": f"Bearer {token_a}"}
    headers_b = {"Authorization": f"Bearer {token_b}"}

    ref_res_a = client.post(
        f"/curriculum/days/{day.id}/reflection",
        json={"what_learned": "Learned loops and syntax", "what_confused": "Slice notation"},
        headers=headers_a,
    )
    assert ref_res_a.status_code == 200

    # Verify in DB that Student B has no reflection records
    user_b = db_session.execute(select(User).where(User.email == "student_iso_b@example.com")).scalar_one()
    ref_b = db_session.execute(select(StudentReflection).where(StudentReflection.user_id == user_b.id)).scalar_one_or_none()
    assert ref_b is None


# ============================================================================
# 4. LEGACY PLAN MIGRATION
# ============================================================================

def test_legacy_plan_migration(db_session: Session):
    """Verifies that an older legacy plan without learning_engine_v3 is safely migrated."""
    user = User(
        email="legacy_user@example.com",
        hashed_password="hash",
        full_name="Legacy User",
        college_id=1,
        role="student",
        is_active=True,
        consent_given=True,
    )
    db_session.add(user)
    db_session.flush()

    old_plan = Plan(
        user_id=user.id,
        target_role="Python Developer",
        duration_months=3,
        roadmap_pattern="pattern_2",
        starting_level="beginner",
        checkpoint_schedule=[],  # empty in older plans
        result_json={
            "roles_analysis": {"roles": [{"role_name": "Python Developer", "fit_level": "high", "reasons": ["Good fit"], "strengths": ["Logic"]}]},
            "skill_gaps": {"missing_skills": [{"skill": "Python", "priority": "high", "reason": "Core"}]},
            "projects": {"projects": [
                {"title": "P1", "problem_statement": "Prob", "real_world_use_case": "Use", "required_skills": ["Py"], "suggested_stack": ["Py"], "key_features": ["F1", "F2"], "milestones": ["M1", "M2"], "why_resume_worthy": "Good"},
                {"title": "P2", "problem_statement": "Prob", "real_world_use_case": "Use", "required_skills": ["Py"], "suggested_stack": ["Py"], "key_features": ["F1", "F2"], "milestones": ["M1", "M2"], "why_resume_worthy": "Good"},
                {"title": "P3", "problem_statement": "Prob", "real_world_use_case": "Use", "required_skills": ["Py"], "suggested_stack": ["Py"], "key_features": ["F1", "F2"], "milestones": ["M1", "M2"], "why_resume_worthy": "Good"},
            ]},
            "roadmap": {
                "summary": "Old AI-generated roadmap",
                "total_weeks": 12,
                "phases": [
                    {
                        "name": "Phase 1: Foundations",
                        "goal": "Learn Python",
                        "weeks": [1, 2, 3],
                        "steps": [
                            {"title": "Step 1", "description": "Desc", "estimated_hours": 6, "type": "learn"}
                        ],
                    }
                ],
            },
        },
        prompt_version="v2",
        source="ai",
    )
    db_session.add(old_plan)
    db_session.commit()

    # Migrate the plan
    migrated_plan = migrate_legacy_plan(old_plan, db=db_session)
    assert migrated_plan.prompt_version == "learning_engine_v3"
    assert len(migrated_plan.checkpoint_schedule) >= 3
    assert migrated_plan.result_json["checkpoint_schedule"] == migrated_plan.checkpoint_schedule
