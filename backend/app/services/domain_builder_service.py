"""Domain Builder Service for Head Admin Syllabus Management.

Provides:
- Blueprint CSV parsing and row-by-row error validation
- Draft stub importing (status = 'needs content', empty content_blocks)
- Domain cloning with complete weeks, days, concepts, and tasks duplication
- Shared concept linking and content reuse
- Per-domain concept status progression metrics
"""

import copy
import csv
import io
import logging
import re
import uuid
from typing import Any
from fastapi import HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.orm import Session, selectinload

from app.models.domain import Domain, Skill
from app.models.curriculum import (
    CurriculumWeek,
    CurriculumDay,
    Concept,
    QuickCheckQuestion,
    DayTask,
    TaskHint,
)
from app.models.user import User
from app.services.audit_service import log_event

logger = logging.getLogger("opportunity.domain_builder")

VALID_DAY_TYPES = {"learn", "project", "revision"}
VALID_TIERS = {"essential", "standard", "deep"}
TRUE_VALUES = {"yes", "y", "true", "1"}
FALSE_VALUES = {"no", "n", "false", "0"}


def _is_formula_leading(value) -> bool:
    """True if a cell would be interpreted as a formula by spreadsheet apps
    (PSEC-020 parity): first non-whitespace/control character is =, +, -, or @."""
    text = str(value or "")
    stripped = text.lstrip(" \t\r\n\x0b\x0c\ufeff")
    return bool(stripped) and stripped[0] in ("=", "+", "-", "@")


def find_formula_leading_titles(rows) -> str | None:
    """Return the first offending title field in client-supplied import rows,
    or None. Used to re-validate confirm-import payloads server-side."""
    if not isinstance(rows, list):
        return None
    for row in rows:
        if not isinstance(row, dict):
            continue
        for field in ("week_title", "day_title", "concept_title"):
            if _is_formula_leading(row.get(field)):
                return field
    return None


def validate_blueprint_csv(csv_text: str) -> dict[str, Any]:
    """Parses and validates a curriculum blueprint CSV.

    Expected CSV columns (case-insensitive):
      week, week_title, day, day_title, day_type, concept_title, tier, visual_needed

    Returns a preview dictionary containing errors by row and valid parsed rows.
    """
    if not csv_text or not csv_text.strip():
        return {
            "valid": False,
            "total_rows": 0,
            "valid_rows_count": 0,
            "error_count": 1,
            "errors": [{"row": 0, "column": "file", "value": "", "message": "Uploaded CSV file is empty."}],
            "rows": [],
            "summary": {"weeks_count": 0, "days_count": 0, "concepts_count": 0},
        }

    # Normalize line endings
    clean_text = csv_text.replace("\r\n", "\n").replace("\r", "\n")
    reader = csv.reader(io.StringIO(clean_text))

    try:
        header_row = next(reader)
    except StopIteration:
        return {
            "valid": False,
            "total_rows": 0,
            "valid_rows_count": 0,
            "error_count": 1,
            "errors": [{"row": 0, "column": "header", "value": "", "message": "CSV header row is missing."}],
            "rows": [],
            "summary": {"weeks_count": 0, "days_count": 0, "concepts_count": 0},
        }

    # Map headers to canonical names
    header_map: dict[str, int] = {}
    for idx, col in enumerate(header_row):
        clean_col = col.strip().lower().replace(" ", "_").replace("-", "_")
        header_map[clean_col] = idx

    # Header aliases for resilience
    header_aliases: dict[str, list[str]] = {
        "week": ["week", "week_number", "week_num", "week_no"],
        "week_title": ["week_title", "week_name", "week_topic"],
        "day": ["day", "day_number", "day_num", "day_no", "day_in_week"],
        "day_title": ["day_title", "day_name", "day_topic"],
        "day_type": ["day_type", "type"],
        "concept_title": ["concept_title", "concept", "topic_title", "topic"],
        "tier": ["tier", "level", "difficulty"],
        "visual_needed": ["visual_needed", "visual", "is_visual_needed"],
    }
    for canonical, aliases in header_aliases.items():
        if canonical not in header_map:
            for alias in aliases:
                if alias in header_map:
                    header_map[canonical] = header_map[alias]
                    break

    required_headers = [
        "week",
        "week_title",
        "day",
        "day_title",
        "day_type",
        "concept_title",
        "tier",
        "visual_needed",
    ]

    missing = [h for h in required_headers if h not in header_map]
    if missing:
        return {
            "valid": False,
            "total_rows": 0,
            "valid_rows_count": 0,
            "error_count": len(missing),
            "errors": [
                {
                    "row": 1,
                    "column": "header",
                    "value": col,
                    "message": f"Missing required column '{col}'. Required: {', '.join(required_headers)}",
                }
                for col in missing
            ],
            "rows": [],
            "summary": {"weeks_count": 0, "days_count": 0, "concepts_count": 0},
        }

    errors: list[dict[str, Any]] = []
    parsed_rows: list[dict[str, Any]] = []
    unique_weeks: set[int] = set()
    unique_days: set[tuple[int, int]] = set()

    row_number = 1  # header is row 1
    for raw_cols in reader:
        row_number += 1
        # Skip completely empty rows
        if not raw_cols or not any(c.strip() for c in raw_cols):
            continue

        def get_val(col_name: str) -> str:
            col_idx = header_map.get(col_name)
            if col_idx is not None and col_idx < len(raw_cols):
                return raw_cols[col_idx].strip()
            return ""

        row_errors: list[dict[str, Any]] = []

        # 1. week
        week_val = get_val("week")
        week_num: int | None = None
        if not week_val:
            row_errors.append({"row": row_number, "column": "week", "value": week_val, "message": "Week number is required."})
        else:
            try:
                clean_week_str = re.sub(r"^(?:week|w)\s*", "", week_val.strip(), flags=re.IGNORECASE)
                week_num = int(clean_week_str)
                if week_num < 1 or week_num > 52:
                    row_errors.append({"row": row_number, "column": "week", "value": week_val, "message": "Week must be an integer between 1 and 52."})
            except ValueError:
                row_errors.append({"row": row_number, "column": "week", "value": week_val, "message": "Week must be a valid integer."})

        # 2. week_title
        week_title = get_val("week_title")
        if not week_title:
            row_errors.append({"row": row_number, "column": "week_title", "value": week_title, "message": "Week title cannot be empty."})
        elif len(week_title) > 200:
            row_errors.append({"row": row_number, "column": "week_title", "value": week_title, "message": "Week title must not exceed 200 characters."})
        elif _is_formula_leading(week_title):
            row_errors.append({"row": row_number, "column": "week_title", "value": week_title, "message": "Week title must not start with a spreadsheet formula character (=, +, -, @). "})

        # 3. day (supports intra-week 1..7 or cumulative program day numbers)
        day_val = get_val("day")
        day_num: int | None = None
        if not day_val:
            row_errors.append({"row": row_number, "column": "day", "value": day_val, "message": "Day number is required."})
        else:
            try:
                clean_day_str = re.sub(r"^(?:day|d)\s*", "", day_val.strip(), flags=re.IGNORECASE)
                raw_day = int(clean_day_str)
                if raw_day < 1:
                    row_errors.append({"row": row_number, "column": "day", "value": day_val, "message": "Day must be a positive integer."})
                elif 1 <= raw_day <= 7:
                    day_num = raw_day
                elif week_num is not None and 1 <= week_num <= 52:
                    min_cum = (week_num - 1) * 7 + 1
                    max_cum = week_num * 7
                    if min_cum <= raw_day <= max_cum:
                        day_num = raw_day - (week_num - 1) * 7
                    else:
                        msg = (
                            f"Day must be between 1 and 7 (or cumulative days {min_cum} to {max_cum} for Week {week_num})."
                            if week_num > 1
                            else "Day must be between 1 and 7."
                        )
                        row_errors.append({"row": row_number, "column": "day", "value": day_val, "message": msg})
                else:
                    row_errors.append({"row": row_number, "column": "day", "value": day_val, "message": "Day must be between 1 and 7."})
            except ValueError:
                row_errors.append({"row": row_number, "column": "day", "value": day_val, "message": "Day must be a valid integer."})

        # 4. day_title
        day_title = get_val("day_title")
        if not day_title:
            row_errors.append({"row": row_number, "column": "day_title", "value": day_title, "message": "Day title cannot be empty."})
        elif len(day_title) > 200:
            row_errors.append({"row": row_number, "column": "day_title", "value": day_title, "message": "Day title must not exceed 200 characters."})
        elif _is_formula_leading(day_title):
            row_errors.append({"row": row_number, "column": "day_title", "value": day_title, "message": "Day title must not start with a spreadsheet formula character (=, +, -, @). "})

        # 5. day_type (learn, project, revision)
        day_type = get_val("day_type").lower()
        if not day_type:
            row_errors.append({"row": row_number, "column": "day_type", "value": day_type, "message": "Day type is required."})
        elif day_type not in VALID_DAY_TYPES:
            row_errors.append({"row": row_number, "column": "day_type", "value": day_type, "message": f"Invalid day type '{day_type}'. Must be one of: {', '.join(sorted(VALID_DAY_TYPES))}."})

        # 6. concept_title
        concept_title = get_val("concept_title")
        if not concept_title:
            row_errors.append({"row": row_number, "column": "concept_title", "value": concept_title, "message": "Concept title cannot be empty."})
        elif len(concept_title) > 200:
            row_errors.append({"row": row_number, "column": "concept_title", "value": concept_title, "message": "Concept title must not exceed 200 characters."})
        elif _is_formula_leading(concept_title):
            row_errors.append({"row": row_number, "column": "concept_title", "value": concept_title, "message": "Concept title must not start with a spreadsheet formula character (=, +, -, @). "})

        # 7. tier (essential, standard, deep)
        tier = get_val("tier").lower()
        if not tier:
            row_errors.append({"row": row_number, "column": "tier", "value": tier, "message": "Tier is required."})
        elif tier not in VALID_TIERS:
            row_errors.append({"row": row_number, "column": "tier", "value": tier, "message": f"Invalid tier '{tier}'. Must be one of: {', '.join(sorted(VALID_TIERS))}."})

        # 8. visual_needed (yes or no)
        vis_val = get_val("visual_needed").lower()
        vis_needed: bool = True
        if not vis_val:
            row_errors.append({"row": row_number, "column": "visual_needed", "value": vis_val, "message": "visual_needed is required (yes or no)."})
        elif vis_val in TRUE_VALUES:
            vis_needed = True
        elif vis_val in FALSE_VALUES:
            vis_needed = False
        else:
            row_errors.append({"row": row_number, "column": "visual_needed", "value": vis_val, "message": "visual_needed must be 'yes' or 'no'."})

        if row_errors:
            errors.extend(row_errors)
        else:
            assert week_num is not None and day_num is not None
            unique_weeks.add(week_num)
            unique_days.add((week_num, day_num))
            parsed_rows.append({
                "row_number": row_number,
                "week": week_num,
                "week_title": week_title,
                "day": day_num,
                "day_title": day_title,
                "day_type": day_type,
                "concept_title": concept_title,
                "tier": tier,
                "visual_needed": vis_needed,
            })

    total_rows = len(parsed_rows) + len({e["row"] for e in errors})
    return {
        "valid": len(errors) == 0,
        "total_rows": total_rows,
        "valid_rows_count": len(parsed_rows),
        "error_count": len(errors),
        "errors": errors,
        "rows": parsed_rows if len(errors) == 0 else [],
        "summary": {
            "weeks_count": len(unique_weeks),
            "days_count": len(unique_days),
            "concepts_count": len(parsed_rows),
        },
    }


def import_blueprint(
    db: Session,
    domain_id: int,
    validated_rows: list[dict[str, Any]],
    actor_user: User,
) -> dict[str, Any]:
    """Creates all weeks, days, and concept stubs as DRAFT with empty content and status 'needs_content'.

    Preserves any existing content and does not delete or duplicate existing structures.
    """
    domain = db.get(Domain, domain_id)
    if not domain:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Domain with ID {domain_id} not found.",
        )

    weeks_created = 0
    days_created = 0
    concepts_created = 0

    # Cache existing weeks for domain
    existing_weeks = {
        w.week_number: w
        for w in db.execute(
            select(CurriculumWeek).where(CurriculumWeek.domain_id == domain_id)
        ).scalars().all()
    }

    # Group rows by week, then by day
    weeks_map: dict[int, dict[str, Any]] = {}
    for r in validated_rows:
        w_num = r["week"]
        if w_num not in weeks_map:
            weeks_map[w_num] = {
                "title": r["week_title"],
                "days": {},
            }
        d_num = r["day"]
        if d_num not in weeks_map[w_num]["days"]:
            weeks_map[w_num]["days"][d_num] = {
                "title": r["day_title"],
                "day_type": r["day_type"],
                "concepts": [],
            }
        weeks_map[w_num]["days"][d_num]["concepts"].append(r)

    # Process weeks in sorted order
    for w_num in sorted(weeks_map.keys()):
        w_data = weeks_map[w_num]
        week_obj = existing_weeks.get(w_num)
        if not week_obj:
            week_obj = CurriculumWeek(
                domain_id=domain_id,
                week_number=w_num,
                title=w_data["title"],
                goal=f"Mastery of {w_data['title']}",
                status="draft",
                version=1,
            )
            db.add(week_obj)
            db.flush()
            existing_weeks[w_num] = week_obj
            weeks_created += 1

        # Cache existing days for this week
        existing_days = {
            d.day_number: d
            for d in db.execute(
                select(CurriculumDay).where(CurriculumDay.week_id == week_obj.id)
            ).scalars().all()
        }

        for d_num in sorted(w_data["days"].keys()):
            d_data = w_data["days"][d_num]
            day_obj = existing_days.get(d_num)
            if not day_obj:
                day_obj = CurriculumDay(
                    week_id=week_obj.id,
                    day_number=d_num,
                    day_type=d_data["day_type"],
                    title=d_data["title"],
                    goal=f"Mastery of {d_data['title']}",
                    estimated_minutes=150,
                    status="draft",
                    version=1,
                )
                db.add(day_obj)
                db.flush()
                existing_days[d_num] = day_obj
                days_created += 1
            elif day_obj.day_type != d_data["day_type"]:
                day_obj.day_type = d_data["day_type"]

            # Current concepts in this day
            current_concepts = db.execute(
                select(Concept).where(Concept.day_id == day_obj.id).order_by(Concept.order_index)
            ).scalars().all()
            max_order = max([c.order_index for c in current_concepts], default=-1)

            # Insert concept stubs
            for c_data in d_data["concepts"]:
                max_order += 1
                unique_stub_id = f"d{domain_id}_w{w_num}d{d_num}_c{max_order}_{uuid.uuid4().hex[:6]}"
                concept_stub = Concept(
                    id=unique_stub_id,
                    day_id=day_obj.id,
                    order_index=max_order,
                    title=c_data["concept_title"],
                    estimated_minutes=10,
                    is_core=True,
                    difficulty="basic",
                    tier=c_data["tier"],
                    visual_needed=c_data["visual_needed"],
                    visual_waived=not c_data["visual_needed"],
                    content_blocks=[],  # Empty content as required
                    status="needs_content",  # Stubs start with 'needs content'
                    version=1,
                )
                db.add(concept_stub)
                concepts_created += 1

    db.commit()

    # Record administrative audit event
    log_event(
        db=db,
        action="blueprint_import",
        actor_user=actor_user,
        details={
            "domain_id": domain_id,
            "domain_name": domain.name,
            "weeks_created": weeks_created,
            "days_created": days_created,
            "concepts_created": concepts_created,
            "total_blueprint_concepts": len(validated_rows),
        },
    )

    return {
        "ok": True,
        "domain_id": domain_id,
        "weeks_created": weeks_created,
        "days_created": days_created,
        "concepts_created": concepts_created,
        "message": f"Successfully imported blueprint for {domain.name}: {concepts_created} concept stubs created with status 'needs content'.",
    }


def clone_domain(
    db: Session,
    source_domain_id: int,
    new_name: str,
    new_description: str,
    skills: list[str] | None,
    actor_user: User,
) -> Domain:
    """Clones another domain's weeks, days, concepts, and tasks as drafts into a new domain for editing."""
    source_domain = db.get(Domain, source_domain_id)
    if not source_domain:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Source domain with ID {source_domain_id} not found.",
        )

    clean_name = new_name.strip()
    existing = db.execute(select(Domain).where(Domain.name.ilike(clean_name))).scalar_one_or_none()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Domain with name '{clean_name}' already exists.",
        )

    # 1. Create target Domain
    new_domain = Domain(
        name=clean_name,
        description=new_description.strip() or source_domain.description,
    )
    db.add(new_domain)
    db.flush()

    # 2. Copy or assign skills
    target_skill_names = skills if skills is not None else [s.name for s in source_domain.skills]
    for s_name in target_skill_names:
        if s_name.strip():
            db.add(Skill(domain_id=new_domain.id, name=s_name.strip(), is_core=True))
    db.flush()

    # 3. Fetch source weeks
    source_weeks = db.execute(
        select(CurriculumWeek)
        .options(
            selectinload(CurriculumWeek.days)
            .selectinload(CurriculumDay.concepts)
            .selectinload(Concept.quick_checks),
            selectinload(CurriculumWeek.days)
            .selectinload(CurriculumDay.tasks)
            .selectinload(DayTask.hints),
        )
        .where(CurriculumWeek.domain_id == source_domain_id)
        .order_by(CurriculumWeek.week_number)
    ).scalars().all()

    # 4. Clone hierarchy
    for s_week in source_weeks:
        cloned_week = CurriculumWeek(
            domain_id=new_domain.id,
            week_number=s_week.week_number,
            title=s_week.title,
            goal=s_week.goal,
            status="draft",  # All cloned content starts as draft
            version=1,
            reviewer_note=f"Cloned from Domain {source_domain.id} ({source_domain.name})",
        )
        db.add(cloned_week)
        db.flush()

        for s_day in s_week.days:
            cloned_day = CurriculumDay(
                week_id=cloned_week.id,
                day_number=s_day.day_number,
                day_type=getattr(s_day, "day_type", "learn"),
                title=s_day.title,
                goal=s_day.goal,
                estimated_minutes=s_day.estimated_minutes,
                prepare_items=copy.deepcopy(s_day.prepare_items or []),
                recap_questions=copy.deepcopy(s_day.recap_questions or []),
                status="draft",
                version=1,
            )
            db.add(cloned_day)
            db.flush()

            # Clone concepts
            for s_concept in s_day.concepts:
                cloned_concept_id = f"d{new_domain.id}_w{s_week.week_number}d{s_day.day_number}_c{s_concept.order_index}_{uuid.uuid4().hex[:6]}"
                cloned_concept = Concept(
                    id=cloned_concept_id,
                    day_id=cloned_day.id,
                    order_index=s_concept.order_index,
                    title=s_concept.title,
                    estimated_minutes=s_concept.estimated_minutes,
                    is_core=s_concept.is_core,
                    difficulty=s_concept.difficulty,
                    tier=getattr(s_concept, "tier", "essential"),
                    visual_needed=getattr(s_concept, "visual_needed", True),
                    prerequisites=copy.deepcopy(s_concept.prerequisites or []),
                    visual_waived=s_concept.visual_waived,
                    visual_waived_reason=s_concept.visual_waived_reason,
                    shared_from_concept_id=s_concept.shared_from_concept_id,
                    content_blocks=copy.deepcopy(s_concept.content_blocks or []),
                    status="draft" if s_concept.content_blocks else "needs_content",
                    version=1,
                )
                db.add(cloned_concept)
                db.flush()

                # Clone quick check questions
                for s_qc in s_concept.quick_checks:
                    cloned_qc = QuickCheckQuestion(
                        concept_id=cloned_concept.id,
                        question=s_qc.question,
                        options=copy.deepcopy(s_qc.options or []),
                        correct_option_index=s_qc.correct_option_index,
                        explanation=s_qc.explanation,
                        order_index=s_qc.order_index,
                    )
                    db.add(cloned_qc)

            # Clone tasks and hints
            for s_task in s_day.tasks:
                cloned_task = DayTask(
                    day_id=cloned_day.id,
                    task_key=f"d{new_domain.id}_{s_task.task_key}",
                    task_type=s_task.task_type,
                    title=s_task.title,
                    statement=s_task.statement,
                    requires_concepts=copy.deepcopy(s_task.requires_concepts or []),
                    verification_criteria=s_task.verification_criteria,
                    reference_solution=s_task.reference_solution,
                    starter_code=s_task.starter_code,
                    expected_output=s_task.expected_output,
                    order_index=s_task.order_index,
                )
                db.add(cloned_task)
                db.flush()

                for s_hint in s_task.hints:
                    cloned_hint = TaskHint(
                        task_id=cloned_task.id,
                        hint_level=s_hint.hint_level,
                        content=s_hint.content,
                    )
                    db.add(cloned_hint)

    db.commit()
    db.refresh(new_domain)

    # Record administrative audit event
    log_event(
        db=db,
        action="clone_domain",
        actor_user=actor_user,
        details={
            "source_domain_id": source_domain_id,
            "source_domain_name": source_domain.name,
            "target_domain_id": new_domain.id,
            "target_domain_name": new_domain.name,
            "cloned_weeks_count": len(source_weeks),
        },
    )

    return new_domain


def link_shared_concept(
    db: Session,
    concept_id: str,
    source_concept_id: str,
    actor_user: User,
) -> Concept:
    """Marks a concept as shared with another domain so its content is reused, not regenerated."""
    concept = db.get(Concept, concept_id)
    if not concept:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Concept with ID '{concept_id}' not found.",
        )

    source_concept = db.get(Concept, source_concept_id)
    if not source_concept:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Source concept with ID '{source_concept_id}' not found.",
        )

    if concept_id == source_concept_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot link a concept to itself.",
        )

    # Check for direct circular reference
    if source_concept.shared_from_concept_id == concept_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Circular reference detected: concept '{source_concept_id}' is already linked to '{concept_id}'.",
        )

    concept.shared_from_concept_id = source_concept_id
    # If the concept was in 'needs_content', linking it gives it ready content
    if concept.status == "needs_content" and (source_concept.content_blocks or source_concept.shared_from_concept_id):
        concept.status = "drafted"

    db.commit()
    db.refresh(concept)

    # Record administrative audit event
    log_event(
        db=db,
        action="link_shared_concept",
        actor_user=actor_user,
        details={
            "concept_id": concept_id,
            "concept_title": concept.title,
            "source_concept_id": source_concept_id,
            "source_concept_title": source_concept.title,
        },
    )

    return concept


def unlink_shared_concept(
    db: Session,
    concept_id: str,
    actor_user: User,
) -> Concept:
    """Removes shared link from a concept."""
    concept = db.get(Concept, concept_id)
    if not concept:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Concept with ID '{concept_id}' not found.",
        )

    prev_source = concept.shared_from_concept_id
    concept.shared_from_concept_id = None
    if not concept.content_blocks:
        concept.status = "needs_content"

    db.commit()
    db.refresh(concept)

    # Record administrative audit event
    log_event(
        db=db,
        action="unlink_shared_concept",
        actor_user=actor_user,
        details={
            "concept_id": concept_id,
            "concept_title": concept.title,
            "previous_source_concept_id": prev_source,
        },
    )

    return concept


def get_domain_progress(db: Session, domain_id: int) -> dict[str, Any]:
    """Calculates per-domain concept progress metrics:

    concepts by status (needs content, drafted, reviewed, published).
    """
    domain = db.get(Domain, domain_id)
    if not domain:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Domain with ID {domain_id} not found.",
        )

    # Query all concepts under this domain
    concepts = db.execute(
        select(Concept)
        .join(CurriculumDay, Concept.day_id == CurriculumDay.id)
        .join(CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id)
        .where(CurriculumWeek.domain_id == domain_id)
    ).scalars().all()

    total = len(concepts)
    needs_content_count = 0
    drafted_count = 0
    reviewed_count = 0
    published_count = 0

    for c in concepts:
        st = (c.status or "").lower()
        has_content = bool(c.content_blocks) or (c.shared_from_concept_id is not None)
        if st == "needs_content" or (not has_content and st != "published"):
            needs_content_count += 1
        elif st == "published":
            published_count += 1
        elif st == "reviewed":
            reviewed_count += 1
        else:
            # "draft", "drafted"
            drafted_count += 1

    pct_needs_content = round((needs_content_count / total * 100), 1) if total > 0 else 0.0
    pct_drafted = round((drafted_count / total * 100), 1) if total > 0 else 0.0
    pct_reviewed = round((reviewed_count / total * 100), 1) if total > 0 else 0.0
    pct_published = round((published_count / total * 100), 1) if total > 0 else 0.0
    pct_ready = round(((published_count + reviewed_count) / total * 100), 1) if total > 0 else 0.0

    return {
        "domain_id": domain_id,
        "domain_name": domain.name,
        "total_concepts": total,
        "needs_content": needs_content_count,
        "drafted": drafted_count,
        "reviewed": reviewed_count,
        "published": published_count,
        "pct_needs_content": pct_needs_content,
        "pct_drafted": pct_drafted,
        "pct_reviewed": pct_reviewed,
        "pct_published": pct_published,
        "pct_ready": pct_ready,
    }


def resolve_concept_content_blocks(db: Session, concept: Concept) -> list[dict[str, Any]]:
    """Resolves content blocks for a concept, falling back to linked shared concept if content is empty."""
    if concept.content_blocks and len(concept.content_blocks) > 0:
        return concept.content_blocks

    if concept.shared_from_concept_id:
        source = db.get(Concept, concept.shared_from_concept_id)
        if source and source.content_blocks:
            return source.content_blocks

    return []
