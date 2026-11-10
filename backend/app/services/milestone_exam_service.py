import uuid
from datetime import datetime, timezone
from typing import Any
from fastapi import HTTPException, status
from sqlalchemy import select, and_
from sqlalchemy.orm import Session

from app.models.milestone_exam import DomainMilestoneExam
from app.models.domain import Domain
from app.models.user import User
from app.schemas.milestone_exam import MilestoneExamCreateUpdate
from app.services.audit_service import log_event
from app.services.checkpoint_service import PHASE_QUESTION_BANKS, _detect_bank_key


def list_milestone_exams_for_domain(db: Session, domain_id: int) -> list[DomainMilestoneExam]:
    """Lists all configured milestone exams for a specific domain ordered by checkpoint index."""
    stmt = (
        select(DomainMilestoneExam)
        .where(DomainMilestoneExam.domain_id == domain_id)
        .order_by(DomainMilestoneExam.checkpoint_index)
    )
    return list(db.scalars(stmt).all())


def get_milestone_exam(db: Session, exam_id: int) -> DomainMilestoneExam:
    """Retrieves a single milestone exam by its primary key ID."""
    exam = db.scalar(select(DomainMilestoneExam).where(DomainMilestoneExam.id == exam_id))
    if not exam:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Milestone exam with ID {exam_id} not found.",
        )
    return exam


def get_milestone_exam_by_domain_and_index(
    db: Session, domain_id: int, checkpoint_index: int
) -> DomainMilestoneExam | None:
    """Retrieves a milestone exam for a specific domain and checkpoint index."""
    stmt = select(DomainMilestoneExam).where(
        and_(
            DomainMilestoneExam.domain_id == domain_id,
            DomainMilestoneExam.checkpoint_index == checkpoint_index,
            DomainMilestoneExam.is_active.is_(True),
        )
    )
    return db.scalar(stmt)


def seed_default_milestone_exam(
    db: Session, domain_id: int, checkpoint_index: int, actor_user: User
) -> DomainMilestoneExam:
    """Seeds a milestone exam with standard default questions from the domain bank if not already present."""
    domain = db.scalar(select(Domain).where(Domain.id == domain_id))
    if not domain:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Domain with ID {domain_id} not found.",
        )

    existing = db.scalar(
        select(DomainMilestoneExam).where(
            DomainMilestoneExam.domain_id == domain_id,
            DomainMilestoneExam.checkpoint_index == checkpoint_index,
        )
    )

    bank_key = _detect_bank_key(domain.name, f"Phase {checkpoint_index}")
    raw_bank = PHASE_QUESTION_BANKS.get(bank_key, PHASE_QUESTION_BANKS["web_fundamentals"])

    questions = []
    for q in raw_bank[:10]:
        questions.append(
            {
                "id": q.get("id") or f"q_{uuid.uuid4().hex[:8]}",
                "question_text": q.get("question", ""),
                "options": list(q.get("options", [])),
                "correct_index": int(q.get("correct_index", 0)),
                "explanation": q.get("explanation", ""),
                "concept": q.get("concept", "General"),
            }
        )

    title = f"{domain.name} - Milestone Exam #{checkpoint_index}"
    description = f"Comprehensive evaluation covering {domain.name} curriculum up to Checkpoint #{checkpoint_index}."

    if existing:
        existing.title = title
        existing.description = description
        existing.questions = questions
        existing.time_limit_minutes = 30
        existing.passing_percentage = 60.0
        existing.is_active = True
        existing.updated_at = datetime.now(timezone.utc)
        exam = existing
    else:
        exam = DomainMilestoneExam(
            domain_id=domain_id,
            checkpoint_index=checkpoint_index,
            title=title,
            description=description,
            time_limit_minutes=30,
            passing_percentage=60.0,
            questions=questions,
            is_active=True,
        )
        db.add(exam)

    db.commit()
    db.refresh(exam)

    log_event(
        db=db,
        action="milestone_exam_seed",
        actor_user=actor_user,
        details={
            "exam_id": exam.id,
            "domain_id": domain_id,
            "checkpoint_index": checkpoint_index,
            "question_count": len(questions),
        },
    )

    return exam


def upsert_milestone_exam(
    db: Session,
    domain_id: int,
    checkpoint_index: int,
    payload: MilestoneExamCreateUpdate,
    actor_user: User,
) -> DomainMilestoneExam:
    """Creates or updates a milestone exam's metadata, time limit, and questions."""
    domain = db.scalar(select(Domain).where(Domain.id == domain_id))
    if not domain:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Domain with ID {domain_id} not found.",
        )

    # Format questions cleanly
    formatted_questions = [
        {
            "id": q.id if q.id else f"q_{uuid.uuid4().hex[:8]}",
            "question_text": q.question_text,
            "options": q.options,
            "correct_index": q.correct_index,
            "explanation": q.explanation,
            "concept": q.concept,
        }
        for q in payload.questions
    ]

    exam = db.scalar(
        select(DomainMilestoneExam).where(
            DomainMilestoneExam.domain_id == domain_id,
            DomainMilestoneExam.checkpoint_index == checkpoint_index,
        )
    )

    if exam:
        exam.title = payload.title
        exam.description = payload.description
        exam.time_limit_minutes = payload.time_limit_minutes
        exam.passing_percentage = payload.passing_percentage
        exam.questions = formatted_questions
        exam.is_active = payload.is_active
        exam.updated_at = datetime.now(timezone.utc)
    else:
        exam = DomainMilestoneExam(
            domain_id=domain_id,
            checkpoint_index=checkpoint_index,
            title=payload.title,
            description=payload.description,
            time_limit_minutes=payload.time_limit_minutes,
            passing_percentage=payload.passing_percentage,
            questions=formatted_questions,
            is_active=payload.is_active,
        )
        db.add(exam)

    db.commit()
    db.refresh(exam)

    log_event(
        db=db,
        action="milestone_exam_upsert",
        actor_user=actor_user,
        details={
            "exam_id": exam.id,
            "domain_id": domain_id,
            "checkpoint_index": checkpoint_index,
            "title": exam.title,
            "time_limit_minutes": exam.time_limit_minutes,
            "question_count": len(formatted_questions),
        },
    )

    return exam


def delete_milestone_exam(db: Session, exam_id: int, actor_user: User) -> bool:
    """Deletes a milestone exam by ID."""
    exam = get_milestone_exam(db, exam_id)
    domain_id = exam.domain_id
    checkpoint_index = exam.checkpoint_index

    db.delete(exam)
    db.commit()

    log_event(
        db=db,
        action="milestone_exam_delete",
        actor_user=actor_user,
        details={
            "exam_id": exam_id,
            "domain_id": domain_id,
            "checkpoint_index": checkpoint_index,
        },
    )
    return True
