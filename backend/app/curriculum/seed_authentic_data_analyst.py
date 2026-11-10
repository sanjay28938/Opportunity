"""Seeder for the Authentic 26-Week / 182-Day Data Analyst Study Plan into OpportunityAI (Domain 4).

Ingests the roadmap from roadmap.sh/data-analyst, structures 182 days with authentic
multi-paragraph theory deep-dives, executable code examples, interactive Pack D visualizers,
and coding challenges with auto-graders.
"""

import logging
from sqlalchemy import select, delete
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.domain import Domain
from app.models.plan import Plan, PlanStep
from app.models.curriculum import (
    CurriculumWeek,
    CurriculumDay,
    Concept,
    QuickCheckQuestion,
    DayTask,
    TaskHint,
)
from app.curriculum.data_analyst_knowledge import (
    DATA_ANALYST_WEEK_BLUEPRINTS,
    synthesize_data_analyst_concept,
)

logger = logging.getLogger("opportunity.curriculum.data_analyst_seeder")
logging.basicConfig(level=logging.INFO)


def seed_data_analyst_curriculum(db: Session) -> dict[str, int]:
    """Seeds the full 26-week authentic Data Analyst curriculum into Domain 4."""
    domain = db.execute(select(Domain).where(Domain.id == 4)).scalar_one_or_none()
    if not domain:
        domain = db.execute(select(Domain).where(Domain.name == "Data Analyst")).scalar_one_or_none()
    if not domain:
        domain = Domain(
            id=4,
            name="Data Analyst",
            description="Data wrangling, SQL analytics, statistical exploration, and business dashboard visualization.",
        )
        db.add(domain)
        db.flush()
        logger.info("Created Domain 4 (Data Analyst)")

    counts = {"weeks": 0, "days": 0, "concepts": 0, "tasks": 0, "questions": 0}
    visualizer_counts: dict[str, int] = {}

    # Inspect existing weeks for Domain 4
    existing_weeks = {
        w.week_number: w
        for w in db.execute(select(CurriculumWeek).where(CurriculumWeek.domain_id == domain.id)).scalars().all()
    }

    for w_blueprint in DATA_ANALYST_WEEK_BLUEPRINTS:
        w_num = w_blueprint["week_number"]
        w_title = w_blueprint["title"]
        w_goal = w_blueprint["goal"]

        week_obj = existing_weeks.get(w_num)
        if not week_obj:
            week_obj = CurriculumWeek(
                domain_id=domain.id,
                week_number=w_num,
                title=w_title,
                goal=w_goal,
                status="published",
                version=1,
            )
            db.add(week_obj)
            db.flush()
            counts["weeks"] += 1
            existing_weeks[w_num] = week_obj
        else:
            week_obj.title = w_title
            week_obj.goal = w_goal
            week_obj.status = "published"
            db.flush()

        existing_days = {
            d.day_number: d
            for d in db.execute(select(CurriculumDay).where(CurriculumDay.week_id == week_obj.id)).scalars().all()
        }

        for day_data in w_blueprint["days"]:
            d_num = day_data["day_number"]
            d_title = day_data["title"]
            d_goal = day_data["goal"]
            d_prepare = day_data.get("prepare_items", ["Review day concepts"])
            topics = day_data.get("topics", [d_title])

            day_obj = existing_days.get(d_num)
            if not day_obj:
                day_obj = CurriculumDay(
                    week_id=week_obj.id,
                    day_number=d_num,
                    title=d_title,
                    goal=d_goal,
                    estimated_minutes=150,
                    prepare_items=d_prepare,
                    recap_questions=[],
                    status="published",
                    version=1,
                )
                db.add(day_obj)
                db.flush()
                counts["days"] += 1
                existing_days[d_num] = day_obj
            else:
                day_obj.title = d_title
                day_obj.goal = d_goal
                day_obj.prepare_items = d_prepare
                day_obj.status = "published"
                db.flush()

            existing_concepts = {
                c.order_index: c
                for c in db.execute(select(Concept).where(Concept.day_id == day_obj.id)).scalars().all()
            }

            for t_idx, topic_title in enumerate(topics, start=1):
                concept_id = f"d4_w{w_num}d{d_num}_c{t_idx}"
                concept_data = synthesize_data_analyst_concept(w_num, d_num, topic_title, d_title)

                vis_key = concept_data["visualizer"]
                visualizer_counts[vis_key] = visualizer_counts.get(vis_key, 0) + 1

                lang = "sql" if "sql" in topic_title.lower() or w_num in [4, 5, 6] else "python"

                content_blocks = [
                    {
                        "type": "theory_deep_dive",
                        "title": f"Technical Deep-Dive: {concept_data['title']}",
                        "paragraphs": concept_data.get("paragraphs", []),
                        "formal_foundations": concept_data.get("formal_foundations", []),
                        "analogy": concept_data["analogy"],
                        "mechanics_explanation": concept_data.get("mechanics_explanation", ""),
                        "mechanics": concept_data.get("mechanics", []),
                        "problem_solved": concept_data["problem_solved"],
                        "code_anatomy": concept_data.get("code_anatomy", []),
                        "failure_modes": concept_data.get("failure_modes", []),
                        "tradeoffs_matrix": concept_data.get("tradeoffs_matrix", {}),
                        "interview_qa": concept_data.get("interview_qa", []),
                    },
                    {
                        "type": "points",
                        "items": [
                            {
                                "text": f"Technical Overview: {concept_data['title']}",
                                "paragraphs": concept_data.get("paragraphs", []),
                                "subpoints": [
                                    concept_data["paragraphs"][0] if concept_data.get("paragraphs") else "",
                                    f"Intuitive Analogy: {concept_data['analogy']}",
                                    f"Production Application: {concept_data['problem_solved']}",
                                ] + concept_data.get("mechanics", []),
                            }
                        ],
                    },
                    {
                        "type": "takeaway",
                        "title": f"Key Takeaway & Mental Model: {concept_data['title']}",
                        "content": concept_data["takeaway"],
                    },
                    {
                        "type": "example",
                        "title": f"Working Example: {concept_data['title']}",
                        "explanation": f"Hands-on syntax illustrating {concept_data['title']} in production workflows:",
                        "code": concept_data["example_code"],
                        "output": concept_data["example_output"],
                    },
                    {
                        "type": "visual",
                        "visualizer": vis_key,
                        "params": {
                            "lessonLabel": f"Week {w_num} · Day {d_num} · {concept_data['title']}",
                            "language": lang,
                            "code": concept_data["example_code"],
                            "conceptId": concept_id,
                        },
                        "steps": [
                            {"caption": f"Step 1: Initialize analytical context for {concept_data['title']}"},
                            {"caption": f"Step 2: Execute data transformation and verify bounds for {concept_data['title']}"},
                            {"caption": f"Step 3: Output summary metric and deliver insight for {concept_data['title']}"},
                        ],
                        "alt_text": f"Interactive visualization model for {concept_data['title']}",
                    },
                    {
                        "type": "program",
                        "title": f"Practice Task: {concept_data['title']}",
                        "goal": concept_data.get("problem_statement") or f"Implement and verify {concept_data['title']}.",
                        "code": concept_data["starter_code"],
                        "expected_output": concept_data["expected_output"],
                        "steps": [
                            {"line": 1, "explanation": "Inspect starter scaffold and initialize variables/queries."},
                            {"line": 2, "explanation": "Execute transformation logic and verify outputs."},
                        ],
                    },
                ]

                c_obj = existing_concepts.get(t_idx)
                if not c_obj:
                    c_obj = Concept(
                        id=concept_id,
                        day_id=day_obj.id,
                        order_index=t_idx,
                        title=concept_data["title"],
                        estimated_minutes=30,
                        is_core=True,
                        difficulty="basic" if w_num <= 6 else ("intermediate" if w_num <= 17 else "advanced"),
                        prerequisites=[],
                        content_blocks=content_blocks,
                    )
                    db.add(c_obj)
                    db.flush()
                    counts["concepts"] += 1
                    existing_concepts[t_idx] = c_obj
                else:
                    c_obj.title = concept_data["title"]
                    c_obj.content_blocks = content_blocks
                    db.flush()

                # Quick check questions
                existing_q = db.execute(
                    select(QuickCheckQuestion).where(QuickCheckQuestion.concept_id == c_obj.id)
                ).scalars().all()

                if not existing_q:
                    q1 = QuickCheckQuestion(
                        concept_id=c_obj.id,
                        order_index=1,
                        question=f"In {concept_data['title']}, what is the primary analytical objective?",
                        options=[
                            concept_data["paragraphs"][0][:140] if concept_data.get("paragraphs") else "Data transformation",
                            "To bypass schema validation and cause silent calculation errors",
                            "To truncate all numerical precision to zero",
                            "To delete the database backup files automatically",
                        ],
                        correct_option_index=0,
                        explanation=f"{concept_data['title']} enforces rigorous data standards and accurate calculation.",
                    )
                    q2 = QuickCheckQuestion(
                        concept_id=c_obj.id,
                        order_index=2,
                        question=f"What real-world problem does {concept_data['title']} directly resolve?",
                        options=[
                            "Unbounded server CPU utilization during sleep mode",
                            concept_data["problem_solved"][:140],
                            "Disabling network connectivity on client workstations",
                            "Deleting customer records without transaction logs",
                        ],
                        correct_option_index=1,
                        explanation=f"Directly solves: {concept_data['problem_solved'][:120]}.",
                    )
                    db.add(q1)
                    db.add(q2)
                    counts["questions"] += 2

            # Day Task
            existing_task = db.execute(
                select(DayTask).where(DayTask.day_id == day_obj.id)
            ).scalars().first()

            if not existing_task:
                first_topic = topics[0] if topics else d_title
                first_concept_data = synthesize_data_analyst_concept(w_num, d_num, first_topic, d_title)
                lang = "sql" if "sql" in first_topic.lower() or w_num in [4, 5, 6] else "python"

                task_obj = DayTask(
                    day_id=day_obj.id,
                    task_key=f"task_d4_w{w_num}d{d_num}",
                    task_type="mini_build" if d_num == 6 else "write_code",
                    title=f"Day {d_num} Task: {d_title}",
                    statement=f"Implement an end-to-end analytical solution for '{d_title}'. Review the concepts, write verified code, and confirm that all metrics match expected outputs.",
                    requires_concepts=topics,
                    verification_criteria=f"Verify complete execution of {d_title} analytics requirements.",
                    reference_solution=first_concept_data["example_code"],
                    starter_code=first_concept_data["starter_code"],
                    expected_output=first_concept_data["expected_output"],
                    order_index=1,
                )
                db.add(task_obj)
                db.flush()
                counts["tasks"] += 1

                h1 = TaskHint(
                    task_id=task_obj.id,
                    hint_level=1,
                    content=f"Focus on the core mechanics of '{first_topic}': ensure input schemas are cleanly validated.",
                )
                h2 = TaskHint(
                    task_id=task_obj.id,
                    hint_level=2,
                    content=f"Review the working example in Pillar 2 for syntax references: '{first_concept_data['takeaway']}'.",
                )
                db.add(h1)
                db.add(h2)

    db.commit()

    # Synchronize student plans for Domain 4
    da_plans = db.execute(select(Plan).where(Plan.target_role == "Data Analyst")).scalars().all()
    logger.info(f"Synchronizing {len(da_plans)} existing Data Analyst student plans...")

    for plan in da_plans:
        # Check plan steps
        existing_steps = db.execute(select(PlanStep).where(PlanStep.plan_id == plan.id)).scalars().all()
        if not existing_steps or len(existing_steps) < 26:
            # Wire 26 weekly milestone plan steps
            for w in DATA_ANALYST_WEEK_BLUEPRINTS:
                step = PlanStep(
                    plan_id=plan.id,
                    phase_name=f"Phase {(w['week_number'] - 1) // 3 + 1}",
                    checkpoint_index=(w["week_number"] - 1) // 3 + 1,
                    title=f"Week {w['week_number']}: {w['title']}",
                    description=w["goal"],
                    estimated_hours=15,
                    step_type="learn",
                    order_index=w["week_number"],
                    is_done=False,
                )
                db.add(step)
            db.commit()

    print("\n" + "=" * 60)
    print("DATA ANALYST CURRICULUM SEEDING COMPLETE")
    print("=" * 60)
    print(f"Total Weeks:    {counts['weeks']}")
    print(f"Total Days:     {counts['days']}")
    print(f"Total Concepts: {counts['concepts']}")
    print(f"Total Tasks:    {counts['tasks']}")
    print(f"Total Qs:       {counts['questions']}")
    print("\nVisualizer Distribution Across Domain 4 Concepts:")
    for vis, count in sorted(visualizer_counts.items(), key=lambda x: -x[1]):
        print(f" - {vis:28s}: {count:3d}")
    print("=" * 60 + "\n")

    return counts


if __name__ == "__main__":
    session = SessionLocal()
    try:
        seed_data_analyst_curriculum(session)
    finally:
        session.close()
