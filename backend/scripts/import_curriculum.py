"""Import curriculum JSON files into OpportunityAI database.

Validates curriculum data before importing, upserts idempotently, and sets
initial status to 'draft' with reviewer_note 'NEEDS HUMAN REVIEW'.
"""

import argparse
import json
import sys
from pathlib import Path

# Ensure backend root is on sys.path
backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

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
from scripts.validate_curriculum import validate_curriculum_data


def import_curriculum_file(
    file_path: Path,
    domain_name: str | None = None,
    previously_taught_concepts: set[str] | None = None,
    db: Session | None = None,
) -> dict[str, int]:
    """Validates and imports a single curriculum JSON file into the database."""
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    target_domain = domain_name or data.get("domain", "Python Developer")

    prior_concepts: set[str] = set(previously_taught_concepts or [])
    week_num = data.get("week_number", 1)
    if isinstance(week_num, int) and week_num > 1 and not previously_taught_concepts:
        parent_dir = file_path.parent
        for w_idx in range(1, week_num):
            prior_file = parent_dir / f"week_{w_idx}.json"
            if prior_file.exists():
                try:
                    with open(prior_file, "r", encoding="utf-8") as pf:
                        p_data = json.load(pf)
                        for d in p_data.get("days", []):
                            for c in d.get("concepts", []):
                                if c.get("id"):
                                    prior_concepts.add(c["id"])
                except Exception as p_exc:
                    print(f"Warning: could not load prior week file '{prior_file}': {p_exc}")

    # 1. Validate with strict rules
    is_valid, errors, warnings, waived = validate_curriculum_data(
        data, previously_taught_concepts=prior_concepts, domain_name=target_domain
    )
    if not is_valid:
        raise ValueError(f"Curriculum validation failed with {len(errors)} errors:\n" + "\n".join(errors))

    own_session = False
    if db is None:
        db = SessionLocal()
        own_session = True
    stats = {
        "weeks": 0,
        "days": 0,
        "concepts": 0,
        "quick_checks": 0,
        "tasks": 0,
        "hints": 0,
    }

    try:
        # 2. Find or create Domain
        domain = db.execute(select(Domain).where(Domain.name == target_domain)).scalar_one_or_none()
        if not domain:
            domain = Domain(name=target_domain, description=f"Curriculum track for {target_domain}")
            db.add(domain)
            db.flush()

        week_num = data.get("week_number", 1)
        version = data.get("version", 1)

        # 3. Upsert CurriculumWeek
        week = db.execute(
            select(CurriculumWeek).where(
                CurriculumWeek.domain_id == domain.id,
                CurriculumWeek.week_number == week_num,
                CurriculumWeek.version == version,
            )
        ).scalar_one_or_none()

        if not week:
            week = CurriculumWeek(
                domain_id=domain.id,
                week_number=week_num,
                title=data.get("title", f"Week {week_num}"),
                goal=data.get("goal", ""),
                status="draft",
                version=version,
                reviewer_note="NEEDS HUMAN REVIEW",
            )
            db.add(week)
            db.flush()
            stats["weeks"] += 1
        else:
            week.title = data.get("title", week.title)
            week.goal = data.get("goal", week.goal)
            week.reviewer_note = data.get("reviewer_note", "NEEDS HUMAN REVIEW")

        # 4. Upsert Days
        for d in data.get("days", []):
            day_num = d.get("day_number")
            day = db.execute(
                select(CurriculumDay).where(
                    CurriculumDay.week_id == week.id,
                    CurriculumDay.day_number == day_num,
                )
            ).scalar_one_or_none()

            if not day:
                day = CurriculumDay(
                    week_id=week.id,
                    day_number=day_num,
                    title=d.get("title", f"Day {day_num}"),
                    goal=d.get("goal", ""),
                    estimated_minutes=d.get("estimated_minutes", 150),
                    prepare_items=d.get("prepare_items", []),
                    recap_questions=d.get("recap_questions", []),
                    status="draft",
                    version=version,
                    reviewer_note="NEEDS HUMAN REVIEW",
                )
                db.add(day)
                db.flush()
                stats["days"] += 1
            else:
                day.title = d.get("title", day.title)
                day.goal = d.get("goal", day.goal)
                day.estimated_minutes = d.get("estimated_minutes", day.estimated_minutes)
                day.prepare_items = d.get("prepare_items", [])
                day.recap_questions = d.get("recap_questions", [])

            # 5. Upsert Concepts
            for c_idx, c in enumerate(d.get("concepts", []), start=1):
                c_id = c["id"]
                concept = db.execute(select(Concept).where(Concept.id == c_id)).scalar_one_or_none()

                if not concept:
                    concept = Concept(
                        id=c_id,
                        day_id=day.id,
                        order_index=c.get("order_index", c_idx),
                        title=c.get("title", c_id),
                        estimated_minutes=c.get("estimated_minutes", 8),
                        is_core=c.get("is_core", True),
                        difficulty=c.get("difficulty", "basic"),
                        prerequisites=c.get("prerequisites", []),
                        visual_waived=c.get("visual_waived", False),
                        visual_waived_reason=c.get("visual_waived_reason"),
                        content_blocks=c.get("content_blocks", []),
                        status="draft",
                        version=version,
                        reviewer_note="NEEDS HUMAN REVIEW",
                    )
                    db.add(concept)
                    db.flush()
                    stats["concepts"] += 1
                else:
                    concept.day_id = day.id
                    concept.title = c.get("title", concept.title)
                    concept.estimated_minutes = c.get("estimated_minutes", concept.estimated_minutes)
                    concept.content_blocks = c.get("content_blocks", [])
                    concept.visual_waived = c.get("visual_waived", False)
                    concept.visual_waived_reason = c.get("visual_waived_reason")

                # Upsert Quick Checks
                # Clear existing quick checks for this concept to refresh
                existing_qcs = db.execute(
                    select(QuickCheckQuestion).where(QuickCheckQuestion.concept_id == c_id)
                ).scalars().all()
                for eq in existing_qcs:
                    db.delete(eq)
                db.flush()

                for q_idx, q in enumerate(c.get("quick_checks", []), start=1):
                    qc = QuickCheckQuestion(
                        concept_id=c_id,
                        question=q["question"],
                        options=q["options"],
                        correct_option_index=q["correct_option_index"],
                        explanation=q["explanation"],
                        order_index=q_idx,
                    )
                    db.add(qc)
                    stats["quick_checks"] += 1

            # 6. Upsert Tasks
            for t_idx, t in enumerate(d.get("tasks", []), start=1):
                t_key = t["task_key"]
                task = db.execute(select(DayTask).where(DayTask.task_key == t_key)).scalar_one_or_none()

                if not task:
                    task = DayTask(
                        day_id=day.id,
                        task_key=t_key,
                        task_type=t.get("task_type", "write_code"),
                        title=t.get("title", t_key),
                        statement=t.get("statement", ""),
                        requires_concepts=t.get("requires_concepts", []),
                        verification_criteria=t.get("verification_criteria", ""),
                        reference_solution=t.get("reference_solution", ""),
                        starter_code=t.get("starter_code"),
                        expected_output=t.get("expected_output"),
                        order_index=t.get("order_index", t_idx),
                    )
                    db.add(task)
                    db.flush()
                    stats["tasks"] += 1
                else:
                    task.day_id = day.id
                    task.title = t.get("title", task.title)
                    task.statement = t.get("statement", task.statement)
                    task.requires_concepts = t.get("requires_concepts", [])
                    task.verification_criteria = t.get("verification_criteria", task.verification_criteria)
                    task.reference_solution = t.get("reference_solution", task.reference_solution)
                    task.starter_code = t.get("starter_code")
                    task.expected_output = t.get("expected_output")

                # Refresh Hints
                existing_hints = db.execute(
                    select(TaskHint).where(TaskHint.task_id == task.id)
                ).scalars().all()
                for eh in existing_hints:
                    db.delete(eh)
                db.flush()

                for h in t.get("hints", []):
                    hint = TaskHint(
                        task_id=task.id,
                        hint_level=h["hint_level"],
                        content=h["content"],
                    )
                    db.add(hint)
                    stats["hints"] += 1

        if own_session:
            db.commit()
        else:
            db.flush()
    except Exception:
        if own_session:
            db.rollback()
        raise
    finally:
        if own_session:
            db.close()

    return stats


def main():
    parser = argparse.ArgumentParser(description="Import validated OpportunityAI curriculum JSON file(s) or directory into DB")
    parser.add_argument("paths", type=str, nargs="+", help="Path(s) to curriculum JSON file(s) or directory")
    parser.add_argument("--domain", type=str, default=None, help="Optional domain override")
    args = parser.parse_args()

    files_to_import: list[Path] = []
    for p_str in args.paths:
        p = Path(p_str).resolve()
        if not p.exists():
            print(f"Error: Path '{p}' does not exist.")
            sys.exit(1)
        if p.is_dir():
            files_to_import.extend(sorted(p.glob("week_*.json"), key=lambda f: f.name))
        else:
            files_to_import.append(p)

    if not files_to_import:
        print("Error: No curriculum JSON files found to import.")
        sys.exit(1)

    print(f"\n========================================================")
    print(f"Curriculum Importer: {len(files_to_import)} file(s)")
    print(f"========================================================")

    cumulative_concepts: set[str] = set()
    total_stats = {
        "weeks": 0,
        "days": 0,
        "concepts": 0,
        "quick_checks": 0,
        "tasks": 0,
        "hints": 0,
    }

    for file_p in files_to_import:
        print(f"\nImporting curriculum from: {file_p.name}...")
        try:
            stats = import_curriculum_file(file_p, args.domain, previously_taught_concepts=cumulative_concepts)
            for k, v in stats.items():
                total_stats[k] += v

            # Record concepts from imported file into cumulative_concepts
            with open(file_p, "r", encoding="utf-8") as f:
                c_data = json.load(f)
                for d in c_data.get("days", []):
                    for c in d.get("concepts", []):
                        if c.get("id"):
                            cumulative_concepts.add(c["id"])

            print(f"  [OK] Imported: {stats['weeks']} week, {stats['days']} days, {stats['concepts']} concepts, {stats['tasks']} tasks")
        except Exception as exc:
            print(f"\nImport Failed on {file_p.name}: {exc}")
            sys.exit(1)

    print("\n========================================================")
    print("Curriculum Import Complete!")
    print("========================================================")
    print(f"  * Total Weeks created/updated:       {total_stats['weeks']}")
    print(f"  * Total Days created/updated:        {total_stats['days']}")
    print(f"  * Total Concepts created/updated:    {total_stats['concepts']}")
    print(f"  * Total Quick Checks added:          {total_stats['quick_checks']}")
    print(f"  * Total Day Tasks created/updated:   {total_stats['tasks']}")
    print(f"  * Total Hints created/updated:       {total_stats['hints']}")
    print("\nAll imported records set to status='draft' with reviewer_note='NEEDS HUMAN REVIEW'.")


if __name__ == "__main__":
    main()
