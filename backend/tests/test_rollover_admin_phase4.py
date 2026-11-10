"""Tests for Phase 4 Multi-Semester Engine: Domain Changes, Semester Rollover, and Head Admin Controls.

Verifies:
- Domain change path archiving & automatic regeneration
- Completed unit progress preservation during domain switches
- Semester rollover engine (sequential set unlocking and path completion)
- POST /curriculum/path/rollover API endpoint
- Head Admin college program settings GET and PUT
- Head Admin RBAC security and audit logging
- Validation constraints on program codes, set counts, and tier names
"""

import pytest
from datetime import datetime, timezone
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.models.college import College
from app.models.curriculum_engine import (
    CollegeProgramSetting,
    CurriculumUnit,
    Program,
    StudentPath,
    StudentPathSet,
    StudentUnitProgress,
)
from app.models.domain import Domain
from app.models.profile import Profile
from app.models.user import User
from app.models.audit_log import AuditLog
from app.services.auth_service import create_access_token
from app.services import curriculum_service, profile_service


@pytest.fixture
def phase4_seed(db_session):
    """Ensure programs, college, domains, and sample curriculum units exist."""
    # Ensure College 1 exists
    college = db_session.get(College, 1)
    if not college:
        college = College(
            id=1,
            name="Demo Institute of Technology",
            city="Tech City",
            college_code="CAMPUS-2026",
            status="active",
        )
        db_session.add(college)

    # Ensure BCA and MCA programs exist
    bca = db_session.execute(select(Program).where(Program.code == "BCA")).scalar_one_or_none()
    if not bca:
        bca = Program(id=1, code="BCA", name="Bachelor of Computer Applications", total_years=3)
        db_session.add(bca)

    mca = db_session.execute(select(Program).where(Program.code == "MCA")).scalar_one_or_none()
    if not mca:
        mca = Program(id=2, code="MCA", name="Master of Computer Applications", total_years=2)
        db_session.add(mca)

    db_session.flush()

    # Ensure Domain 2 (Python) and Domain 3 (Full Stack) have units
    d2_units = [
        CurriculumUnit(
            domain_id=2,
            code=f"PY{i:02d}",
            title=f"Python Unit {i}",
            hours=25.0,
            tier="essential" if i <= 10 else "standard",
            order_index=i - 1,
            summary=f"Python Unit Summary {i}",
        )
        for i in range(1, 15)
    ]
    for u in d2_units:
        exists = db_session.execute(
            select(CurriculumUnit).where(CurriculumUnit.domain_id == 2, CurriculumUnit.code == u.code)
        ).scalar_one_or_none()
        if not exists:
            db_session.add(u)

    d3_units = [
        CurriculumUnit(
            domain_id=3,
            code=f"FS{i:02d}",
            title=f"Full Stack Unit {i}",
            hours=30.0,
            tier="essential" if i <= 10 else "standard",
            order_index=i - 1,
            summary=f"Full Stack Unit Summary {i}",
        )
        for i in range(1, 15)
    ]
    for u in d3_units:
        exists = db_session.execute(
            select(CurriculumUnit).where(CurriculumUnit.domain_id == 3, CurriculumUnit.code == u.code)
        ).scalar_one_or_none()
        if not exists:
            db_session.add(u)

    db_session.commit()


@pytest.fixture
def student_user(db_session, phase4_seed):
    """Create a student user with BCA profile."""
    user = User(
        email="phase4_student@campus.edu",
        full_name="Phase 4 Student",
        hashed_password="mockpasswordhash",
        role="student",
        college_id=1,
        is_active=True,
    )
    db_session.add(user)
    db_session.flush()

    profile = Profile(
        user_id=user.id,
        college_name="Demo Institute of Technology",
        course="BCA",
        year_of_study=1,
        domain_id=2,  # Python
        target_role="Python Developer",
        onboarding_completed=True,
        hours_per_week=12,
    )
    db_session.add(profile)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def head_admin_user(db_session, phase4_seed):
    """Create a head admin user."""
    admin = User(
        email="phase4_headadmin@opportunity.internal",
        full_name="System Head Admin",
        hashed_password="mockpasswordhash",
        role="head_admin",
        is_active=True,
    )
    db_session.add(admin)
    db_session.commit()
    db_session.refresh(admin)
    return admin


# =====================================================================
# 1. DOMAIN CHANGE PATH ARCHIVING & REGENERATION
# =====================================================================

def test_domain_change_archives_previous_path_and_regenerates(db_session, student_user):
    """Verifies that changing student domain archives previous active path and generates new one."""
    # 1. Generate initial path for Domain 2 (Python)
    initial_summary = curriculum_service.get_student_path_summary(db=db_session, user_id=student_user.id)
    assert initial_summary is not None
    assert initial_summary["domain_id"] == 2
    path_id_1 = initial_summary["id"]

    # Verify path is active in DB
    path1 = db_session.get(StudentPath, path_id_1)
    assert path1.status == "active"
    assert path1.domain_id == 2

    # 2. Switch domain to Domain 3 (Full Stack)
    updated_profile = profile_service.change_student_domain(
        db=db_session,
        user_id=student_user.id,
        new_domain_id=3,
    )
    assert updated_profile.domain_id == 3

    # Check path1 was archived
    db_session.refresh(path1)
    assert path1.status == "archived"

    # 3. Retrieve student path summary for new domain
    new_summary = curriculum_service.get_student_path_summary(db=db_session, user_id=student_user.id)
    assert new_summary is not None
    assert new_summary["domain_id"] == 3
    assert new_summary["id"] != path_id_1

    # Verify in DB: exactly one active path, and previous is archived
    all_paths = db_session.execute(
        select(StudentPath).where(StudentPath.student_id == student_user.id)
    ).scalars().all()
    assert len(all_paths) == 2
    statuses = {p.id: (p.domain_id, p.status) for p in all_paths}
    assert statuses[path_id_1] == (2, "archived")
    assert statuses[new_summary["id"]] == (3, "active")


def test_domain_change_preserves_completed_unit_progress(db_session, student_user):
    """Verifies that switching domains never deletes historical unit progress or grades."""
    # Record unit progress for a Python unit (domain 2)
    py_unit = db_session.execute(
        select(CurriculumUnit).where(CurriculumUnit.domain_id == 2)
    ).scalars().first()
    assert py_unit is not None

    curriculum_service.mark_unit_completed(
        db=db_session,
        student_id=student_user.id,
        unit_id=py_unit.id,
        score=98.5,
    )

    # Change domain to Domain 3
    profile_service.change_student_domain(
        db=db_session,
        user_id=student_user.id,
        new_domain_id=3,
    )

    # Verify unit progress record still exists intact
    progress = db_session.execute(
        select(StudentUnitProgress).where(
            StudentUnitProgress.student_id == student_user.id,
            StudentUnitProgress.unit_id == py_unit.id,
        )
    ).scalar_one_or_none()
    assert progress is not None
    assert progress.status == "completed"
    assert progress.score == 98.5


# =====================================================================
# 2. SEMESTER ROLLOVER ENGINE
# =====================================================================

def test_semester_rollover_advances_set_when_units_completed(db_session, student_user):
    """Verifies that completing all units in the active unlocked set advances to the next set."""
    # Create a 2-set path directly for precise control
    d3_units = db_session.execute(
        select(CurriculumUnit).where(CurriculumUnit.domain_id == 3).order_by(CurriculumUnit.order_index)
    ).scalars().all()
    assert len(d3_units) >= 4
    u1, u2, u3, u4 = d3_units[:4]

    path = StudentPath(
        student_id=student_user.id,
        domain_id=3,
        program_id=1,
        year_at_start=1,
        set_count=2,
        status="active",
    )
    db_session.add(path)
    db_session.flush()

    set1 = StudentPathSet(
        path_id=path.id,
        set_number=1,
        hours=50.0,
        weekly_hours=12.0,
        unit_ids=[u1.id, u2.id],
        status="unlocked",
    )
    set2 = StudentPathSet(
        path_id=path.id,
        set_number=2,
        hours=50.0,
        weekly_hours=12.0,
        unit_ids=[u3.id, u4.id],
        status="locked",
    )
    db_session.add_all([set1, set2])
    db_session.commit()

    # Step 1: Incomplete Set 1 -> rollover check returns rolled_over=False
    res_incomplete = curriculum_service.evaluate_semester_rollover(db_session, student_user.id)
    assert res_incomplete["rolled_over"] is False
    assert res_incomplete["current_set_number"] == 1
    assert res_incomplete["pending_units_count"] == 2

    # Step 2: Complete only 1 of 2 units -> still rolled_over=False
    curriculum_service.mark_unit_completed(db_session, student_user.id, u1.id, score=85.0)
    res_half = curriculum_service.evaluate_semester_rollover(db_session, student_user.id)
    assert res_half["rolled_over"] is False
    assert res_half["pending_units_count"] == 1

    # Step 3: Complete remaining unit -> automatically triggers rollover
    curriculum_service.mark_unit_completed(db_session, student_user.id, u2.id, score=90.0)

    # Verify set transitions
    db_session.refresh(set1)
    db_session.refresh(set2)
    assert set1.status == "completed"
    assert set2.status == "unlocked"
    assert path.status == "active"

    # Rollover check now reflects set 2 as active
    res_after = curriculum_service.evaluate_semester_rollover(db_session, student_user.id)
    assert res_after["current_set_number"] == 2
    assert res_after["pending_units_count"] == 2


def test_semester_rollover_completes_path_on_final_set(db_session, student_user):
    """Verifies that completing the final set in a path transitions StudentPath to completed."""
    d3_units = db_session.execute(
        select(CurriculumUnit).where(CurriculumUnit.domain_id == 3).order_by(CurriculumUnit.order_index)
    ).scalars().all()
    u1, u2 = d3_units[:2]

    # Create a single-set path
    path = StudentPath(
        student_id=student_user.id,
        domain_id=3,
        program_id=1,
        year_at_start=1,
        set_count=1,
        status="active",
    )
    db_session.add(path)
    db_session.flush()

    set1 = StudentPathSet(
        path_id=path.id,
        set_number=1,
        hours=50.0,
        weekly_hours=12.0,
        unit_ids=[u1.id, u2.id],
        status="unlocked",
    )
    db_session.add(set1)
    db_session.commit()

    # Complete both units
    curriculum_service.mark_unit_completed(db_session, student_user.id, u1.id, score=90.0)
    curriculum_service.mark_unit_completed(db_session, student_user.id, u2.id, score=92.0)

    # Rollover check
    db_session.refresh(set1)
    db_session.refresh(path)
    assert set1.status == "completed"
    assert path.status == "completed"

    rollover_res = curriculum_service.evaluate_semester_rollover(db_session, student_user.id)
    assert rollover_res["path_completed"] is True


def test_api_trigger_semester_rollover(client: TestClient, db_session, student_user):
    """Verifies the HTTP POST /curriculum/path/rollover endpoint."""
    token = create_access_token(subject=student_user.id)
    headers = {"Authorization": f"Bearer {token}"}

    res = client.post("/curriculum/path/rollover", headers=headers)
    assert res.status_code == 200, res.text
    data = res.json()
    assert "rolled_over" in data
    assert "path_completed" in data
    assert "message" in data


# =====================================================================
# 3. HEAD ADMIN: COLLEGE PROGRAM SETTINGS & AUDIT LOGGING
# =====================================================================

def test_head_admin_get_college_programs_api(client: TestClient, db_session, head_admin_user):
    """Verifies that Head Admin can retrieve multi-semester settings for a college."""
    token = create_access_token(subject=head_admin_user.id)
    headers = {"Authorization": f"Bearer {token}"}

    res = client.get("/admin/colleges/1/programs", headers=headers)
    assert res.status_code == 200, res.text
    data = res.json()
    assert isinstance(data, list)
    assert len(data) == 2  # BCA and MCA

    programs_by_code = {p["program_code"]: p for p in data}
    assert "BCA" in programs_by_code
    assert "MCA" in programs_by_code

    bca = programs_by_code["BCA"]
    assert bca["total_years"] == 3
    assert "1" in bca["years_to_sets"]
    assert "1" in bca["tiers_by_year"]

    mca = programs_by_code["MCA"]
    assert mca["total_years"] == 2


def test_head_admin_update_college_program_api_and_audit(client: TestClient, db_session, head_admin_user):
    """Verifies that Head Admin can update program settings, persisting changes and logging audit."""
    token = create_access_token(subject=head_admin_user.id)
    headers = {"Authorization": f"Bearer {token}"}

    payload = {
        "years_to_sets": {"1": 3, "2": 3, "3": 2},
        "tiers_by_year": {
            "1": ["essential", "standard"],
            "2": ["essential"],
            "3": ["essential"],
        },
    }

    res = client.put("/admin/colleges/1/programs/BCA", json=payload, headers=headers)
    assert res.status_code == 200, res.text
    data = res.json()
    assert data["program_code"] == "BCA"
    assert data["years_to_sets"] == {"1": 3, "2": 3, "3": 2}
    assert data["tiers_by_year"]["2"] == ["essential"]

    # Verify DB persistence
    setting_in_db = db_session.execute(
        select(CollegeProgramSetting).where(
            CollegeProgramSetting.college_id == 1,
            CollegeProgramSetting.program_id == 1,
        )
    ).scalar_one_or_none()
    assert setting_in_db is not None
    assert setting_in_db.years_to_sets["1"] == 3

    # Verify Audit Log entry was recorded
    audit = db_session.execute(
        select(AuditLog).where(
            AuditLog.action == "college_program_setting_update",
            AuditLog.target_college_id == 1,
        )
    ).scalar_one_or_none()
    assert audit is not None
    assert audit.actor_user_id == head_admin_user.id
    assert audit.details_json["program_code"] == "BCA"


def test_head_admin_rbac_protection(client: TestClient, db_session, student_user):
    """Verifies that non-head-admin users receive 403 Forbidden on program settings endpoints."""
    token = create_access_token(subject=student_user.id)
    headers = {"Authorization": f"Bearer {token}"}

    # Student attempting GET
    res_get = client.get("/admin/colleges/1/programs", headers=headers)
    assert res_get.status_code == 403

    # Student attempting PUT
    payload = {"years_to_sets": {"1": 2}, "tiers_by_year": {"1": ["essential"]}}
    res_put = client.put("/admin/colleges/1/programs/BCA", json=payload, headers=headers)
    assert res_put.status_code == 403

    # Unauthenticated request
    res_unauth = client.get("/admin/colleges/1/programs")
    assert res_unauth.status_code == 401


def test_head_admin_validation_errors(client: TestClient, db_session, head_admin_user):
    """Verifies that invalid programs, tiers, or set counts are rejected with 400 Bad Request."""
    token = create_access_token(subject=head_admin_user.id)
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Invalid program code
    res_bad_prog = client.put(
        "/admin/colleges/1/programs/BTECH",
        json={"years_to_sets": {"1": 2}, "tiers_by_year": {"1": ["essential"]}},
        headers=headers,
    )
    assert res_bad_prog.status_code == 400
    assert "is not supported" in res_bad_prog.text

    # 2. Invalid tier name
    res_bad_tier = client.put(
        "/admin/colleges/1/programs/BCA",
        json={"years_to_sets": {"1": 2}, "tiers_by_year": {"1": ["super_deep"]}},
        headers=headers,
    )
    assert res_bad_tier.status_code == 400
    assert "Invalid tier" in res_bad_tier.text

    # 3. Invalid set count (must be 1..6)
    res_bad_sets = client.put(
        "/admin/colleges/1/programs/BCA",
        json={"years_to_sets": {"1": 10}, "tiers_by_year": {"1": ["essential"]}},
        headers=headers,
    )
    assert res_bad_sets.status_code == 400
    assert "must be between 1 and 6" in res_bad_sets.text
