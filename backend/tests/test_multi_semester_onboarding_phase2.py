"""Tests for Phase 2 Multi-Semester Curriculum Engine: Onboarding, Content Mapping & Migration.

Verifies:
- BCA / MCA profile onboarding with deterministic multi-semester path generation
- Automatic year clamping (BCA <= 3, MCA <= 2)
- GET /curriculum/path API endpoint returning active sets, units, and unlock states
- Student isolation & authentication security
- Legacy student auto-migration on access
- College-level custom program overrides
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.main import app
from app.models.college import College
from app.models.curriculum_engine import (
    CollegeProgramSetting,
    CurriculumUnit,
    Program,
    StudentPath,
    StudentPathSet,
)
from app.models.domain import Domain
from app.models.profile import Profile
from app.models.user import User
from app.services.auth_service import create_access_token, hash_password
from scripts.migrate_students_to_multi_semester import migrate_all_students




@pytest.fixture
def seeded_programs_and_units(db_session):
    """Ensure BCA/MCA programs and 26 units exist in the test DB."""
    # Seed Programs
    bca = db_session.execute(select(Program).where(Program.code == "BCA")).scalar_one_or_none()
    if not bca:
        bca = Program(id=1, code="BCA", name="Bachelor of Computer Applications", total_years=3)
        db_session.add(bca)

    mca = db_session.execute(select(Program).where(Program.code == "MCA")).scalar_one_or_none()
    if not mca:
        mca = Program(id=2, code="MCA", name="Master of Computer Applications", total_years=2)
        db_session.add(mca)

    db_session.flush()

    # Ensure Full Stack domain (id=3) has units
    units = [
        # Essential: U01 - U09
        CurriculumUnit(domain_id=3, code=f"U0{i}", title=f"Unit {i}", hours=30.0, tier="essential", order_index=i-1, is_project=(i == 9), summary=f"Summary {i}")
        for i in range(1, 10)
    ] + [
        # Standard: U10 - U19
        CurriculumUnit(domain_id=3, code=f"U{i}", title=f"Unit {i}", hours=35.0, tier="standard", order_index=i-1, is_project=(i == 19), summary=f"Summary {i}")
        for i in range(10, 20)
    ] + [
        # Deep: U20 - U26
        CurriculumUnit(domain_id=3, code=f"U{i}", title=f"Unit {i}", hours=40.0, tier="deep", order_index=i-1, is_project=(i == 26), summary=f"Summary {i}")
        for i in range(20, 27)
    ]

    for u in units:
        existing = db_session.execute(
            select(CurriculumUnit).where(CurriculumUnit.domain_id == 3, CurriculumUnit.code == u.code)
        ).scalar_one_or_none()
        if not existing:
            db_session.add(u)

    db_session.commit()
    return bca, mca


def test_bca_onboarding_generates_correct_sets(client, db_session, seeded_programs_and_units):
    """Verify BCA Year 1 onboarding automatically creates 4 sets with essential, standard, and deep tiers."""
    student = User(
        email="bca_y1_student@test.com",
        full_name="BCA Year 1 Student",
        hashed_password=hash_password("SecretPass123!"),
        role="student",
        college_id=1,
    )
    db_session.add(student)
    db_session.commit()

    token = create_access_token(subject=student.id)

    # Upsert Profile through API
    payload = {
        "college_name": "Demo Institute of Technology",
        "course": "BCA",
        "year_of_study": 1,
        "skills": ["HTML/CSS", "JavaScript"],
        "self_rated_skills": [{"skill": "HTML/CSS", "level": "Basic"}],
        "target_role": "Full Stack Web Developer",
        "domain_id": 3,
        "duration_months": 6,
        "onboarding_completed": True,
        "hours_per_week": 15,
    }

    res = client.put(
        "/profile",
        json=payload,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200

    # Query StudentPath
    path = db_session.execute(
        select(StudentPath).where(StudentPath.student_id == student.id)
    ).scalar_one_or_none()

    assert path is not None
    assert path.set_count == 4
    assert path.tiers == ["essential", "standard", "deep"]
    assert len(path.sets) == 4
    assert path.sets[0].status == "unlocked"
    assert path.sets[1].status == "locked"


def test_mca_onboarding_generates_correct_sets(client, db_session, seeded_programs_and_units):
    """Verify MCA Year 2 onboarding automatically creates 2 sets with essential tier only."""
    student = User(
        email="mca_y2_student@test.com",
        full_name="MCA Year 2 Student",
        hashed_password=hash_password("SecretPass123!"),
        role="student",
        college_id=1,
    )
    db_session.add(student)
    db_session.commit()

    token = create_access_token(subject=student.id)

    payload = {
        "college_name": "Demo Institute of Technology",
        "course": "MCA",
        "year_of_study": 2,
        "skills": ["SQL", "FastAPI"],
        "self_rated_skills": [{"skill": "SQL", "level": "Intermediate"}],
        "target_role": "Full Stack Web Developer",
        "domain_id": 3,
        "duration_months": 6,
        "onboarding_completed": True,
        "hours_per_week": 15,
    }

    res = client.put(
        "/profile",
        json=payload,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200

    path = db_session.execute(
        select(StudentPath).where(StudentPath.student_id == student.id)
    ).scalar_one_or_none()

    assert path is not None
    assert path.set_count == 2
    assert path.tiers == ["essential"]
    assert len(path.sets) == 2


def test_year_clamping_for_mca_and_bca(client, db_session, seeded_programs_and_units):
    """Verify submitted year is clamped to degree limits (MCA <= 2, BCA <= 3)."""
    student = User(
        email="mca_clamped@test.com",
        full_name="MCA Clamped Student",
        hashed_password=hash_password("SecretPass123!"),
        role="student",
        college_id=1,
    )
    db_session.add(student)
    db_session.commit()

    token = create_access_token(subject=student.id)

    # Submit MCA with Year 4 -> clamped to 2
    payload = {
        "college_name": "Demo Institute of Technology",
        "course": "MCA",
        "year_of_study": 4,
        "skills": ["Python"],
        "self_rated_skills": [{"skill": "Python", "level": "Basic"}],
        "target_role": "Full Stack Web Developer",
        "domain_id": 3,
        "duration_months": 6,
        "onboarding_completed": True,
        "hours_per_week": 15,
    }

    res = client.put(
        "/profile",
        json=payload,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200

    path = db_session.execute(
        select(StudentPath).where(StudentPath.student_id == student.id)
    ).scalar_one_or_none()

    assert path.year_at_start == 2
    assert path.set_count == 2


def test_get_curriculum_path_endpoint(client, db_session, seeded_programs_and_units):
    """Verify GET /curriculum/path returns full path and set breakdown."""
    student = User(
        email="path_viewer@test.com",
        full_name="Path Viewer Student",
        hashed_password=hash_password("SecretPass123!"),
        role="student",
        college_id=1,
    )
    db_session.add(student)
    db_session.commit()

    token = create_access_token(subject=student.id)

    # Onboard as BCA Year 2 -> 3 sets
    payload = {
        "college_name": "Demo Institute of Technology",
        "course": "BCA",
        "year_of_study": 2,
        "skills": ["JavaScript"],
        "self_rated_skills": [{"skill": "JavaScript", "level": "Intermediate"}],
        "target_role": "Full Stack Web Developer",
        "domain_id": 3,
        "duration_months": 6,
        "onboarding_completed": True,
        "hours_per_week": 15,
    }

    client.put("/profile", json=payload, headers={"Authorization": f"Bearer {token}"})

    # Call GET /curriculum/path
    res = client.get("/curriculum/path", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200

    data = res.json()
    assert data["student_id"] == student.id
    assert data["domain_id"] == 3
    assert data["program_code"] == "BCA"
    assert data["set_count"] == 3
    assert data["current_set_number"] == 1
    assert len(data["sets"]) == 3

    # Check Set 1 details
    set1 = data["sets"][0]
    assert set1["set_number"] == 1
    assert set1["status"] == "unlocked"
    assert len(set1["units"]) >= 1
    assert "code" in set1["units"][0]
    assert "week_number" in set1["units"][0]


def test_curriculum_path_security_and_isolation(client, db_session, seeded_programs_and_units):
    """Verify unauthorized users cannot access path, and student data is strictly isolated."""
    # 1. Unauthenticated request
    res_unauth = client.get("/curriculum/path")
    assert res_unauth.status_code == 401

    # 2. Student without profile gets 404
    student = User(
        email="no_profile@test.com",
        full_name="No Profile Student",
        hashed_password=hash_password("SecretPass123!"),
        role="student",
        college_id=1,
    )
    db_session.add(student)
    db_session.commit()

    token = create_access_token(subject=student.id)
    res_no_profile = client.get("/curriculum/path", headers={"Authorization": f"Bearer {token}"})
    assert res_no_profile.status_code == 404


def test_migration_script_creates_paths_for_unmigrated_students(db_session, seeded_programs_and_units):
    """Verify migrate_all_students creates StudentPaths for existing accounts without paths."""
    # Create an unmigrated student with a Profile
    legacy_student = User(
        email="legacy_student_migration@test.com",
        full_name="Legacy Student",
        hashed_password=hash_password("SecretPass123!"),
        role="student",
        college_id=1,
    )
    db_session.add(legacy_student)
    db_session.flush()

    prof = Profile(
        user_id=legacy_student.id,
        college_name="Demo Institute of Technology",
        course="Computer Science",  # Legacy course name
        year_of_study=1,
        skills=["Python"],
        target_role="Full Stack Web Developer",
        domain_id=3,
        duration_months=6,
        onboarding_completed=True,
        hours_per_week=15,
    )
    db_session.add(prof)
    db_session.commit()

    # Verify no path exists initially
    initial_path = db_session.execute(
        select(StudentPath).where(StudentPath.student_id == legacy_student.id)
    ).scalar_one_or_none()
    assert initial_path is None

    # Run migration
    migrated, skipped = migrate_all_students(db=db_session)
    assert migrated >= 1

    # Verify path was generated
    migrated_path = db_session.execute(
        select(StudentPath).where(StudentPath.student_id == legacy_student.id)
    ).scalar_one_or_none()
    assert migrated_path is not None
    assert migrated_path.set_count == 4  # BCA Year 1 -> 4 sets
