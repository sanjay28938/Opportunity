import logging
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.activity import StreakResponse, TaskSubmissionPayload, TaskSubmissionResponse
from app.services import activity_service
from app.services.error_utils import safe_http_exception

logger = logging.getLogger("opportunity.activities")
router = APIRouter(tags=["activities"])


@router.post(
    "/plan-steps/{step_id}/submit-task",
    response_model=TaskSubmissionResponse,
    status_code=status.HTTP_200_OK,
    summary="Submit student solution or reflection for a daily task, auto-completing the step and updating streak",
)
def submit_step_task(
    step_id: int,
    payload: TaskSubmissionPayload,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TaskSubmissionResponse:
    try:
        return activity_service.record_step_activity(
            db=db,
            user_id=current_user.id,
            plan_step_id=step_id,
            activity_type=payload.activity_type,
            submission_content=payload.submission_content,
        )
    except ValueError as e:
        raise safe_http_exception(
            status.HTTP_404_NOT_FOUND,
            "Plan step activity target not found.",
            e,
            logger=logger,
            context="activities.submit_step_task",
        ) from e


@router.get(
    "/activities/streak",
    response_model=StreakResponse,
    status_code=status.HTTP_200_OK,
    summary="Fetch current daily streak, best streak, and 60-day calendar activity map",
)
def get_user_streak(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> StreakResponse:
    return activity_service.get_user_streak(db=db, user_id=current_user.id)
