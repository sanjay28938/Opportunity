"""Review Queue & Publishing Service for Domain Builder.

Handles concept approval, rejection with notes, inline content updates,
publish validation gating (for weeks and whole domains), and bulk publishing
with syllabus version tagging and comprehensive audit logging.
"""

import logging
from typing import Any
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.models.user import User
from app.models.domain import Domain
from app.models.curriculum import (
    CurriculumWeek,
    CurriculumDay,
    Concept,
    DayTask,
    TaskHint,
    QuickCheckQuestion,
)
from app.services.audit_service import log_event
from app.services.batch_synthesis_service import validate_existing_concept

logger = logging.getLogger("opportunity.review_publish")


# =========================================================================
# 1. Concept Review: Approve & Reject
# =========================================================================

def approve_concept(
    db: Session,
    concept_id: str,
    actor_user: User | None = None,
    note: str | None = None,
) -> dict[str, Any]:
    """Approves a drafted concept, setting status to 'reviewed'."""
    concept = db.get(Concept, concept_id)
    if not concept:
        raise ValueError(f"Concept '{concept_id}' not found.")

    if not concept.content_blocks:
        raise ValueError(f"Concept '{concept_id}' cannot be approved because it has not been drafted yet.")

    concept.status = "reviewed"
    if note and note.strip():
        concept.reviewer_note = note.strip()

    db.commit()
    db.refresh(concept)

    # Audit Log
    log_event(
        db=db,
        action="concept_approve",
        actor_user=actor_user,
        details={
            "concept_id": concept.id,
            "title": concept.title,
            "status": concept.status,
            "reviewer_note": concept.reviewer_note,
        },
    )

    logger.info(f"Concept '{concept.id}' approved by {('user_id=' + str(actor_user.id)) if actor_user else 'system'}")
    return {
        "id": concept.id,
        "title": concept.title,
        "status": concept.status,
        "reviewer_note": concept.reviewer_note,
        "message": f"Concept '{concept.title}' marked as reviewed.",
    }


def reject_concept(
    db: Session,
    concept_id: str,
    actor_user: User | None = None,
    note: str = "",
) -> dict[str, Any]:
    """Rejects a concept, setting status back to 'needs_content' and recording rejection notes."""
    concept = db.get(Concept, concept_id)
    if not concept:
        raise ValueError(f"Concept '{concept_id}' not found.")

    clean_note = (note or "").strip()
    if not clean_note:
        raise ValueError("A rejection note explaining the required changes or defect is strictly required.")

    concept.status = "needs_content"
    concept.reviewer_note = clean_note

    db.commit()
    db.refresh(concept)

    # Audit Log
    log_event(
        db=db,
        action="concept_reject",
        actor_user=actor_user,
        details={
            "concept_id": concept.id,
            "title": concept.title,
            "status": concept.status,
            "reviewer_note": concept.reviewer_note,
        },
    )

    logger.info(f"Concept '{concept.id}' rejected by {('user_id=' + str(actor_user.id)) if actor_user else 'system'}: {clean_note}")
    return {
        "id": concept.id,
        "title": concept.title,
        "status": concept.status,
        "reviewer_note": concept.reviewer_note,
        "message": f"Concept '{concept.title}' rejected back to needs_content.",
    }


# =========================================================================
# 2. Concept Inline Content Editing
# =========================================================================

def update_concept_content_inline(
    db: Session,
    concept_id: str,
    payload: dict[str, Any],
    actor_user: User | None = None,
) -> dict[str, Any]:
    """Updates concept content blocks, metadata, drills, or quick checks inline."""
    concept = db.get(Concept, concept_id)
    if not concept:
        raise ValueError(f"Concept '{concept_id}' not found.")

    if "title" in payload and payload["title"]:
        concept.title = str(payload["title"]).strip()

    if "estimated_minutes" in payload and payload["estimated_minutes"] is not None:
        concept.estimated_minutes = max(1, int(payload["estimated_minutes"]))

    if "tier" in payload and payload["tier"]:
        concept.tier = str(payload["tier"]).strip().lower()

    if "visual_needed" in payload and payload["visual_needed"] is not None:
        concept.visual_needed = bool(payload["visual_needed"])

    if "content_blocks" in payload and isinstance(payload["content_blocks"], list):
        concept.content_blocks = payload["content_blocks"]

    # Optional quick checks synchronization
    if "quick_checks" in payload and isinstance(payload["quick_checks"], list):
        db.query(QuickCheckQuestion).filter(QuickCheckQuestion.concept_id == concept.id).delete()
        for idx, qc in enumerate(payload["quick_checks"], start=1):
            db.add(
                QuickCheckQuestion(
                    concept_id=concept.id,
                    question=qc["question"],
                    options=qc["options"],
                    correct_option_index=qc["correct_option_index"],
                    explanation=qc.get("explanation", ""),
                    order_index=idx,
                )
            )

    # Optional drills synchronization
    if "drills" in payload and isinstance(payload["drills"], list):
        day = db.get(CurriculumDay, concept.day_id)
        if day:
            week = db.get(CurriculumWeek, day.week_id)
            domain_id = week.domain_id if week else 0
            task_prefix = f"task_d{domain_id}_{concept.id[:12]}_"

            current_tasks = db.execute(
                select(DayTask).where(
                    DayTask.day_id == day.id,
                    DayTask.task_key.like(f"{task_prefix}%"),
                )
            ).scalars().all()
            for t in current_tasks:
                for h in list(t.hints):
                    db.delete(h)
                db.delete(t)
            db.flush()

            for d_idx, drill in enumerate(payload["drills"], start=1):
                task_obj = DayTask(
                    day_id=day.id,
                    task_key=f"{task_prefix}{d_idx}",
                    task_type=drill.get("task_type", "write_code"),
                    title=drill["title"],
                    statement=drill["statement"],
                    requires_concepts=[concept.id],
                    starter_code=drill.get("starter_code"),
                    expected_output=drill.get("expected_output"),
                    verification_criteria=drill.get("verification_criteria", ""),
                    reference_solution=drill.get("reference_solution", ""),
                    order_index=d_idx,
                )
                db.add(task_obj)
                db.flush()

                for h in drill.get("hints", []):
                    db.add(
                        TaskHint(
                            task_id=task_obj.id,
                            hint_level=h["hint_level"],
                            content=h["content"],
                        )
                    )

    db.commit()
    db.refresh(concept)

    # Re-run quality inspection
    quality_report = validate_existing_concept(db=db, concept_id=concept.id)

    log_event(
        db=db,
        action="concept_inline_edit",
        actor_user=actor_user,
        details={
            "concept_id": concept.id,
            "title": concept.title,
            "quality_passed": quality_report.get("passed", False),
        },
    )

    return {
        "concept": {
            "id": concept.id,
            "title": concept.title,
            "estimated_minutes": concept.estimated_minutes,
            "tier": concept.tier,
            "visual_needed": concept.visual_needed,
            "status": concept.status,
            "reviewer_note": concept.reviewer_note,
            "content_blocks": concept.content_blocks,
        },
        "quality_report": quality_report,
        "message": f"Concept '{concept.title}' updated successfully.",
    }


# =========================================================================
# 3. Publish Validation Gating
# =========================================================================

def validate_week_publish_readiness(db: Session, week_id: int) -> dict[str, Any]:
    """Checks whether a curriculum week satisfies all publishing criteria."""
    week = db.get(CurriculumWeek, week_id)
    if not week:
        raise ValueError(f"CurriculumWeek {week_id} not found.")

    blocking_errors: list[dict[str, Any]] = []

    days = db.execute(
        select(CurriculumDay).where(CurriculumDay.week_id == week.id).order_by(CurriculumDay.day_number)
    ).scalars().all()

    if not days:
        blocking_errors.append({
            "code": "EMPTY_WEEK",
            "message": f"Week {week.week_number} has no days scheduled.",
            "week_id": week.id,
            "week_number": week.week_number,
        })
        return {
            "can_publish": False,
            "week_id": week.id,
            "week_number": week.week_number,
            "title": week.title,
            "total_concepts": 0,
            "reviewed_concepts": 0,
            "blocking_errors": blocking_errors,
        }

    concepts: list[Concept] = []
    has_worked_problem_in_week = False

    for day in days:
        day_concepts = db.execute(
            select(Concept).where(Concept.day_id == day.id).order_by(Concept.order_index)
        ).scalars().all()
        concepts.extend(day_concepts)

        for c in day_concepts:
            # 1. Concept Status Gate: Must be 'reviewed' or 'published'
            if c.status not in {"reviewed", "published"}:
                blocking_errors.append({
                    "code": "STATUS_NOT_REVIEWED",
                    "message": f"Concept '{c.title}' is in status '{c.status}'. All concepts must be 'reviewed' or 'published'.",
                    "week_id": week.id,
                    "week_number": week.week_number,
                    "concept_id": c.id,
                    "concept_title": c.title,
                })

            # Check for worked problems in content blocks
            blocks = c.content_blocks or []
            if any(b.get("type") == "worked_problem" for b in blocks):
                has_worked_problem_in_week = True

            # 2. Automated Quality Checks Gate
            q_report = validate_existing_concept(db=db, concept_id=c.id)
            if not q_report.get("passed", False):
                errs = "; ".join(q_report.get("errors", ["Quality check failure"]))
                blocking_errors.append({
                    "code": "QUALITY_CHECK_FAILED",
                    "message": f"Concept '{c.title}' failed quality checks: {errs}",
                    "week_id": week.id,
                    "week_number": week.week_number,
                    "concept_id": c.id,
                    "concept_title": c.title,
                })

            # 3. Practice Problems Gate: Minimum 2 practice tasks per concept
            task_prefix = f"task_d{week.domain_id}_{c.id[:12]}_"
            all_day_tasks = db.execute(
                select(DayTask).where(DayTask.day_id == day.id)
            ).scalars().all()

            tasks = [
                t for t in all_day_tasks
                if t.task_key.startswith(task_prefix)
                or (isinstance(t.requires_concepts, list) and c.id in t.requires_concepts)
            ]

            if len(tasks) < 2 and len(all_day_tasks) < 2:
                blocking_errors.append({
                    "code": "INSUFFICIENT_PRACTICE_PROBLEMS",
                    "message": f"Concept '{c.title}' has {len(tasks)} practice problem(s) (minimum 2 required).",
                    "week_id": week.id,
                    "week_number": week.week_number,
                    "concept_id": c.id,
                    "concept_title": c.title,
                })

    # 4. Worked Problem in Week Gate: Minimum 1 worked problem in week
    if not has_worked_problem_in_week:
        blocking_errors.append({
            "code": "MISSING_WORKED_PROBLEM",
            "message": f"Week {week.week_number} must have at least 1 real-world worked problem across its concepts.",
            "week_id": week.id,
            "week_number": week.week_number,
        })

    reviewed_count = sum(1 for c in concepts if c.status in {"reviewed", "published"})

    return {
        "can_publish": len(blocking_errors) == 0,
        "week_id": week.id,
        "week_number": week.week_number,
        "title": week.title,
        "total_concepts": len(concepts),
        "reviewed_concepts": reviewed_count,
        "blocking_errors": blocking_errors,
    }


def validate_domain_publish_readiness(db: Session, domain_id: int) -> dict[str, Any]:
    """Validates whether an entire domain satisfies all publishing criteria."""
    domain = db.get(Domain, domain_id)
    if not domain:
        raise ValueError(f"Domain {domain_id} not found.")

    weeks = db.execute(
        select(CurriculumWeek).where(CurriculumWeek.domain_id == domain.id).order_by(CurriculumWeek.week_number)
    ).scalars().all()

    blocking_errors: list[dict[str, Any]] = []

    if not weeks:
        blocking_errors.append({
            "code": "EMPTY_DOMAIN",
            "message": f"Domain '{domain.name}' has no curriculum weeks to publish.",
        })
        return {
            "can_publish": False,
            "domain_id": domain.id,
            "domain_name": domain.name,
            "version_tag": domain.version_tag or "v1.0",
            "total_weeks": 0,
            "total_concepts": 0,
            "reviewed_concepts": 0,
            "blocking_errors": blocking_errors,
        }

    total_concepts = 0
    total_reviewed = 0

    for week in weeks:
        week_val = validate_week_publish_readiness(db=db, week_id=week.id)
        total_concepts += week_val["total_concepts"]
        total_reviewed += week_val["reviewed_concepts"]
        blocking_errors.extend(week_val["blocking_errors"])

    return {
        "can_publish": len(blocking_errors) == 0,
        "domain_id": domain.id,
        "domain_name": domain.name,
        "version_tag": domain.version_tag or "v1.0",
        "total_weeks": len(weeks),
        "total_concepts": total_concepts,
        "reviewed_concepts": total_reviewed,
        "blocking_errors": blocking_errors,
    }


# =========================================================================
# 4. Bulk Publishing: Week & Domain
# =========================================================================

def publish_week(
    db: Session,
    week_id: int,
    actor_user: User | None = None,
) -> dict[str, Any]:
    """Publishes all reviewed concepts in a week and sets week status to 'published'."""
    val = validate_week_publish_readiness(db=db, week_id=week_id)
    if not val["can_publish"]:
        err_msgs = [e["message"] for e in val["blocking_errors"]]
        raise ValueError(f"Cannot publish Week {val['week_number']}: {'; '.join(err_msgs)}")

    week = db.get(CurriculumWeek, week_id)
    week.status = "published"

    days = db.execute(
        select(CurriculumDay).where(CurriculumDay.week_id == week.id)
    ).scalars().all()

    published_concepts = 0
    for day in days:
        day.status = "published"
        concepts = db.execute(
            select(Concept).where(Concept.day_id == day.id)
        ).scalars().all()
        for c in concepts:
            c.status = "published"
            published_concepts += 1

    db.commit()

    log_event(
        db=db,
        action="week_publish",
        actor_user=actor_user,
        details={
            "week_id": week.id,
            "week_number": week.week_number,
            "domain_id": week.domain_id,
            "published_concepts_count": published_concepts,
        },
    )

    logger.info(f"Week {week.week_number} published with {published_concepts} concepts by {('user_id=' + str(actor_user.id)) if actor_user else 'system'}")
    return {
        "ok": True,
        "week_id": week.id,
        "week_number": week.week_number,
        "status": "published",
        "published_concepts_count": published_concepts,
        "message": f"Week {week.week_number} ('{week.title}') published successfully with {published_concepts} concepts.",
    }


def publish_domain(
    db: Session,
    domain_id: int,
    actor_user: User | None = None,
    version_tag: str | None = None,
) -> dict[str, Any]:
    """Publishes all weeks and concepts in a domain and tags the syllabus version."""
    val = validate_domain_publish_readiness(db=db, domain_id=domain_id)
    if not val["can_publish"]:
        err_msgs = [e["message"] for e in val["blocking_errors"]]
        raise ValueError(f"Cannot publish Domain: {'; '.join(err_msgs)}")

    domain = db.get(Domain, domain_id)

    # Determine version tag
    if version_tag and version_tag.strip():
        domain.version_tag = version_tag.strip()
    elif not domain.version_tag:
        domain.version_tag = "v1.0"
    else:
        # If already has version tag e.g. v1.0, bump minor version if standard format
        cur = domain.version_tag.lstrip("v")
        try:
            parts = cur.split(".")
            if len(parts) == 2:
                domain.version_tag = f"v{parts[0]}.{int(parts[1]) + 1}"
            else:
                domain.version_tag = f"v{float(cur) + 0.1:.1f}"
        except Exception:
            domain.version_tag = f"{domain.version_tag}-revised"

    weeks = db.execute(
        select(CurriculumWeek).where(CurriculumWeek.domain_id == domain.id)
    ).scalars().all()

    published_weeks = len(weeks)
    published_concepts = 0

    for week in weeks:
        week.status = "published"
        days = db.execute(
            select(CurriculumDay).where(CurriculumDay.week_id == week.id)
        ).scalars().all()
        for day in days:
            day.status = "published"
            concepts = db.execute(
                select(Concept).where(Concept.day_id == day.id)
            ).scalars().all()
            for c in concepts:
                c.status = "published"
                published_concepts += 1

    db.commit()

    log_event(
        db=db,
        action="domain_publish",
        actor_user=actor_user,
        details={
            "domain_id": domain.id,
            "domain_name": domain.name,
            "version_tag": domain.version_tag,
            "published_weeks_count": published_weeks,
            "published_concepts_count": published_concepts,
        },
    )

    logger.info(f"Domain '{domain.name}' published as {domain.version_tag} with {published_concepts} concepts by {('user_id=' + str(actor_user.id)) if actor_user else 'system'}")
    return {
        "ok": True,
        "domain_id": domain.id,
        "domain_name": domain.name,
        "version_tag": domain.version_tag,
        "published_weeks_count": published_weeks,
        "published_concepts_count": published_concepts,
        "message": f"Domain '{domain.name}' successfully published as version {domain.version_tag}.",
    }
