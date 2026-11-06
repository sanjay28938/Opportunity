from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.models.diagnostic_test import DiagnosticTest
from app.models.question import Question
from app.models.domain import Domain
from app.schemas.diagnostic import (
    DiagnosticStartResponse,
    AnswerSubmitRequest,
    AnswerSubmitResponse,
    TabSwitchRequest,
    DiagnosticResultResponse,
    QuestionPublicResponse,
)
from app.services import diagnostic_service

router = APIRouter(prefix="/diagnostic", tags=["diagnostic"])


@router.post(
    "/start",
    response_model=DiagnosticStartResponse,
    status_code=status.HTTP_200_OK,
    summary="Start or resume the fixed 30-question starting diagnostic assessment",
)
def start_diagnostic_test(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DiagnosticStartResponse:
    res = diagnostic_service.start_or_resume_test(db, current_user)
    return DiagnosticStartResponse(**res)


@router.get(
    "/current",
    status_code=status.HTTP_200_OK,
    summary="Check current active diagnostic test session status",
)
def get_current_test(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    from app.services.profile_service import get_profile_by_user_id

    profile = get_profile_by_user_id(db, current_user.id)
    if not profile or not profile.domain_id:
        return {"active": False, "reason": "no_domain"}

    # Check for in-progress test
    active_test = db.execute(
        select(DiagnosticTest).where(
            DiagnosticTest.user_id == current_user.id,
            DiagnosticTest.domain_id == profile.domain_id,
            DiagnosticTest.is_completed == False,
        )
    ).scalars().first()

    if not active_test:
        # Check if user already completed test
        completed_test = db.execute(
            select(DiagnosticTest).where(
                DiagnosticTest.user_id == current_user.id,
                DiagnosticTest.domain_id == profile.domain_id,
                DiagnosticTest.is_completed == True,
            )
        ).scalars().first()
        if completed_test:
            return {"active": False, "completed": True, "test_id": completed_test.id}
        return {"active": False, "completed": False}

    # Verify time remaining
    remaining = diagnostic_service.calculate_remaining_seconds(active_test.started_at, active_test.time_limit_minutes)

    if remaining <= 0:
        diagnostic_service.finalize_test_session(db, active_test)
        return {"active": False, "completed": True, "test_id": active_test.id}

    answered_count = len(active_test.answers)
    if answered_count >= 30:
        diagnostic_service.finalize_test_session(db, active_test)
        return {"active": False, "completed": True, "test_id": active_test.id}

    current_pos = answered_count + 1
    current_q_id = active_test.question_order[answered_count]
    shuffled_info = active_test.shuffled_data[str(current_q_id)]
    q_obj = db.execute(select(Question).where(Question.id == current_q_id)).scalar_one()

    public_q = QuestionPublicResponse(
        id=q_obj.id,
        question_text=q_obj.question_text,
        pattern=q_obj.pattern,
        difficulty=q_obj.difficulty,
        options=shuffled_info["options"],
        position=current_pos,
        total_questions=30,
    )

    domain = db.execute(select(Domain).where(Domain.id == profile.domain_id)).scalar_one()

    return {
        "active": True,
        "test_id": active_test.id,
        "domain_id": profile.domain_id,
        "domain_name": domain.name,
        "current_question_index": current_pos,
        "total_questions": 30,
        "time_limit_minutes": active_test.time_limit_minutes,
        "time_remaining_seconds": remaining,
        "question": public_q.model_dump(),
    }


@router.post(
    "/{test_id}/answer",
    response_model=AnswerSubmitResponse,
    status_code=status.HTTP_200_OK,
    summary="Submit answer for the current question and advance",
)
def submit_question_answer(
    test_id: int,
    payload: AnswerSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AnswerSubmitResponse:
    res = diagnostic_service.submit_answer(
        db=db,
        test_id=test_id,
        user_id=current_user.id,
        question_id=payload.question_id,
        selected_answer=payload.selected_answer,
        time_spent_seconds=payload.time_spent_seconds,
    )
    return AnswerSubmitResponse(**res)


@router.post(
    "/{test_id}/tab-switch",
    status_code=status.HTTP_200_OK,
    summary="Record tab switch count as anti-cheat metric",
)
def record_tab_switch(
    test_id: int,
    payload: TabSwitchRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, int]:
    count = diagnostic_service.record_tab_switch(
        db=db,
        test_id=test_id,
        user_id=current_user.id,
        count=payload.count,
    )
    return {"tab_switch_count": count}


@router.get(
    "/{test_id}/result",
    response_model=DiagnosticResultResponse,
    status_code=status.HTTP_200_OK,
    summary="Retrieve diagnostic assessment scorecard (no answer keys or explanations)",
)
def get_assessment_result(
    test_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DiagnosticResultResponse:
    return diagnostic_service.get_test_result(db, test_id, current_user)
