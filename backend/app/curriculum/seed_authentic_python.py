"""Idempotent Authentic Seeder for Domain 2 (Python Developer) Curriculum.

In-place updates all 26 weeks, 182 days, and 546 technical concepts (both d2_ and w_ IDs)
with authentic, rich educational deep-dives, runnable code examples, concept-specific
quick checks, and verified practice challenges.
"""

import json
import logging
from typing import Any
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
)
from app.curriculum.python_knowledge import (
    PYTHON_WEEK_BLUEPRINTS,
    synthesize_python_concept,
)

logger = logging.getLogger("opportunity.curriculum.python_seeder")
DOMAIN_ID = 2


def seed_python_curriculum(db: Session) -> dict[str, int]:
    """In-place updates all weeks, days, concepts, and questions for Domain 2."""
    counts = {
        "weeks_updated": 0,
        "days_updated": 0,
        "concepts_updated": 0,
        "questions_updated": 0,
        "tasks_updated": 0,
    }

    # Ensure Domain 2 exists and is active
    domain_obj = db.execute(select(Domain).where(Domain.id == DOMAIN_ID)).scalar_one_or_none()
    if not domain_obj:
        domain_obj = db.execute(select(Domain).where(Domain.name == "Python Developer")).scalar_one_or_none()
    if not domain_obj:
        logger.error("Domain 2 (Python Developer) not found in database!")
        return counts

    # Query all existing weeks for domain 2
    existing_weeks = {
        w.week_number: w
        for w in db.execute(
            select(CurriculumWeek).where(CurriculumWeek.domain_id == domain_obj.id)
        ).scalars().all()
    }

    for week_data in PYTHON_WEEK_BLUEPRINTS:
        w_num = week_data["week_number"]
        w_title = week_data["title"]
        w_goal = week_data["goal"]

        week_obj = existing_weeks.get(w_num)
        if week_obj:
            week_obj.title = w_title
            week_obj.goal = w_goal
            week_obj.status = "published"
            db.flush()
            counts["weeks_updated"] += 1
        else:
            week_obj = CurriculumWeek(
                domain_id=domain_obj.id,
                week_number=w_num,
                title=w_title,
                goal=w_goal,
                status="published",
                reviewer_note="Auto-seeded authentic 26-week Python curriculum",
            )
            db.add(week_obj)
            db.flush()
            existing_weeks[w_num] = week_obj

        # Days
        existing_days = {
            d.day_number: d
            for d in db.execute(
                select(CurriculumDay).where(CurriculumDay.week_id == week_obj.id)
            ).scalars().all()
        }

        for day_data in week_data["days"]:
            d_num = day_data["day_number"]
            d_title = day_data["title"]
            d_goal = day_data["goal"]
            topics = day_data["topics"]

            day_obj = existing_days.get(d_num)
            if day_obj:
                day_obj.title = d_title
                day_obj.goal = d_goal
                db.flush()
                counts["days_updated"] += 1
            else:
                day_obj = CurriculumDay(
                    week_id=week_obj.id,
                    day_number=d_num,
                    title=d_title,
                    goal=d_goal,
                    estimated_minutes=120,
                    prepare_items=day_data.get("prepare_items", ["Open terminal and activate virtualenv"]),
                    recap_questions=[
                        {"question": f"What is the core takeaway of {d_title}?", "answer": f"Mastery of {d_title} runtime mechanics and production invariants."}
                    ],
                )
                db.add(day_obj)
                db.flush()
                existing_days[d_num] = day_obj

            # Concepts for this day
            day_concepts = db.execute(
                select(Concept).where(Concept.day_id == day_obj.id)
            ).scalars().all()

            # Group concepts by order_index
            concepts_by_order: dict[int, list[Concept]] = {}
            for c in day_concepts:
                concepts_by_order.setdefault(c.order_index, []).append(c)

            for t_idx, topic_title in enumerate(topics, start=1):
                concept_data = synthesize_python_concept(w_num, d_num, topic_title, d_title, w_title)
                vis_key = concept_data["visualizer"]

                content_blocks = [
                    {
                        "type": "theory_deep_dive",
                        "title": f"Technical Deep-Dive: {concept_data['title']}",
                        "paragraphs": concept_data["paragraphs"],
                        "analogy": concept_data["analogy"],
                        "mechanics": concept_data["mechanics"],
                        "problem_solved": concept_data["problem_solved"],
                    },
                    {
                        "type": "points",
                        "items": [
                            {
                                "text": f"Technical Overview: {concept_data['title']}",
                                "paragraphs": concept_data["paragraphs"],
                                "subpoints": [
                                    concept_data["paragraphs"][0],
                                    f"Intuitive Analogy: {concept_data['analogy']}",
                                    f"Production Application: {concept_data['problem_solved']}",
                                ] + concept_data["mechanics"],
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
                            "language": "python",
                            "code": concept_data["example_code"],
                        },
                        "steps": [
                            {"caption": f"Step 1: Initialize runtime context for {concept_data['title']}"},
                            {"caption": f"Step 2: Execute bytecode evaluation and enforce invariants"},
                            {"caption": f"Step 3: Output verified result and release resources"},
                        ],
                        "alt_text": f"Interactive visualization model for {concept_data['title']}",
                    },
                    {
                        "type": "program",
                        "title": f"Practice Task: {concept_data['title']}",
                        "goal": concept_data["problem_statement"],
                        "code": concept_data["starter_code"],
                        "expected_output": concept_data["expected_output"],
                        "steps": [
                            {"line": 1, "explanation": "Inspect starter scaffold and initialize variables."},
                            {"line": 2, "explanation": "Execute verified transformation and return expected output."},
                        ],
                    },
                ]

                # Update all matching concepts with this order_index (except py_w... which are already specialized)
                matching_concepts = concepts_by_order.get(t_idx, [])
                for c_obj in matching_concepts:
                    if c_obj.id.startswith("py_"):
                        # Keep authentic py_ concepts intact
                        continue

                    c_obj.title = concept_data["title"]
                    c_obj.content_blocks = content_blocks
                    c_obj.status = "published"
                    db.flush()
                    counts["concepts_updated"] += 1

                    # Update Quick Check Questions for this concept
                    existing_qcs = db.execute(
                        select(QuickCheckQuestion).where(QuickCheckQuestion.concept_id == c_obj.id)
                    ).scalars().all()

                    if existing_qcs:
                        # Update first QC with primary question
                        qc1 = existing_qcs[0]
                        qc1.question = concept_data["qc_question"]
                        qc1.options = concept_data["qc_options"]
                        qc1.correct_option_index = 0
                        qc1.explanation = concept_data["qc_explanation"]
                        counts["questions_updated"] += 1

                        # If second QC exists, provide best practice question
                        if len(existing_qcs) > 1:
                            qc2 = existing_qcs[1]
                            qc2.question = f"Which best practice applies when working with {concept_data['title']} in production?"
                            qc2.options = [
                                "Follow explicit type annotations, defensive verification, and clean error handling.",
                                "Disable automated unit tests and rely on implicit runtime type coercion.",
                                "Store mutable shared state in global module-level variables.",
                                "Catch all BaseException errors silently with empty except clauses."
                            ]
                            qc2.correct_option_index = 0
                            qc2.explanation = "Explicit types and defensive verification ensure maintainable, high-reliability production Python systems."
                            counts["questions_updated"] += 1
                    else:
                        new_qc = QuickCheckQuestion(
                            concept_id=c_obj.id,
                            order_index=1,
                            question=concept_data["qc_question"],
                            options=concept_data["qc_options"],
                            correct_option_index=0,
                            explanation=concept_data["qc_explanation"],
                        )
                        db.add(new_qc)
                        db.flush()
                        counts["questions_updated"] += 1

            # Update day task for this day
            day_task = db.execute(
                select(DayTask).where(DayTask.day_id == day_obj.id)
            ).scalars().first()

            day_c1_data = synthesize_python_concept(w_num, d_num, topics[0], d_title, w_title)
            if day_task:
                day_task.title = f"Daily Challenge: {d_title}"
                day_task.statement = day_c1_data["problem_statement"]
                day_task.starter_code = day_c1_data["starter_code"]
                day_task.expected_output = day_c1_data["expected_output"]
                db.flush()
                counts["tasks_updated"] += 1

    db.commit()
    logger.info("Domain 2 (Python Developer) authentic seeding successfully committed.")
    return counts


if __name__ == "__main__":
    db = SessionLocal()
    try:
        results = seed_python_curriculum(db)
        print("Python Curriculum Seeding Complete!")
        for k, v in results.items():
            print(f"  {k}: {v}")
    finally:
        db.close()
