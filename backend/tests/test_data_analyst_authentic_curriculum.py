"""Automated Test Suite for Authentic 26-Week Data Analyst Curriculum (from roadmap.sh/data-analyst).
"""

import pytest
from sqlalchemy import select
from app.database import SessionLocal
from app.models.domain import Domain
from app.models.curriculum import (
    CurriculumWeek,
    CurriculumDay,
    Concept,
    DayTask,
    QuickCheckQuestion,
)
from app.models.plan import Plan, PlanStep


@pytest.fixture(scope="module")
def db():
    session = SessionLocal()
    yield session
    session.close()


def test_data_analyst_domain_and_26_weeks_exist(db):
    """Domain 4 must exist with 26 weeks, exactly matching the 6-month roadmap."""
    domain = db.execute(select(Domain).where(Domain.name == "Data Analyst")).scalar_one_or_none()
    assert domain is not None, "Domain 'Data Analyst' must exist in the database."

    weeks = db.execute(
        select(CurriculumWeek)
        .where(CurriculumWeek.domain_id == domain.id)
        .order_by(CurriculumWeek.week_number)
    ).scalars().all()

    assert len(weeks) == 26, f"Expected exactly 26 weeks for Data Analyst, found {len(weeks)}."

    # Validate progressive roadmap phases across the 26 weeks
    week_titles = [w.title.lower() for w in weeks]
    assert any("lifecycle" in t or "fundamentals" in t for t in week_titles[:2]), "Phase 1 must cover analytics lifecycle."
    assert any("spreadsheet" in t or "excel" in t for t in week_titles[1:4]), "Phase 1 must cover Excel/Spreadsheets."
    assert any("sql" in t or "relational" in t for t in week_titles[3:7]), "Phase 1 must cover SQL foundations & joins."
    assert any("python" in t or "numpy" in t for t in week_titles[6:9]), "Phase 2 must cover Python & NumPy."
    assert any("pandas" in t for t in week_titles[8:11]), "Phase 2 must cover Pandas data wrangling."
    assert any("visualization" in t or "matplotlib" in t or "seaborn" in t for t in week_titles[12:15]), "Phase 3 must cover data visualization."
    assert any("power bi" in t or "tableau" in t for t in week_titles[14:17]), "Phase 3 must cover BI tools (Power BI & Tableau)."
    assert any("statistics" in t or "hypothesis" in t or "regression" in t for t in week_titles[17:22]), "Phase 4 must cover statistics & regression."
    assert any("machine learning" in t or "forecasting" in t or "spark" in t or "capstone" in t for t in week_titles[21:26]), "Phase 5 must cover ML & Capstone."


def test_182_days_structure_and_rhythm(db):
    """All 26 weeks must contain 7 days each, totalling 182 days with authentic rhythm."""
    domain = db.execute(select(Domain).where(Domain.name == "Data Analyst")).scalar_one()

    weeks = db.execute(
        select(CurriculumWeek).where(CurriculumWeek.domain_id == domain.id)
    ).scalars().all()

    total_days = 0
    for week in weeks:
        days = db.execute(
            select(CurriculumDay)
            .where(CurriculumDay.week_id == week.id)
            .order_by(CurriculumDay.day_number)
        ).scalars().all()

        assert len(days) == 7, f"Week {week.week_number} must have 7 days, found {len(days)}."
        total_days += len(days)

        # Day 6 is hands-on project / case study
        day_6 = next(d for d in days if d.day_number == 6)
        assert "project" in day_6.title.lower() or "case study" in day_6.title.lower() or "simulator" in day_6.title.lower() or "pipeline" in day_6.title.lower() or "presentation" in day_6.title.lower()

        # Day 7 is recap & review
        day_7 = next(d for d in days if d.day_number == 7)
        assert "recap" in day_7.title.lower() or "checkpoint" in day_7.title.lower() or "retrospective" in day_7.title.lower() or "graduation" in day_7.title.lower()

    assert total_days == 182, f"Expected 182 total days, found {total_days}."


def test_concept_four_pillars_and_no_generic_fallbacks(db):
    """Every concept in Data Analyst curriculum must have all 4 essential pillars and NO code_trace fallback."""
    domain = db.execute(select(Domain).where(Domain.name == "Data Analyst")).scalar_one()

    weeks = db.execute(select(CurriculumWeek).where(CurriculumWeek.domain_id == domain.id)).scalars().all()
    week_ids = [w.id for w in weeks]

    days = db.execute(select(CurriculumDay).where(CurriculumDay.week_id.in_(week_ids))).scalars().all()
    day_ids = [d.id for d in days]

    concepts = db.execute(select(Concept).where(Concept.day_id.in_(day_ids))).scalars().all()
    assert len(concepts) >= 600, f"Expected at least 600 concepts across 182 days, found {len(concepts)}."

    valid_visualizers = {
        "excel_grid",
        "table_ops",
        "sql_stepper",
        "stats_calculator",
        "sql_joins",
        "database_b_tree",
        "array_memory_layout",
        "http_request_response",
        "loop_execution_flow",
    }

    for c in concepts:
        blocks = c.content_blocks
        block_types = {b.get("type") for b in blocks if isinstance(b, dict)}

        # Pillar 3: 3D / Architectural Visualizer - NO code_trace fallback
        assert "visual" in block_types, f"Concept {c.id} missing Pillar 3 (Visualizer)."
        vis_block = next(b for b in blocks if b.get("type") == "visual")
        vis_key = vis_block.get("visualizer")
        assert vis_key in valid_visualizers, f"Concept {c.id} ({c.title}) has invalid visualizer '{vis_key}'."

        # Pillar 1: Theory Deep-Dive
        assert "theory_deep_dive" in block_types or "points" in block_types, f"Concept {c.id} missing Pillar 1 (Theory)."
        theory_block = next((b for b in blocks if b.get("type") == "theory_deep_dive"), None)
        if theory_block:
            assert len(theory_block.get("paragraphs", [])) >= 2, f"Concept {c.id} theory must have multi-paragraph depth."
            assert len(theory_block.get("mechanics", [])) >= 3, f"Concept {c.id} must have step-by-step engine mechanics."

        # Pillar 2: Working Example
        assert "example" in block_types, f"Concept {c.id} missing Pillar 2 (Example)."
        ex_block = next(b for b in blocks if b.get("type") == "example")
        assert len(ex_block.get("code", "").strip()) > 10, f"Concept {c.id} must have executable example code."

        # Pillar 3: 3D / Architectural Visualizer
        assert "visual" in block_types, f"Concept {c.id} missing Pillar 3 (Visualizer)."
        vis_block = next(b for b in blocks if b.get("type") == "visual")
        assert vis_block.get("visualizer") in valid_visualizers

        # Pillar 4: Real Practice Problem
        assert "program" in block_types, f"Concept {c.id} missing Pillar 4 (Practice Task)."
        prog_block = next(b for b in blocks if b.get("type") == "program")
        assert len(prog_block.get("code", "").strip()) > 10, f"Concept {c.id} must have starter code."


def test_student_plans_synchronized_for_data_analyst(db):
    """Enrolled Data Analyst students (e.g. abhi@gmail.com Plan 5) must have 26 milestone plan steps."""
    plans = db.execute(select(Plan).where(Plan.target_role == "Data Analyst")).scalars().all()
    assert len(plans) >= 2, "Expected at least 2 existing Data Analyst student plans in DB."

    for p in plans:
        steps = db.execute(
            select(PlanStep).where(PlanStep.plan_id == p.id)
        ).scalars().all()
        assert len(steps) >= 26, f"Plan {p.id} must have at least 26 weekly milestone steps, found {len(steps)}."
