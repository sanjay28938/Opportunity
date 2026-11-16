from fastapi import APIRouter, Depends, Query, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.deps import require_admin, get_db
from app.models.user import User
from app.schemas.idea_board import (
    BoardIdeaListItem,
    BoardReportReview,
    CollegeIdeasStatsResponse,
    ReportResponse,
)
from app.services import idea_board_service

router = APIRouter(prefix="/college/ideas", tags=["college_ideas"])


class FeatureIdeaPayload(BaseModel):
    is_featured: bool


class ModerateIdeaPayload(BaseModel):
    action: str  # "hide", "open", "remove"


@router.get("/stats", response_model=CollegeIdeasStatsResponse, status_code=status.HTTP_200_OK)
def get_college_stats(
    college_id: int | None = Query(None, description="Head admin optional college filter"),
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> CollegeIdeasStatsResponse:
    return idea_board_service.get_college_stats(
        db=db,
        user=current_user,
        explicit_college_id=college_id,
    )


@router.get("/reports", response_model=list[ReportResponse], status_code=status.HTTP_200_OK)
def list_reports(
    status_filter: str | None = Query(None, alias="status", description="pending, actioned, dismissed, all"),
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> list[ReportResponse]:
    return idea_board_service.list_reports(
        db=db,
        user=current_user,
        status_filter=status_filter,
    )


@router.post("/reports/{report_id}/review", response_model=ReportResponse, status_code=status.HTTP_200_OK)
def review_report(
    report_id: int,
    payload: BoardReportReview,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ReportResponse:
    return idea_board_service.review_report(
        db=db,
        user=current_user,
        report_id=report_id,
        payload=payload,
    )


@router.post("/{idea_id}/feature", response_model=BoardIdeaListItem, status_code=status.HTTP_200_OK)
def feature_idea(
    idea_id: int,
    payload: FeatureIdeaPayload,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> BoardIdeaListItem:
    return idea_board_service.feature_idea(
        db=db,
        user=current_user,
        idea_id=idea_id,
        is_featured=payload.is_featured,
    )


@router.post("/{idea_id}/moderate", response_model=BoardIdeaListItem, status_code=status.HTTP_200_OK)
def moderate_idea(
    idea_id: int,
    payload: ModerateIdeaPayload,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> BoardIdeaListItem:
    return idea_board_service.moderate_idea_status(
        db=db,
        user=current_user,
        idea_id=idea_id,
        status_action=payload.action,
    )
