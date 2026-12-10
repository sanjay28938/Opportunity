"""Seeder for the authentic 26-Week / 182-Day Java Developer Study Plan into OpportunityAI database.
Domain 1: Java Developer (Core Java, JVM, OOP, Spring Boot, Microservices, Kafka, Distributed Systems).
"""

import json
import logging
import os
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.curriculum import (
    CurriculumWeek,
    CurriculumDay,
    Concept,
    QuickCheckQuestion,
    DayTask,
    TaskHint,
)
from app.curriculum.java_knowledge import (
    JAVA_26_WEEKS_BLUEPRINTS,
    synthesize_java_concept,
    synthesize_java_day_task,
)

logger = logging.getLogger("opportunity.curriculum.java_seeder")
logging.basicConfig(level=logging.INFO)


def seed_authentic_curriculum_domain1(db: Session) -> dict[str, int]:
    domain_id = 1
    counts = {"weeks": 0, "days": 0, "concepts": 0, "tasks": 0, "questions": 0}
    logger.info(f"Seeding authentic 26-Week Java Developer curriculum into Domain {domain_id}...")

    # Load existing weeks for Domain 1
    existing_weeks = {
        w.week_number: w
        for w in db.execute(select(CurriculumWeek).where(CurriculumWeek.domain_id == domain_id)).scalars().all()
    }

    for w_blueprint in JAVA_26_WEEKS_BLUEPRINTS:
        w_num = w_blueprint["week_number"]
        w_title = w_blueprint["title"]
        w_goal = w_blueprint["goal"]

        week_obj = existing_weeks.get(w_num)
        if not week_obj:
            week_obj = CurriculumWeek(
                domain_id=domain_id,
                week_number=w_num,
                title=w_title,
                goal=w_goal,
                version=1,
                status="published",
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
            d_prepare = day_data.get("prepare_items", ["Review day concepts", "Open Java IDE"])
            topics = day_data.get("topics", [])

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

            for c_idx, topic_title in enumerate(topics, start=1):
                concept_id = f"d1_w{w_num}d{d_num}_c{c_idx}"
                c_data = synthesize_java_concept(
                    w_num, d_num, c_idx, topic_title, d_title, w_title
                )

                content_blocks = [
                    {
                        "type": "theory_deep_dive",
                        "title": f"Technical Deep-Dive: {c_data['title']}",
                        "paragraphs": c_data.get("paragraphs", []),
                        "formal_foundations": c_data.get("formal_foundations", []),
                        "analogy": c_data["analogy"],
                        "mechanics_explanation": c_data.get("mechanics_explanation", ""),
                        "mechanics": c_data.get("mechanics", []),
                        "problem_solved": c_data["problem_solved"],
                        "code_anatomy": c_data.get("code_anatomy", []),
                        "failure_modes": c_data.get("failure_modes", []),
                        "tradeoffs_matrix": c_data.get("tradeoffs_matrix", {}),
                        "interview_qa": c_data.get("interview_qa", []),
                    },
                    {
                        "type": "points",
                        "items": [
                            {
                                "text": f"Technical Overview: {c_data['title']}",
                                "paragraphs": c_data.get("paragraphs", []),
                                "subpoints": [
                                    c_data["paragraphs"][0],
                                    f"Intuitive Analogy: {c_data['analogy']}",
                                    f"Production Application: {c_data['problem_solved']}",
                                ] + c_data.get("mechanics", []),
                            }
                        ],
                    },
                    {
                        "type": "takeaway",
                        "title": f"Key Takeaway & Mental Model: {c_data['title']}",
                        "content": c_data["takeaway"],
                    },
                    {
                        "type": "example",
                        "title": f"Working Example: {c_data['title']}",
                        "explanation": f"Hands-on Java syntax illustrating {c_data['title']} in production systems:",
                        "code": c_data["example_code"],
                        "output": c_data["example_output"],
                    },
                    {
                        "type": "visual",
                        "visualizer": c_data["visualizer"],
                        "alt_text": f"Interactive visualization of {c_data['title']}",
                        "params": {"language": "java"},
                        "steps": [],
                    },
                    {
                        "type": "program",
                        "title": f"Practice Task: {c_data['title']}",
                        "goal": c_data["problem_statement"],
                        "code": c_data["starter_code"],
                        "expected_output": c_data["expected_output"],
                        "steps": [
                            {"line": 1, "explanation": "Inspect Java class scaffold and declare types."},
                            {"line": 2, "explanation": "Implement verification logic and verify outputs."},
                        ],
                    },
                ]

                c_obj = existing_concepts.get(c_idx)
                if not c_obj:
                    # Check by ID in case
                    c_obj = db.execute(
                        select(Concept).where(Concept.id == concept_id)
                    ).scalar_one_or_none()

                if not c_obj:
                    c_obj = Concept(
                        id=concept_id,
                        day_id=day_obj.id,
                        order_index=c_idx,
                        title=c_data["title"],
                        estimated_minutes=30,
                        is_core=True,
                        difficulty="basic" if w_num <= 8 else ("intermediate" if w_num <= 17 else "advanced"),
                        prerequisites=c_data.get("prerequisites", []),
                        content_blocks=content_blocks,
                    )
                    db.add(c_obj)
                    db.flush()
                    counts["concepts"] += 1
                    existing_concepts[c_idx] = c_obj
                else:
                    c_obj.title = c_data["title"]
                    c_obj.content_blocks = content_blocks
                    c_obj.prerequisites = c_data.get("prerequisites", [])
                    c_obj.difficulty = "basic" if w_num <= 8 else ("intermediate" if w_num <= 17 else "advanced")
                    db.flush()

                # Quick checks
                qc_data = c_data["quick_check"]
                existing_q = db.execute(
                    select(QuickCheckQuestion).where(QuickCheckQuestion.concept_id == c_obj.id)
                ).scalars().all()

                if not existing_q:
                    q1 = QuickCheckQuestion(
                        concept_id=c_obj.id,
                        order_index=1,
                        question=qc_data["question"],
                        options=qc_data["options"],
                        correct_option_index=qc_data["correct_option_index"],
                        explanation=qc_data["explanation"],
                    )
                    db.add(q1)
                    counts["questions"] += 1
                else:
                    for q in existing_q:
                        q.question = qc_data["question"]
                        q.options = qc_data["options"]
                        q.correct_option_index = qc_data["correct_option_index"]
                        q.explanation = qc_data["explanation"]
                    db.flush()

            # 4. Day Task
            task_data = synthesize_java_day_task(w_num, d_num, d_title, w_title, topics[0] if topics else d_title)
            existing_task = db.execute(
                select(DayTask).where(DayTask.day_id == day_obj.id)
            ).scalar_one_or_none()

            if not existing_task:
                task_obj = DayTask(
                    day_id=day_obj.id,
                    task_key=task_data["task_key"],
                    task_type="write_code",
                    title=task_data["title"],
                    statement=task_data["statement"],
                    requires_concepts=task_data["requires_concepts"],
                    verification_criteria=task_data["verification_criteria"],
                    reference_solution=task_data["reference_solution"],
                    starter_code=task_data["starter_code"],
                    expected_output=task_data["expected_output"],
                    order_index=1,
                )
                db.add(task_obj)
                db.flush()
                counts["tasks"] += 1
            else:
                existing_task.title = task_data["title"]
                existing_task.statement = task_data["statement"]
                existing_task.requires_concepts = task_data["requires_concepts"]
                existing_task.verification_criteria = task_data["verification_criteria"]
                existing_task.reference_solution = task_data["reference_solution"]
                existing_task.starter_code = task_data["starter_code"]
                existing_task.expected_output = task_data["expected_output"]
                db.flush()

    db.commit()
    logger.info(f"Domain 1 Seeding Complete! Stats: {counts}")
    return counts


if __name__ == "__main__":
    db = SessionLocal()
    try:
        stats = seed_authentic_curriculum_domain1(db)
        print(f"Successfully seeded Java Developer (Domain 1): {stats}")
    finally:
        db.close()
