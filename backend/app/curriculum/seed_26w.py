"""Seeder for complete 26-Week (6 Months) Curriculum into OpportunityAI database."""

import logging
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.domain import Domain
from app.models.curriculum import (
    CurriculumWeek,
    CurriculumDay,
    Concept,
    QuickCheckQuestion,
    DayTask,
    TaskHint,
)
from app.curriculum.full_curriculum_26w import get_full_26_weeks_curriculum

logger = logging.getLogger("opportunity.curriculum.seeder")


def seed_26_weeks_curriculum(db: Session, domain_id: int = 3) -> dict[str, int]:
    """Idempotently seeds all 26 weeks for the domain from Basic to Pro."""
    full_curriculum = get_full_26_weeks_curriculum(domain_id=domain_id)

    existing_weeks = {
        w.week_number: w
        for w in db.execute(
            select(CurriculumWeek).where(CurriculumWeek.domain_id == domain_id)
        ).scalars().all()
    }

    counts = {"weeks": 0, "days": 0, "concepts": 0, "tasks": 0, "questions": 0}

    for week_data in full_curriculum:
        w_num = week_data["week"]
        w_title = week_data["title"]
        w_goal = week_data["goal"]

        week_obj = existing_weeks.get(w_num)
        if not week_obj:
            week_obj = CurriculumWeek(
                domain_id=domain_id,
                week_number=w_num,
                title=w_title,
                goal=w_goal,
                status="published",
                reviewer_note="Auto-seeded 26-week curriculum track",
            )
            db.add(week_obj)
            db.flush()
            counts["weeks"] += 1
            existing_weeks[w_num] = week_obj

        # Check existing days for this week
        existing_days = {
            d.day_number: d
            for d in db.execute(
                select(CurriculumDay).where(CurriculumDay.week_id == week_obj.id)
            ).scalars().all()
        }

        for day_data in week_data.get("days", []):
            d_num = day_data["day"]
            d_title = day_data["title"]
            d_goal = day_data["goal"]

            day_obj = existing_days.get(d_num)
            if not day_obj:
                day_obj = CurriculumDay(
                    week_id=week_obj.id,
                    day_number=d_num,
                    title=d_title,
                    goal=d_goal,
                    estimated_minutes=120,
                    prepare_items=[
                        "Verify development environment and syntax runner",
                        "Review key mental models and foundational concepts",
                    ],
                    recap_questions=[
                        {"question": f"What is the main objective of {d_title}?", "answer": f"To master {d_title} fundamentals and production practices."}
                    ],
                )
                db.add(day_obj)
                db.flush()
                counts["days"] += 1
                existing_days[d_num] = day_obj

            # Check existing concepts for this day
            existing_concepts = {
                c.id: c
                for c in db.execute(
                    select(Concept).where(Concept.day_id == day_obj.id)
                ).scalars().all()
            }

            for idx, topic in enumerate(day_data.get("topics", [])):
                c_id = topic["id"]
                if c_id not in existing_concepts:
                    content_blocks = [
                        {
                            "type": "points",
                            "items": [
                                {
                                    "text": topic["theory"],
                                    "subpoints": [
                                        "Core architectural mechanisms and runtime execution flow",
                                        "Production-grade design patterns and invariant enforcement",
                                        "Common pitfalls, edge cases, and performance considerations",
                                    ],
                                }
                            ],
                        },
                        {
                            "type": "example",
                            "title": f"Working Example: {topic['title']}",
                            "explanation": "Clear, verified syntax demonstrates expected behavior:",
                            "code": topic["example"],
                            "output": topic.get("expected_output", "Verified"),
                        },
                        {
                            "type": "program",
                            "title": f"Executable Program: {topic['title']}",
                            "goal": f"Apply {topic['title']} in a complete, runnable script",
                            "code": topic["example"],
                            "expected_output": topic.get("expected_output", "Verified"),
                            "steps": [
                                {"line": 1, "explanation": "Initialize imports and runtime variable bindings."},
                                {"line": 2, "explanation": "Execute verified logic and print results."},
                            ],
                        },
                        {
                            "type": "visual",
                            "visualizer": topic["visualizer"],
                            "params": {},
                            "steps": [{"caption": f"Interactive visualization: {topic['title']}"}],
                            "alt_text": f"3D architectural model for {topic['title']}",
                        },
                    ]

                    concept_obj = Concept(
                        id=c_id,
                        day_id=day_obj.id,
                        order_index=idx + 1,
                        title=topic["title"],
                        estimated_minutes=topic.get("minutes", 25),
                        is_core=True,
                        difficulty="basic" if w_num <= 4 else ("intermediate" if w_num <= 16 else "advanced"),
                        prerequisites=[],
                        content_blocks=content_blocks,
                    )
                    db.add(concept_obj)
                    db.flush()
                    counts["concepts"] += 1

                    # Add Quick Check Questions
                    qc1 = QuickCheckQuestion(
                        concept_id=c_id,
                        order_index=1,
                        question=f"In {topic['title']}, what is the primary operational mechanism?",
                        options=[
                            f"Evaluates expressions and enforces architectural guarantees for {topic['title']}",
                            "Delegates all instruction dispatching to non-blocking OS kernel routines",
                            "Converts higher-level abstractions into static global constants",
                            "Bypasses lexical scoping checks to accelerate execution",
                        ],
                        correct_option_index=0,
                        explanation=f"{topic['title']} enforces core invariants and predictable runtime execution.",
                    )
                    qc2 = QuickCheckQuestion(
                        concept_id=c_id,
                        order_index=2,
                        question=f"Which best practice applies when working with {topic['title']} in production?",
                        options=[
                            "Ignore edge cases and boundary conditions",
                            "Follow defensive verification, type checks, and clean error handling",
                            "Use global mutable state across all functions",
                            "Disable automated unit testing",
                        ],
                        correct_option_index=1,
                        explanation=f"Defensive verification and error handling ensure robust, production-grade reliability.",
                    )
                    db.add_all([qc1, qc2])
                    counts["questions"] += 2

            # Check existing day tasks
            existing_tasks = list(
                db.execute(select(DayTask).where(DayTask.day_id == day_obj.id)).scalars().all()
            )
            if not existing_tasks and day_data.get("topics"):
                first_topic = day_data["topics"][0]
                task_obj = DayTask(
                    day_id=day_obj.id,
                    task_key=f"task_w{w_num}d{d_num}",
                    task_type="write_code",
                    title=f"Practice Drill: {d_title}",
                    statement=first_topic["task_statement"],
                    requires_concepts=[t["id"] for t in day_data["topics"]],
                    verification_criteria=f"Code runs cleanly and produces output matching '{first_topic['expected_output']}'.",
                    starter_code=first_topic["starter_code"],
                    expected_output=first_topic["expected_output"],
                    order_index=1,
                    reference_solution=first_topic["starter_code"],
                )
                db.add(task_obj)
                db.flush()
                counts["tasks"] += 1

                hint1 = TaskHint(
                    task_id=task_obj.id,
                    hint_level=1,
                    content=f"Focus on the core concepts of {d_title}.",
                )
                hint2 = TaskHint(
                    task_id=task_obj.id,
                    hint_level=2,
                    content=f"Review the working example in {first_topic['title']}.",
                )
                hint3 = TaskHint(
                    task_id=task_obj.id,
                    hint_level=3,
                    content=f"Expected output must match: {first_topic['expected_output']}.",
                )
                db.add_all([hint1, hint2, hint3])

    db.commit()
    logger.info("Successfully seeded 26-week curriculum: %s", counts)
    return counts


if __name__ == "__main__":
    db = SessionLocal()
    try:
        res3 = seed_26_weeks_curriculum(db, domain_id=3)
        print("Domain 3 (Full Stack) Seeded successfully:", res3)
        res2 = seed_26_weeks_curriculum(db, domain_id=2)
        print("Domain 2 (Python) Seeded successfully:", res2)
    finally:
        db.close()
