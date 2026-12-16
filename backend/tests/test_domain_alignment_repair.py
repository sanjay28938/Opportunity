"""Regression tests for the domain/curriculum alignment repair.

Covers:
- Template classification: every one of the 10 domains (and unknown roles)
  gets its OWN curriculum — never the Full Stack (web) fallback.
- Diagnostic question bank composition for domains 5-10.
- Data Engineer roadmap spec completeness (182 days).
- Assembly checkpoint cadence (20-day checkpoints over week phases).
- "Mark done" mastery gate: blocked without evidence, allowed after the
  linked lesson/task evidence exists, unmarking always allowed.
"""
from collections import Counter

import pytest
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.ai.template_generator import generate_template_plan, resolve_domain_key
from app.curriculum.diagnostic_questions import DIAGNOSTIC_QUESTIONS
from app.curriculum.roadmap_curriculum import concept_id, day_records, domain_keys
from app.models.curriculum import Concept, CurriculumDay, CurriculumWeek, DayTask
from app.models.domain import Domain
from app.models.plan import Plan, PlanStep
from app.models.profile import Profile
from app.models.user import User
from app.services.curriculum_assembly_service import assemble_full_plan
from app.services.diagnostic_service import REQUIRED_COMPOSITION
from app.services.plan_service import toggle_plan_step

ROLES = [
    "Java Developer",
    "Python Developer",
    "Full Stack Web Developer",
    "Data Analyst",
    "Forward Deployed Engineer",
    "Backend Developer",
    "Data Scientist",
    "AI / Machine Learning Engineer",
    "Data Engineer",
    "UI/UX Designer",
]

EXPECTED_KEYS = {
    "Java Developer": "java",
    "Python Developer": "python",
    "Full Stack Web Developer": "full_stack",
    "Data Analyst": "data_analyst",
    "Forward Deployed Engineer": "fde",
    "Backend Developer": "backend",
    "Data Scientist": "data_scientist",
    "AI / Machine Learning Engineer": "ai_ml",
    "Data Engineer": "data_engineer",
    "UI/UX Designer": "ui_ux",
}

# Phase-1 marker that must appear for each domain (domain-faithful content).
FIRST_PHASE_MARKERS = {
    "Java Developer": "Java",
    "Python Developer": "Python",
    "Full Stack Web Developer": "HTML5",
    "Data Analyst": "Data",
    "Forward Deployed Engineer": "Customer Discovery",
    "Backend Developer": "HTTP",
    "Data Scientist": "Statistics",
    "AI / Machine Learning Engineer": "Deep Learning",
    "Data Engineer": "SQL for Data Engineering",
    "UI/UX Designer": "Design Foundations",
}

# Cross-domain contamination that must never appear in another domain's phases.
FORBIDDEN_BY_ROLE = {
    "Java Developer": ["HTML5", "CSS3 Box Model", "React"],
    "Python Developer": ["HTML5", "Spring Boot"],
    "Data Analyst": ["HTML5", "Spring Boot", "React Components"],
    "Forward Deployed Engineer": ["HTML5", "CSS3 Box Model", "React Components"],
    "Backend Developer": ["HTML5 Semantic", "CSS3 Box Model"],
    "Data Scientist": ["HTML5", "Spring Boot", "React Components"],
    "AI / Machine Learning Engineer": ["HTML5", "CSS3 Box Model", "React Components", "Syntax Scaffolding"],
    "Data Engineer": ["HTML5", "CSS3 Box Model", "React Components"],
    "UI/UX Designer": ["HTML5 Semantic", "Spring Boot", "PyTorch"],
}


def _roadmap_text(plan) -> str:
    parts = []
    for phase in plan.roadmap.phases:
        parts.append(phase.name)
        for step in phase.steps:
            parts.append(step.title)
            parts.extend(step.key_topics)
    return " | ".join(parts)


def test_resolve_domain_key_all_domains_and_unknown():
    for role, key in EXPECTED_KEYS.items():
        assert resolve_domain_key(role) == key, role
    assert resolve_domain_key("Underwater Basket Weaver") is None
    assert resolve_domain_key("") is None


def test_template_plans_are_domain_faithful():
    for role in ROLES:
        plan = generate_template_plan(
            {"target_role": role, "duration_months": 6, "starting_level": "beginner", "skills": ["Python"]}
        )
        text = _roadmap_text(plan)
        assert FIRST_PHASE_MARKERS[role].lower() in plan.roadmap.phases[0].name.lower(), role
        for forbidden in FORBIDDEN_BY_ROLE.get(role, []):
            assert forbidden.lower() not in text.lower(), f"{role} contaminated with {forbidden!r}"
        # Checkpoint topics come from the domain's own first phase.
        assert plan.checkpoint_schedule[0].phase_name == plan.roadmap.phases[0].name
        assert plan.checkpoint_schedule[0].target_concepts, role


def test_unknown_role_never_gets_web_curriculum():
    plan = generate_template_plan(
        {"target_role": "Underwater Basket Weaver", "duration_months": 6, "starting_level": "beginner"}
    )
    text = _roadmap_text(plan)
    assert "HTML5" not in text
    assert "Underwater Basket Weaver" in plan.roadmap.phases[0].name


def test_diagnostic_question_bank_composition_domains_5_to_10():
    expected = {
        (lvl, pat): n
        for lvl, pats in REQUIRED_COMPOSITION.items()
        for pat, n in pats.items()
    }
    for domain_id in range(5, 11):
        questions = DIAGNOSTIC_QUESTIONS[domain_id]
        assert len(questions) == 30, domain_id
        counts = Counter((d, p) for d, p, *_ in questions)
        assert dict(counts) == expected, domain_id
        texts = [q[3] for q in questions]
        assert len(texts) == len(set(texts)), domain_id
        for _d, _p, _s, text, options, correct, _expl in questions:
            assert len(options) == 4 and len(set(options)) == 4, text
            assert correct in options, text


def test_data_engineer_roadmap_spec_complete():
    assert "data_engineer" in domain_keys()
    days = day_records("data_engineer")
    assert len(days) == 182
    ids = {concept_id("data_engineer", r["week"], r["day"]) for r in days}
    assert len(ids) == 182
    assert [r["week"] for r in days] == sorted(r["week"] for r in days)
    assert {r["stage"] for r in days} == set(range(1, 11))


def _seed_domain_week_day_concept(db: Session):
    domain = Domain(name="AI / Machine Learning Engineer", description="test")
    db.add(domain)
    db.flush()
    user = User(email="gate@example.com", hashed_password="x", full_name="Gate Tester", role="student")
    db.add(user)
    db.flush()
    profile = Profile(
        user_id=user.id,
        college_name="Test College",
        domain_id=domain.id,
        target_role="AI / Machine Learning Engineer",
        course="B.Tech",
        year_of_study=3,
        current_semester=5,
        degree_duration_years=4,
        hours_per_week=15,
        onboarding_completed=True,
    )
    db.add(profile)
    week = CurriculumWeek(domain_id=domain.id, week_number=1, title="Deep Learning Foundations", goal="g", status="published")
    db.add(week)
    db.flush()
    day = CurriculumDay(week_id=week.id, day_number=1, title="Deep Learning Foundations Day 1", goal="g", status="published")
    db.add(day)
    db.flush()
    concept = Concept(
        id="gate_w1d1_c1",
        day_id=day.id,
        order_index=1,
        title="Perceptrons & Activations",
        estimated_minutes=10,
        is_core=True,
        difficulty="basic",
        content_blocks=[],
        status="published",
    )
    db.add(concept)
    task = DayTask(
        day_id=day.id,
        task_key="gate_task_1",
        task_type="write_code",
        title="Implement a perceptron",
        statement="Write a perceptron for AND.",
        verification_criteria="Outputs correct for all rows.",
        reference_solution="def perceptron(x): return int(sum(x) >= 2)",
    )
    db.add(task)
    db.flush()
    return user, profile, domain, week, day, concept, task


def test_toggle_gate_requires_evidence_then_allows(db_session: Session):
    from app.services.curriculum_service import complete_concept_for_student, submit_task_attempt

    user, _profile, _domain, _week, day, concept, task = _seed_domain_week_day_concept(db_session)
    plan = Plan(user_id=user.id, target_role="AI / Machine Learning Engineer", result_json={}, duration_months=6)
    db_session.add(plan)
    db_session.flush()
    learn_step = PlanStep(
        plan_id=plan.id,
        phase_name="Week 1: Deep Learning Foundations",
        title="Day 1: Deep Learning Foundations (Concepts & Visuals)",
        description="learn",
        estimated_hours=2,
        step_type="learn",
        order_index=1,
        checkpoint_index=1,
    )
    practice_step = PlanStep(
        plan_id=plan.id,
        phase_name="Week 1: Deep Learning Foundations",
        title="Day 1: Hands-on Practice Drills",
        description="practice",
        estimated_hours=2,
        step_type="practice",
        order_index=2,
        checkpoint_index=1,
    )
    db_session.add_all([learn_step, practice_step])
    db_session.commit()

    # 1. No evidence yet -> practice step blocked, learn step blocked.
    with pytest.raises(HTTPException) as exc_practice:
        toggle_plan_step(db_session, practice_step.id, user.id)
    assert exc_practice.value.status_code == 409
    with pytest.raises(HTTPException) as exc_learn:
        toggle_plan_step(db_session, learn_step.id, user.id)
    assert exc_learn.value.status_code == 409

    # 2. Complete the concept -> learn step may be marked done.
    complete_concept_for_student(db_session, user.id, concept.id)
    done = toggle_plan_step(db_session, learn_step.id, user.id)
    assert done is not None and done.is_done is True

    # 3. Unmarking is always allowed.
    undone = toggle_plan_step(db_session, learn_step.id, user.id)
    assert undone is not None and undone.is_done is False

    # 4. Submit the day's task -> practice step may be marked done.
    submit_task_attempt(db_session, user.id, task.id, "My perceptron implementation attempt text here.")
    done_practice = toggle_plan_step(db_session, practice_step.id, user.id)
    assert done_practice is not None and done_practice.is_done is True


def test_assemble_full_plan_checkpoint_cadence(db_session: Session):
    domain = Domain(name="Data Engineer", description="test")
    db_session.add(domain)
    db_session.flush()
    for week_num in range(1, 27):
        week = CurriculumWeek(
            domain_id=domain.id,
            week_number=week_num,
            title=f"Data Engineer Week {week_num}",
            goal="g",
            status="published",
        )
        db_session.add(week)
        db_session.flush()
        day = CurriculumDay(week_id=week.id, day_number=1, title=f"DE Day {week_num}", goal="g", status="published")
        db_session.add(day)
        db_session.flush()
        db_session.add(
            Concept(
                id=f"de_w{week_num}d1_c1",
                day_id=day.id,
                order_index=1,
                title=f"Data Engineer Concept {week_num}",
                estimated_minutes=10,
                is_core=True,
                difficulty="basic",
                content_blocks=[],
                status="published",
            )
        )
    db_session.commit()

    plan_result = assemble_full_plan(
        db=db_session,
        profile_dict={
            "target_role": "Data Engineer",
            "duration_months": 6,
            "starting_level": "beginner",
            "diagnostic_score": 40.0,
        },
        domain_id=domain.id,
    )
    assert len(plan_result.roadmap.phases) == 26
    assert plan_result.roadmap.phases[0].name.startswith("Week 1:")
    # 6 months at 20-day cadence = 9 checkpoints (not 26, one per week).
    assert len(plan_result.checkpoint_schedule) == 9
    assert all(c.phase_name.startswith("Week") for c in plan_result.checkpoint_schedule)
    assert all(c.target_concepts for c in plan_result.checkpoint_schedule)
    assert all(
        len(c.target_concepts) == len(set(c.target_concepts))
        for c in plan_result.checkpoint_schedule
    )
    assert "Data Engineer" in plan_result.checkpoint_schedule[0].phase_name
