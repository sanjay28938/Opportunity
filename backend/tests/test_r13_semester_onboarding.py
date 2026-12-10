"""Tests for Phase 2C Batch 2 (R-13): BCA/MCA Semester-Aware Onboarding."""

from unittest.mock import patch
import pytest
from sqlalchemy import select

from app.models.curriculum_engine import CurriculumUnit, Program, StudentPath
from app.models.profile import Profile
from app.models.user import User
from app.prompts.plan_prompt import build_plan_user_prompt
from app.services.auth_service import create_access_token, hash_password
from tests.test_plans import get_auth_headers, mock_generate_structured_success


def _base_payload(
    *,
    course: str = "BCA",
    current_semester: int | None = 1,
    hours_per_week: int = 15,
    usable_weeks_per_semester: int | None = 18,
    starting_knowledge: str | None = "Beginner",
    domain_id: int = 1,
    target_role: str = "Java Developer",
) -> dict:
    payload = {
        "college_name": "Demo Institute of Technology",
        "course": course,
        "year_of_study": 1,
        "domain_id": domain_id,
        "target_role": target_role,
        "duration_months": 6,
        "onboarding_completed": True,
        "self_rated_skills": [{"skill": "Java", "level": "Basic"}],
        "skills": ["Java"],
        "interests": ["Backend Systems"],
        "hours_per_week": hours_per_week,
    }
    if current_semester is not None:
        payload["current_semester"] = current_semester
    if usable_weeks_per_semester is not None:
        payload["usable_weeks_per_semester"] = usable_weeks_per_semester
    if starting_knowledge is not None:
        payload["starting_knowledge"] = starting_knowledge
    return payload


@pytest.fixture
def seeded_programs_units_dom1(db_session):
    """Ensure BCA/MCA programs and Domain 1 units exist."""
    if not db_session.execute(select(Program).where(Program.code == "BCA")).scalar_one_or_none():
        db_session.add(Program(id=1, code="BCA", name="Bachelor of Computer Applications", total_years=3))
    if not db_session.execute(select(Program).where(Program.code == "MCA")).scalar_one_or_none():
        db_session.add(Program(id=2, code="MCA", name="Master of Computer Applications", total_years=2))
    db_session.flush()

    existing = db_session.execute(select(CurriculumUnit).where(CurriculumUnit.domain_id == 1)).scalars().all()
    if not existing:
        for i in range(1, 7):
            db_session.add(
                CurriculumUnit(
                    domain_id=1,
                    code=f"J0{i}",
                    title=f"Java Unit {i}",
                    hours=30.0,
                    tier="essential" if i <= 3 else "standard",
                    order_index=i - 1,
                    is_project=(i in (3, 6)),
                    summary=f"Summary {i}",
                )
            )
    db_session.commit()


def test_bca_all_semesters_1_to_6_and_remaining_calculation(client):
    headers = get_auth_headers(client, email="r13_bca_all@example.com")
    for sem in range(1, 7):
        res = client.put("/profile", json=_base_payload(course="BCA", current_semester=sem), headers=headers)
        assert res.status_code == 200
        body = res.json()
        assert body["course"] == "BCA"
        assert body["degree_duration_years"] == 3
        assert body["current_semester"] == sem
        assert body["year_of_study"] == (sem + 1) // 2
        assert body["total_semesters"] == 6
        assert body["remaining_semesters"] == 6 - sem + 1
        assert body["calendar_months_per_semester"] == 6
        assert body["calendar_weeks_per_semester"] == 26
        assert body["usable_weeks_per_semester"] == 18
        assert body["available_study_hours_per_semester"] == 18 * 15


def test_mca_all_semesters_1_to_4_and_remaining_calculation(client):
    headers = get_auth_headers(client, email="r13_mca_all@example.com")
    for sem in range(1, 5):
        res = client.put("/profile", json=_base_payload(course="MCA", current_semester=sem), headers=headers)
        assert res.status_code == 200
        body = res.json()
        assert body["course"] == "MCA"
        assert body["degree_duration_years"] == 2
        assert body["current_semester"] == sem
        assert body["year_of_study"] == (sem + 1) // 2
        assert body["total_semesters"] == 4
        assert body["remaining_semesters"] == 4 - sem + 1


def test_invalid_bca_and_mca_semesters_rejected(client):
    headers = get_auth_headers(client, email="r13_bad_sem@example.com")
    for bad_sem in (0, 7, 8):
        res = client.put("/profile", json=_base_payload(course="BCA", current_semester=bad_sem), headers=headers)
        assert res.status_code == 422

    for bad_sem in (0, 5, 6):
        res = client.put("/profile", json=_base_payload(course="MCA", current_semester=bad_sem), headers=headers)
        assert res.status_code == 422


def test_degree_switch_resets_invalid_semester_without_defaulting_to_sem1(client):
    headers = get_auth_headers(client, email="r13_switch@example.com")
    create_res = client.put("/profile", json=_base_payload(course="BCA", current_semester=6), headers=headers)
    assert create_res.status_code == 200
    assert create_res.json()["current_semester"] == 6

    # Switching from BCA Sem 6 to MCA without explicit semester must reset current_semester to None
    switch_payload = _base_payload(course="MCA", current_semester=None, starting_knowledge=None)
    switch_res = client.put("/profile", json=switch_payload, headers=headers)
    assert switch_res.status_code == 200
    data = switch_res.json()
    assert data["course"] == "MCA"
    assert data["degree_duration_years"] == 2
    assert data["current_semester"] is None
    assert data["remaining_semesters"] is None


def test_weekly_hours_and_usable_weeks_bounds_validation(client):
    headers = get_auth_headers(client, email="r13_hours@example.com")
    assert client.put("/profile", json=_base_payload(hours_per_week=4), headers=headers).status_code == 422
    assert client.put("/profile", json=_base_payload(hours_per_week=31), headers=headers).status_code == 422
    assert client.put("/profile", json=_base_payload(usable_weeks_per_semester=15), headers=headers).status_code == 422
    assert client.put("/profile", json=_base_payload(usable_weeks_per_semester=21), headers=headers).status_code == 422

    ok_min = client.put("/profile", json=_base_payload(hours_per_week=5, usable_weeks_per_semester=16), headers=headers)
    assert ok_min.status_code == 200
    assert ok_min.json()["available_study_hours_per_semester"] == 80

    ok_max = client.put("/profile", json=_base_payload(hours_per_week=30, usable_weeks_per_semester=20), headers=headers)
    assert ok_max.status_code == 200
    assert ok_max.json()["available_study_hours_per_semester"] == 600


def test_all_four_starting_knowledge_levels_persisted_and_invalid_rejected(client):
    headers = get_auth_headers(client, email="r13_levels@example.com")
    for raw_level, canonical in [
        ("beginner", "Beginner"),
        ("Intermediate", "Intermediate"),
        ("advanced", "Advanced"),
        ("Master", "Master"),
    ]:
        res = client.put("/profile", json=_base_payload(starting_knowledge=raw_level), headers=headers)
        assert res.status_code == 200
        assert res.json()["starting_knowledge"] == canonical
        fetched = client.get("/profile", headers=headers).json()
        assert fetched["starting_knowledge"] == canonical

    bad = client.put("/profile", json=_base_payload(starting_knowledge="Grandmaster"), headers=headers)
    assert bad.status_code == 422


def test_existing_student_missing_fields_not_forced_to_semester_1(client, db_session):
    """Legacy profiles with NULL current_semester/degree_duration_years remain safe and unfabricated."""
    user = User(
        email="r13_legacy_null@example.com",
        full_name="Legacy Student",
        hashed_password=hash_password("Pass123!"),
        role="student",
        college_id=1,
    )
    db_session.add(user)
    db_session.commit()
    db_session.add(
        Profile(
            user_id=user.id,
            college_name="Old College",
            course="BCA",
            year_of_study=2,
            degree_duration_years=None,
            current_semester=None,
            skills=["Java"],
            interests=["Backend"],
            target_role="Java Developer",
            domain_id=1,
            hours_per_week=15,
            onboarding_completed=True,
        )
    )
    db_session.commit()

    token = create_access_token(subject=user.id)
    headers = {"Authorization": f"Bearer {token}"}

    got = client.get("/profile", headers=headers)
    assert got.status_code == 200
    body = got.json()
    assert body["current_semester"] is None
    assert body["remaining_semesters"] is None
    assert body["usable_weeks_per_semester"] == 18


def test_existing_valid_profile_preserved_on_partial_update(client):
    headers = get_auth_headers(client, email="r13_preserve@example.com")
    res = client.put(
        "/profile",
        json=_base_payload(
            course="BCA",
            current_semester=5,
            hours_per_week=20,
            usable_weeks_per_semester=19,
            starting_knowledge="Advanced",
        ),
        headers=headers,
    )
    assert res.status_code == 200

    # Partial update omits current_semester, usable_weeks, and starting_knowledge
    partial = _base_payload(
        course="BCA",
        current_semester=None,
        hours_per_week=22,
        usable_weeks_per_semester=None,
        starting_knowledge=None,
    )
    upd = client.put("/profile", json=partial, headers=headers)
    assert upd.status_code == 200
    data = upd.json()
    assert data["current_semester"] == 5
    assert data["year_of_study"] == 3
    assert data["hours_per_week"] == 22
    assert data["usable_weeks_per_semester"] == 19
    assert data["starting_knowledge"] == "Advanced"
    assert data["remaining_semesters"] == 2
    assert data["available_study_hours_per_semester"] == 19 * 22


@patch("app.ai.gemini_client.GeminiClient.generate_structured", side_effect=mock_generate_structured_success)
def test_semester_context_flows_to_curriculum_path_and_plan_generation(
    mock_ai, client, db_session, seeded_programs_units_dom1
):
    headers = get_auth_headers(client, email="r13_flow@example.com")
    res = client.put(
        "/profile",
        json=_base_payload(
            course="BCA",
            current_semester=5,
            hours_per_week=20,
            usable_weeks_per_semester=18,
            starting_knowledge="Master",
            domain_id=1,
            target_role="Java Developer",
        ),
        headers=headers,
    )
    assert res.status_code == 200

    path_res = client.get("/curriculum/path", headers=headers)
    assert path_res.status_code == 200
    path_data = path_res.json()
    assert path_data["year_at_start"] == 3
    assert path_data["current_semester"] == 5
    assert path_data["total_semesters"] == 6
    assert path_data["remaining_semesters"] == 2
    assert path_data["weekly_study_hours"] == 20
    assert path_data["usable_weeks_per_semester"] == 18
    assert path_data["available_study_hours_per_semester"] == 360
    assert path_data["starting_knowledge"] == "Master"

    prompt = build_plan_user_prompt(
        {
            "target_role": "Java Developer",
            "course": "BCA",
            "year_of_study": 3,
            "current_semester": 5,
            "remaining_semesters": 2,
            "hours_per_week": 20,
            "usable_weeks_per_semester": 18,
            "available_study_hours_per_semester": 360,
            "starting_level": "master",
            "starting_knowledge": "Master",
        }
    )
    assert "Semester 5" in prompt
    assert "2 remaining semesters" in prompt
    assert "360 available hrs/semester" in prompt
    assert "Master" in prompt

    plan_res = client.post("/plans/generate", headers=headers)
    assert plan_res.status_code == 201
    assert plan_res.json()["starting_level"] == "master"
