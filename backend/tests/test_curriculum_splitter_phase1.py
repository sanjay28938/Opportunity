"""Tests for Phase 1 Curriculum Splitter Service.

Verifies:
- All 5 BCA / MCA program and year combinations
- College-level overrides via CollegeProgramSetting
- Tier filtering (essential, standard, deep)
- Mastered-unit skipping
- Project boundary preference within 15 hours
- Edge cases: empty units, fewer units than sets, single set
- Weekly hours formula: round(set_hours / 26.0, 2)
- Real 26-unit Full Stack curriculum breakdown
- End-to-end database generation of StudentPath and StudentPathSets
"""

from pathlib import Path
import pytest
from sqlalchemy import select

from app.models.college import College
from app.models.curriculum_engine import (
    CollegeProgramSetting,
    CurriculumUnit,
    Program,
    StudentPath,
    StudentPathSet,
)
from app.models.domain import Domain
from app.models.user import User
from app.services.curriculum_splitter_service import (
    get_program_year_settings,
    split_units_into_sets,
    generate_student_path,
)
from scripts.import_units import parse_markdown_units


# Synthetic Unit Helper
class MockUnit:
    def __init__(self, code: str, title: str, tier: str, hours: float, is_project: bool = False, id: int | None = None):
        self.id = id
        self.code = code
        self.title = title
        self.tier = tier
        self.hours = hours
        self.is_project = is_project


def test_default_program_year_settings(db_session):
    """Verify all 5 standard program and year combinations resolve accurately."""
    # BCA Year 1 -> 4 sets, all tiers
    sets, tiers = get_program_year_settings(db_session, college_id=None, program_code="BCA", year_of_study=1)
    assert sets == 4
    assert tiers == ["essential", "standard", "deep"]

    # BCA Year 2 -> 3 sets, essential + standard
    sets, tiers = get_program_year_settings(db_session, college_id=None, program_code="BCA", year_of_study=2)
    assert sets == 3
    assert tiers == ["essential", "standard"]

    # BCA Year 3 -> 2 sets, essential only
    sets, tiers = get_program_year_settings(db_session, college_id=None, program_code="BCA", year_of_study=3)
    assert sets == 2
    assert tiers == ["essential"]

    # MCA Year 1 -> 3 sets, essential + standard
    sets, tiers = get_program_year_settings(db_session, college_id=None, program_code="MCA", year_of_study=1)
    assert sets == 3
    assert tiers == ["essential", "standard"]

    # MCA Year 2 -> 2 sets, essential only
    sets, tiers = get_program_year_settings(db_session, college_id=None, program_code="MCA", year_of_study=2)
    assert sets == 2
    assert tiers == ["essential"]


def test_college_program_setting_override(db_session):
    """Verify college-specific custom overrides supersede default program settings."""
    # Ensure Program exists
    bca = db_session.execute(select(Program).where(Program.code == "BCA")).scalar_one_or_none()
    if not bca:
        bca = Program(code="BCA", name="Bachelor of Computer Applications", total_years=3)
        db_session.add(bca)
        db_session.flush()

    # Create custom college setting: Year 1 custom set to 2 sets, essential only
    setting = CollegeProgramSetting(
        college_id=1,
        program_id=bca.id,
        years_to_sets={"1": 2, "2": 2, "3": 1},
        tiers_by_year={
            "1": ["essential"],
            "2": ["essential"],
            "3": ["essential"],
        },
    )
    db_session.add(setting)
    db_session.commit()

    sets, tiers = get_program_year_settings(db_session, college_id=1, program_code="BCA", year_of_study=1)
    assert sets == 2
    assert tiers == ["essential"]


def test_tier_filtering_in_splitter():
    """Verify splitter strictly filters units by allowed tiers."""
    units = [
        MockUnit("U01", "HTML", "essential", 20.0),
        MockUnit("U02", "CSS", "essential", 20.0),
        MockUnit("U03", "React", "standard", 30.0),
        MockUnit("U04", "Docker", "deep", 40.0),
    ]

    # Only essential
    res_essential = split_units_into_sets(units, set_count=2, allowed_tiers=["essential"])
    all_codes = [code for s in res_essential for code in s["unit_codes"]]
    assert all_codes == ["U01", "U02"]

    # Essential + standard
    res_std = split_units_into_sets(units, set_count=2, allowed_tiers=["essential", "standard"])
    all_codes_std = [code for s in res_std for code in s["unit_codes"]]
    assert all_codes_std == ["U01", "U02", "U03"]


def test_mastered_units_skipping():
    """Verify mastered units are excluded and remaining units are partitioned accurately."""
    units = [
        MockUnit("U01", "HTML", "essential", 20.0),
        MockUnit("U02", "CSS", "essential", 20.0),
        MockUnit("U03", "JS", "essential", 20.0),
        MockUnit("U04", "DOM", "essential", 20.0),
    ]

    res = split_units_into_sets(
        units,
        set_count=2,
        allowed_tiers=["essential"],
        mastered_unit_codes=["U01", "U03"],
    )
    all_codes = [code for s in res for code in s["unit_codes"]]
    assert "U01" not in all_codes
    assert "U03" not in all_codes
    assert all_codes == ["U02", "U04"]
    assert res[0]["hours"] == 20.0
    assert res[1]["hours"] == 20.0


def test_project_boundary_preference_within_15h():
    """Verify splitter prioritizes snapping to project units when within 15 hours of target."""
    # Target for 2 sets: total = 200h, target = 100h.
    # U01: 45h (cum: 45h)
    # U02: 45h (is_project=True, cum: 90h) -> dist to 100h is 10h (<= 15h)
    # U03: 12h (is_project=False, cum: 102h) -> dist to 100h is 2h (closer, but NOT a project)
    # U04: 98h (cum: 200h)
    units = [
        MockUnit("U01", "HTML/CSS", "essential", 45.0, is_project=False),
        MockUnit("U02", "Frontend Capstone", "essential", 45.0, is_project=True),
        MockUnit("U03", "Intro Node", "essential", 12.0, is_project=False),
        MockUnit("U04", "Full Stack", "essential", 98.0, is_project=False),
    ]

    res = split_units_into_sets(units, set_count=2, allowed_tiers=["essential"])
    assert len(res) == 2

    # Set 1 must include U01 and U02, concluding with the project unit U02
    assert res[0]["unit_codes"] == ["U01", "U02"]
    assert res[0]["hours"] == 90.0
    assert res[1]["unit_codes"] == ["U03", "U04"]
    assert res[1]["hours"] == 110.0


def test_edge_cases():
    """Verify edge conditions: empty units, fewer units than sets, single set."""
    # 1. Empty units
    empty_res = split_units_into_sets([], set_count=3)
    assert len(empty_res) == 3
    assert all(s["hours"] == 0.0 and len(s["units"]) == 0 for s in empty_res)

    # 2. Fewer units than sets: 2 units, 3 sets
    units = [
        MockUnit("U01", "Unit 1", "essential", 15.0),
        MockUnit("U02", "Unit 2", "essential", 25.0),
    ]
    few_res = split_units_into_sets(units, set_count=3, allowed_tiers=["essential"])
    assert len(few_res) == 3
    assert few_res[0]["unit_codes"] == ["U01"]
    assert few_res[1]["unit_codes"] == ["U02"]
    assert few_res[2]["unit_codes"] == []

    # 3. Single set (set_count = 1)
    single_res = split_units_into_sets(units, set_count=1, allowed_tiers=["essential"])
    assert len(single_res) == 1
    assert single_res[0]["unit_codes"] == ["U01", "U02"]
    assert single_res[0]["hours"] == 40.0

    # 4. Weekly hours formula
    assert few_res[0]["weekly_hours"] == round(15.0 / 26.0, 2)
    assert few_res[1]["weekly_hours"] == round(25.0 / 26.0, 2)


def test_full_stack_curriculum_real_breakdown():
    """Verify the real 26 units from full_stack_units.md against BCA/MCA rules."""
    units_file = Path(__file__).resolve().parent.parent / "data" / "curriculum" / "full_stack_units.md"
    assert units_file.exists(), f"File {units_file} not found"

    raw_units = parse_markdown_units(units_file)
    assert len(raw_units) == 26
    total_curriculum_hours = sum(u["hours"] for u in raw_units)
    assert total_curriculum_hours == 895.0

    # 1. BCA Year 1: 4 sets, all tiers
    bca_y1 = split_units_into_sets(raw_units, set_count=4, allowed_tiers=["essential", "standard", "deep"])
    assert len(bca_y1) == 4
    all_y1_codes = [code for s in bca_y1 for code in s["unit_codes"]]
    assert len(all_y1_codes) == 26
    assert sum(s["hours"] for s in bca_y1) == 895.0
    for s in bca_y1:
        assert len(s["units"]) >= 1
        assert s["weekly_hours"] == round(s["hours"] / 26.0, 2)

    # 2. BCA Year 2: 3 sets, essential + standard
    bca_y2 = split_units_into_sets(raw_units, set_count=3, allowed_tiers=["essential", "standard"])
    assert len(bca_y2) == 3
    all_y2_codes = [code for s in bca_y2 for code in s["unit_codes"]]
    # U01 to U19 are essential and standard (19 units)
    assert len(all_y2_codes) == 19
    for s in bca_y2:
        assert len(s["units"]) >= 1

    # 3. BCA Year 3: 2 sets, essential only
    bca_y3 = split_units_into_sets(raw_units, set_count=2, allowed_tiers=["essential"])
    assert len(bca_y3) == 2
    all_y3_codes = [code for s in bca_y3 for code in s["unit_codes"]]
    # U01 to U09 are essential (9 units)
    assert len(all_y3_codes) == 9
    assert all_y3_codes == [f"U0{i}" for i in range(1, 10)]
    for s in bca_y3:
        assert len(s["units"]) >= 1


def test_generate_student_path_db(db_session):
    """Verify database persistence of StudentPath and StudentPathSets."""
    # Ensure BCA Program exists
    bca = db_session.execute(select(Program).where(Program.code == "BCA")).scalar_one_or_none()
    if not bca:
        bca = Program(code="BCA", name="Bachelor of Computer Applications", total_years=3)
        db_session.add(bca)
        db_session.flush()

    # Ensure Domain exists
    domain = db_session.execute(select(Domain).where(Domain.id == 3)).scalar_one_or_none()
    if not domain:
        domain = Domain(id=3, name="Full Stack Web Developer", description="Full stack engineering")
        db_session.add(domain)
        db_session.flush()

    # Ensure sample student User exists
    user = User(
        email="test_student_bca@example.com",
        full_name="Test BCA Student",
        hashed_password="hashed_dummy_password",
        role="student",
        college_id=1,
    )
    db_session.add(user)
    db_session.flush()

    # Seed 5 sample units in DB
    units = [
        CurriculumUnit(domain_id=domain.id, code="U01", title="HTML", hours=20.0, tier="essential", order_index=0, summary="s1"),
        CurriculumUnit(domain_id=domain.id, code="U02", title="CSS", hours=20.0, tier="essential", order_index=1, summary="s2"),
        CurriculumUnit(domain_id=domain.id, code="U03", title="JS", hours=30.0, tier="essential", order_index=2, summary="s3"),
        CurriculumUnit(domain_id=domain.id, code="U04", title="React", hours=30.0, tier="standard", order_index=3, summary="s4"),
        CurriculumUnit(domain_id=domain.id, code="U05", title="Docker", hours=40.0, tier="deep", order_index=4, summary="s5"),
    ]
    db_session.add_all(units)
    db_session.flush()

    # Generate StudentPath for BCA Year 1 (4 sets, all tiers)
    path = generate_student_path(
        db=db_session,
        student_id=user.id,
        domain_id=domain.id,
        program_code="BCA",
        year_of_study=1,
        college_id=1,
    )

    assert path.id is not None
    assert path.student_id == user.id
    assert path.set_count == 4
    assert len(path.sets) == 4
    assert path.sets[0].status == "unlocked"
    assert path.sets[1].status == "locked"
    assert path.sets[2].status == "locked"
    assert path.sets[3].status == "locked"
