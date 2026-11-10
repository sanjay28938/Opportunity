from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import require_head_admin, get_db
from app.models.user import User
from app.schemas.milestone_exam import (
    MilestoneExamCreateUpdate,
    MilestoneExamResponse,
    MilestoneExamSummaryItem,
)
from app.services import milestone_exam_service

router = APIRouter(prefix="/admin/milestones", tags=["Admin Milestone Exams"])


@router.get(
    "",
    response_model=list[MilestoneExamSummaryItem],
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] List all milestone exams configured for a domain",
)
def list_domain_milestones(
    domain_id: int = Query(..., description="Target domain ID"),
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> list[MilestoneExamSummaryItem]:
    exams = milestone_exam_service.list_milestone_exams_for_domain(db, domain_id)
    return [
        MilestoneExamSummaryItem(
            id=e.id,
            domain_id=e.domain_id,
            checkpoint_index=e.checkpoint_index,
            title=e.title,
            time_limit_minutes=e.time_limit_minutes,
            passing_percentage=e.passing_percentage,
            total_questions=len(e.questions) if e.questions else 0,
            is_active=e.is_active,
        )
        for e in exams
    ]


@router.get(
    "/{exam_id}",
    response_model=MilestoneExamResponse,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Get full details and questions for a milestone exam",
)
def get_milestone_exam(
    exam_id: int,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> MilestoneExamResponse:
    exam = milestone_exam_service.get_milestone_exam(db, exam_id)
    return MilestoneExamResponse(
        id=exam.id,
        domain_id=exam.domain_id,
        domain_name=exam.domain.name if exam.domain else None,
        checkpoint_index=exam.checkpoint_index,
        title=exam.title,
        description=exam.description,
        time_limit_minutes=exam.time_limit_minutes,
        passing_percentage=exam.passing_percentage,
        questions=exam.questions or [],
        total_questions=len(exam.questions) if exam.questions else 0,
        is_active=exam.is_active,
        created_at=exam.created_at,
        updated_at=exam.updated_at,
    )


@router.post(
    "/seed",
    response_model=MilestoneExamResponse,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Pre-populate milestone exam with 10 default domain questions for editing",
)
def seed_milestone_exam(
    domain_id: int = Query(..., description="Target domain ID"),
    checkpoint_index: int = Query(..., description="Checkpoint index (e.g. 1, 2, 3)"),
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> MilestoneExamResponse:
    exam = milestone_exam_service.seed_default_milestone_exam(
        db, domain_id=domain_id, checkpoint_index=checkpoint_index, actor_user=current_user
    )
    return MilestoneExamResponse(
        id=exam.id,
        domain_id=exam.domain_id,
        domain_name=exam.domain.name if exam.domain else None,
        checkpoint_index=exam.checkpoint_index,
        title=exam.title,
        description=exam.description,
        time_limit_minutes=exam.time_limit_minutes,
        passing_percentage=exam.passing_percentage,
        questions=exam.questions or [],
        total_questions=len(exam.questions) if exam.questions else 0,
        is_active=exam.is_active,
        created_at=exam.created_at,
        updated_at=exam.updated_at,
    )


@router.post(
    "",
    response_model=MilestoneExamResponse,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Create or upsert a milestone exam for a domain and checkpoint index",
)
def upsert_milestone_exam(
    payload: MilestoneExamCreateUpdate,
    domain_id: int = Query(..., description="Target domain ID"),
    checkpoint_index: int = Query(..., description="Checkpoint index (e.g. 1, 2, 3)"),
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> MilestoneExamResponse:
    exam = milestone_exam_service.upsert_milestone_exam(
        db,
        domain_id=domain_id,
        checkpoint_index=checkpoint_index,
        payload=payload,
        actor_user=current_user,
    )
    return MilestoneExamResponse(
        id=exam.id,
        domain_id=exam.domain_id,
        domain_name=exam.domain.name if exam.domain else None,
        checkpoint_index=exam.checkpoint_index,
        title=exam.title,
        description=exam.description,
        time_limit_minutes=exam.time_limit_minutes,
        passing_percentage=exam.passing_percentage,
        questions=exam.questions or [],
        total_questions=len(exam.questions) if exam.questions else 0,
        is_active=exam.is_active,
        created_at=exam.created_at,
        updated_at=exam.updated_at,
    )


@router.put(
    "/{exam_id}",
    response_model=MilestoneExamResponse,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Update an existing milestone exam by ID",
)
def update_milestone_exam(
    exam_id: int,
    payload: MilestoneExamCreateUpdate,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> MilestoneExamResponse:
    existing = milestone_exam_service.get_milestone_exam(db, exam_id)
    exam = milestone_exam_service.upsert_milestone_exam(
        db,
        domain_id=existing.domain_id,
        checkpoint_index=existing.checkpoint_index,
        payload=payload,
        actor_user=current_user,
    )
    return MilestoneExamResponse(
        id=exam.id,
        domain_id=exam.domain_id,
        domain_name=exam.domain.name if exam.domain else None,
        checkpoint_index=exam.checkpoint_index,
        title=exam.title,
        description=exam.description,
        time_limit_minutes=exam.time_limit_minutes,
        passing_percentage=exam.passing_percentage,
        questions=exam.questions or [],
        total_questions=len(exam.questions) if exam.questions else 0,
        is_active=exam.is_active,
        created_at=exam.created_at,
        updated_at=exam.updated_at,
    )


@router.delete(
    "/{exam_id}",
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Delete a milestone exam by ID",
)
def delete_milestone_exam(
    exam_id: int,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    milestone_exam_service.delete_milestone_exam(db, exam_id, current_user)
    return {"ok": True, "message": f"Milestone exam {exam_id} deleted successfully."}
