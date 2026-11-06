from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_db, require_head_admin
from app.config import settings
from app.models.user import User
from app.models.domain import Domain
from app.models.question import Question, TestSet, TestSetQuestion
from app.schemas.diagnostic import (
    TestSetResponse,
    TestSetDetailResponse,
    TestSetQuestionAdminResponse,
    QuestionUpdateRequest,
)
from app.services import diagnostic_service

router = APIRouter(prefix="/admin", tags=["admin_test_sets"])


@router.get(
    "/test-sets",
    response_model=list[TestSetResponse],
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] List all test sets across domains with composition status",
)
def list_test_sets(
    domain_id: int | None = Query(None, description="Optional domain ID filter"),
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> list[TestSetResponse]:
    stmt = select(TestSet).join(Domain, TestSet.domain_id == Domain.id).order_by(TestSet.domain_id, TestSet.version.desc())
    if domain_id:
        stmt = stmt.where(TestSet.domain_id == domain_id)

    sets = db.execute(stmt).scalars().all()
    results: list[TestSetResponse] = []

    for ts in sets:
        is_valid, all_approved, _, _ = diagnostic_service.validate_test_set_composition(db, ts)
        can_activate = is_valid and (all_approved or settings.ALLOW_DRAFT_QUESTIONS)

        results.append(
            TestSetResponse(
                id=ts.id,
                domain_id=ts.domain_id,
                domain_name=ts.domain.name,
                name=ts.name,
                version=ts.version,
                status=ts.status,
                total_questions=len(ts.set_questions),
                is_valid_composition=is_valid,
                all_approved=all_approved,
                can_activate=can_activate,
                created_at=ts.created_at,
            )
        )

    return results


@router.get(
    "/test-sets/{test_set_id}",
    response_model=TestSetDetailResponse,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Get full details, questions, and matrix grid for a test set",
)
def get_test_set_detail(
    test_set_id: int,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> TestSetDetailResponse:
    ts = db.execute(select(TestSet).where(TestSet.id == test_set_id)).scalar_one_or_none()
    if not ts:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Test set not found.")

    is_valid, all_approved, grid, _ = diagnostic_service.validate_test_set_composition(db, ts)
    can_activate = is_valid and (all_approved or settings.ALLOW_DRAFT_QUESTIONS)

    # Load questions in position order
    sq_list = (
        db.execute(
            select(TestSetQuestion, Question)
            .join(Question, TestSetQuestion.question_id == Question.id)
            .where(TestSetQuestion.test_set_id == ts.id)
            .order_by(TestSetQuestion.position)
        )
        .all()
    )

    question_responses: list[TestSetQuestionAdminResponse] = []
    for sq, q in sq_list:
        question_responses.append(
            TestSetQuestionAdminResponse(
                id=sq.id,
                position=sq.position,
                question_id=q.id,
                pattern=q.pattern,
                difficulty=q.difficulty,
                question_text=q.question_text,
                options=q.options,
                correct_answer=q.correct_answer,
                explanation=q.explanation,
                status=q.status,
                reviewer_note=q.reviewer_note,
            )
        )

    return TestSetDetailResponse(
        id=ts.id,
        domain_id=ts.domain_id,
        domain_name=ts.domain.name,
        name=ts.name,
        version=ts.version,
        status=ts.status,
        total_questions=len(question_responses),
        is_valid_composition=is_valid,
        all_approved=all_approved,
        can_activate=can_activate,
        created_at=ts.created_at,
        questions=question_responses,
        composition_grid=grid,
    )


@router.post(
    "/test-sets/{test_set_id}/activate",
    response_model=TestSetResponse,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Activate a test set after strict matrix and approval validation",
)
def activate_test_set(
    test_set_id: int,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> TestSetResponse:
    ts = diagnostic_service.activate_test_set(db, test_set_id)
    is_valid, all_approved, _, _ = diagnostic_service.validate_test_set_composition(db, ts)
    can_activate = is_valid and (all_approved or settings.ALLOW_DRAFT_QUESTIONS)

    return TestSetResponse(
        id=ts.id,
        domain_id=ts.domain_id,
        domain_name=ts.domain.name,
        name=ts.name,
        version=ts.version,
        status=ts.status,
        total_questions=len(ts.set_questions),
        is_valid_composition=is_valid,
        all_approved=all_approved,
        can_activate=can_activate,
        created_at=ts.created_at,
    )


@router.post(
    "/questions/{question_id}/approve",
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Approve a question after SME human review",
)
def approve_question(
    question_id: int,
    payload: dict[str, str] | None = None,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    q = db.execute(select(Question).where(Question.id == question_id)).scalar_one_or_none()
    if not q:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found.")

    note = (payload or {}).get("reviewer_note", "Approved by SME reviewer")
    q.status = "approved"
    q.reviewer_note = note
    db.commit()
    return {"id": q.id, "status": q.status, "reviewer_note": q.reviewer_note}


@router.post(
    "/questions/{question_id}/reject",
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Reject question back to draft status with feedback note",
)
def reject_question(
    question_id: int,
    payload: dict[str, str] | None = None,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    q = db.execute(select(Question).where(Question.id == question_id)).scalar_one_or_none()
    if not q:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found.")

    note = (payload or {}).get("reviewer_note", "Needs SME revision")
    q.status = "draft"
    q.reviewer_note = note
    db.commit()
    return {"id": q.id, "status": q.status, "reviewer_note": q.reviewer_note}


@router.patch(
    "/questions/{question_id}",
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Edit draft question content or explanation",
)
def edit_question(
    question_id: int,
    payload: QuestionUpdateRequest,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    q = db.execute(select(Question).where(Question.id == question_id)).scalar_one_or_none()
    if not q:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found.")

    if payload.question_text is not None:
        q.question_text = payload.question_text
    if payload.options is not None:
        if len(payload.options) != 4 or len(set(payload.options)) != 4:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Question must have exactly 4 distinct options.")
        q.options = payload.options
    if payload.correct_answer is not None:
        if payload.correct_answer not in (payload.options or q.options):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Correct answer must be one of the 4 options.")
        q.correct_answer = payload.correct_answer
    if payload.explanation is not None:
        q.explanation = payload.explanation
    if payload.status is not None:
        q.status = payload.status
    if payload.reviewer_note is not None:
        q.reviewer_note = payload.reviewer_note

    db.commit()
    return {
        "id": q.id,
        "question_text": q.question_text,
        "options": q.options,
        "correct_answer": q.correct_answer,
        "explanation": q.explanation,
        "status": q.status,
        "reviewer_note": q.reviewer_note,
    }
