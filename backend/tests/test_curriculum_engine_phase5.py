"""Curriculum Engine Phase 5 Tests: Python Developer Weeks 1-4 Complete Month 1 Curriculum."""

import json
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.domain import Domain
from app.models.user import User
from app.models.profile import Profile
from app.models.curriculum import (
    CurriculumWeek,
    CurriculumDay,
    Concept,
    QuickCheckQuestion,
    DayTask,
    TaskHint,
)
from app.services.auth_service import create_access_token, hash_password
from app.services.curriculum_assembly_service import assemble_curriculum_roadmap
from scripts.validate_curriculum import validate_curriculum_data
from scripts.import_curriculum import import_curriculum_file


CURRICULUM_DIR = Path(__file__).resolve().parent.parent / "data" / "curriculum" / "python_developer"


def create_auth_headers(db: Session, email: str = "phase5_student@example.com") -> dict[str, str]:
    """Helper to provision a test student and return Authorization bearer headers."""
    user = User(
        email=email,
        full_name="Phase5 Student",
        hashed_password=hash_password("SecurePassword123!"),
        role="student",
        college_id=1,
        is_active=True,
        consent_given=True,
    )
    db.add(user)
    db.flush()

    domain = db_session = db.execute(select(Domain).where(Domain.name == "Python Developer")).scalar_one_or_none()
    domain_id = domain.id if domain else 2

    profile = Profile(
        user_id=user.id,
        college_name="Demo Institute of Technology",
        course="Computer Science",
        year_of_study=3,
        hours_per_week=20,
        domain_id=domain_id,
        target_role="Python Developer",
        duration_months=3,
        onboarding_completed=True,
    )
    db.add(profile)
    db.commit()
    db.refresh(user)

    token = create_access_token(str(user.id))
    return {"Authorization": f"Bearer {token}"}


# ============================================================================
# 1. WEEKS 1-4 SEQUENTIAL CUMULATIVE VALIDATION
# ============================================================================

def test_weeks_1_to_4_schema_and_cumulative_validation():
    """All 4 weeks of Python Developer curriculum must strictly pass schema,
    time constraints, prerequisite ordering, and visualizer checks.
    """
    assert CURRICULUM_DIR.exists(), f"Curriculum directory '{CURRICULUM_DIR}' does not exist"

    cumulative_concepts: set[str] = set()

    for w_num in range(1, 5):
        week_file = CURRICULUM_DIR / f"week_{w_num}.json"
        assert week_file.exists(), f"Missing curriculum file: {week_file}"

        with open(week_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        assert data.get("week_number") == w_num
        assert data.get("domain") == "Python Developer"
        assert data.get("status") == "draft"
        assert data.get("reviewer_note") == "NEEDS HUMAN REVIEW"

        is_valid, errors, warnings, waived = validate_curriculum_data(
            data,
            previously_taught_concepts=cumulative_concepts,
            domain_name="Python Developer",
        )

        assert is_valid is True, f"Week {w_num} validation failed with {len(errors)} errors: {errors}"
        assert len(errors) == 0

        # Accumulate concepts for subsequent weeks
        for d in data.get("days", []):
            assert len(d.get("concepts", [])) >= 1, f"Week {w_num} Day {d.get('day_number')} has no concepts"
            for c in d.get("concepts", []):
                cumulative_concepts.add(c["id"])

    assert len(cumulative_concepts) >= 40, f"Expected >= 40 concepts across Month 1, got {len(cumulative_concepts)}"


# ============================================================================
# 2. MONTH 1 CURRICULUM INTEGRITY AND PEDAGOGY
# ============================================================================

def test_month_1_curriculum_structure_and_pedagogy():
    """Inspects days, time estimates, tasks, hints, and quick-checks across 28 days."""
    total_days = 0
    total_tasks = 0
    total_hints = 0
    total_quick_checks = 0

    for w_num in range(1, 5):
        week_file = CURRICULUM_DIR / f"week_{w_num}.json"
        with open(week_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        days = data.get("days", [])
        assert len(days) == 7, f"Week {w_num} must have 7 days, got {len(days)}"
        total_days += len(days)

        for d in days:
            day_num = d.get("day_number")
            est = d.get("estimated_minutes")

            # Day 7 is recap/synthesis (60-130 mins), Days 1-6 are full instruction (120-220 mins)
            if day_num == 7:
                assert 60 <= est <= 130, f"Week {w_num} Day 7 estimate {est} outside [60, 130]"
            else:
                assert 120 <= est <= 220, f"Week {w_num} Day {day_num} estimate {est} outside [120, 220]"

            # Days 1-6 require at least 1 hands-on task
            tasks = d.get("tasks", [])
            if day_num < 7:
                assert len(tasks) >= 1, f"Week {w_num} Day {day_num} must have at least 1 task"

            for t in tasks:
                total_tasks += 1
                assert len(t.get("statement", "").strip()) >= 10
                assert len(t.get("reference_solution", "").strip()) >= 1
                assert len(t.get("requires_concepts", [])) >= 1

                # Exactly 3 hints per task
                hints = t.get("hints", [])
                assert len(hints) == 3, f"Task {t.get('task_key')} must have exactly 3 hints"
                for h_idx, h in enumerate(hints, start=1):
                    assert h.get("hint_level") == h_idx
                    assert len(h.get("content", "").strip()) >= 5
                    total_hints += 1

            # Check concept quick-checks
            for c in d.get("concepts", []):
                qcs = c.get("quick_checks", [])
                assert len(qcs) >= 3, f"Concept {c.get('id')} has < 3 quick-checks"
                for q in qcs:
                    total_quick_checks += 1
                    assert len(q.get("options", [])) == 4, f"Quick-check in {c.get('id')} must have 4 options"
                    assert 0 <= q.get("correct_option_index") <= 3

    assert total_days == 28
    assert total_tasks >= 20
    assert total_hints == total_tasks * 3
    assert total_quick_checks >= 130


# ============================================================================
# 3. DATABASE IMPORT AND PERSISTENCE
# ============================================================================

def seed_month1_to_db(db: Session, publish: bool = True) -> Domain:
    """Helper to seed all 4 weeks of Month 1 into the provided db session."""
    domain = db.execute(select(Domain).where(Domain.name == "Python Developer")).scalar_one_or_none()
    if not domain:
        domain = Domain(name="Python Developer", description="Python Developer curriculum track")
        db.add(domain)
        db.flush()

    cumulative_concepts: set[str] = set()
    for w_num in range(1, 5):
        week_file = CURRICULUM_DIR / f"week_{w_num}.json"
        import_curriculum_file(
            file_path=week_file,
            domain_name="Python Developer",
            previously_taught_concepts=cumulative_concepts,
            db=db,
        )

        with open(week_file, "r", encoding="utf-8") as f:
            w_data = json.load(f)
            for d in w_data.get("days", []):
                for c in d.get("concepts", []):
                    if c.get("id"):
                        cumulative_concepts.add(c["id"])

    if publish:
        weeks = db.execute(select(CurriculumWeek).where(CurriculumWeek.domain_id == domain.id)).scalars().all()
        for w in weeks:
            w.status = "published"
            for d in w.days:
                d.status = "published"
                for c in d.concepts:
                    if getattr(c, "status", None) != "archived":
                        c.status = "published"
        db.flush()

    return domain


def test_import_curriculum_month1_persistence(db_session: Session):
    """Imports all 4 weeks into the test DB and verifies database state."""
    domain = seed_month1_to_db(db_session, publish=False)

    # Query DB for all 4 weeks
    weeks = db_session.execute(
        select(CurriculumWeek)
        .where(CurriculumWeek.domain_id == domain.id)
        .order_by(CurriculumWeek.week_number)
    ).scalars().all()

    week_nums = [w.week_number for w in weeks]
    assert 1 in week_nums and 2 in week_nums and 3 in week_nums and 4 in week_nums

    # Verify status is draft and reviewer_note is NEEDS HUMAN REVIEW
    for w in weeks:
        assert w.status == "draft"
        assert w.reviewer_note == "NEEDS HUMAN REVIEW"

    # Verify 28 days exist
    for w in weeks:
        if w.week_number in (1, 2, 3, 4):
            days = db_session.execute(
                select(CurriculumDay).where(CurriculumDay.week_id == w.id)
            ).scalars().all()
            assert len(days) == 7, f"Week {w.week_number} has {len(days)} days in DB, expected 7"


# ============================================================================
# 4. CURRICULUM ASSEMBLY SERVICE MONTH 1 ROADMAP
# ============================================================================

def test_assembly_service_builds_authored_month_1(db_session: Session):
    """Verifies that assemble_curriculum_roadmap uses all 4 authored weeks for Month 1."""
    domain = seed_month1_to_db(db_session, publish=True)

    roadmap = assemble_curriculum_roadmap(
        db=db_session,
        domain_id=domain.id,
        domain_name="Python Developer",
        starting_level="beginner",
        duration_months=3,
        allow_draft=True,
    )

    assert roadmap is not None
    assert len(roadmap.phases) >= 4

    # First 4 phases should be our authored Weeks 1-4
    for idx, expected_week in enumerate([1, 2, 3, 4]):
        phase = roadmap.phases[idx]
        assert f"Week {expected_week}" in phase.name
        assert len(phase.steps) >= 7, f"Phase {phase.name} should have >= 7 daily steps, got {len(phase.steps)}"
        for step in phase.steps:
            assert step.estimated_hours > 0


# ============================================================================
# 5. CURRICULUM API ENDPOINTS ACROSS WEEKS 1-4
# ============================================================================

def test_curriculum_api_endpoints_all_weeks(client: TestClient, db_session: Session):
    """Verifies that the /curriculum endpoints can query weeks 1-4 and days across all weeks."""
    seed_month1_to_db(db_session, publish=True)
    headers = create_auth_headers(db_session, email="month1_api_student@example.com")

    # 1. GET /curriculum/weeks
    res = client.get("/curriculum/weeks", headers=headers)
    assert res.status_code == 200, f"GET /curriculum/weeks failed: {res.text}"
    weeks_list = res.json()
    assert len(weeks_list) >= 4

    # 2. Verify days for each week via /curriculum/days/{week_number}/{day_number}
    for w_num in range(1, 5):
        day_res = client.get(f"/curriculum/days/{w_num}/1", headers=headers)
        assert day_res.status_code == 200, f"GET /curriculum/days/{w_num}/1 returned {day_res.status_code}: {day_res.text}"
        day_data = day_res.json()
        assert "week_id" in day_data
        assert day_data["day_number"] == 1
        assert "concepts" in day_data
        assert "tasks" in day_data
        assert len(day_data["concepts"]) >= 1
        assert len(day_data["tasks"]) >= 1
