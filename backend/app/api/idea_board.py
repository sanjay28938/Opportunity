from typing import Literal
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.idea_board import (
    BoardCommentCreate,
    BoardCommentResponse,
    BoardIdeaCreate,
    BoardIdeaDetailResponse,
    BoardIdeaListItem,
    BoardIdeaUpdate,
    BoardJoinRequestCreate,
    BoardJoinRequestResponse,
    BoardJoinRequestReview,
    BoardProgressUpdateCreate,
    BoardReactionSummary,
    BoardReactionToggle,
    BoardReportCreate,
    BoardTeamSpaceResponse,
    BoardTeamSpaceUpdate,
    BoardUpdateResponse,
    ReportResponse,
)
from app.services import idea_board_service

router = APIRouter(prefix="/ideas", tags=["idea_board"])


@router.get("", response_model=list[BoardIdeaListItem], status_code=status.HTTP_200_OK)
def list_ideas(
    stage: str | None = Query(None, description="Filter by stage: concept, prototyping, mvp, scaling"),
    tag: str | None = Query(None, description="Filter by tag"),
    search: str | None = Query(None, description="Search by title, problem, or nickname"),
    featured_only: bool = Query(False, description="Filter only featured ideas"),
    status_filter: str | None = Query(None, alias="status", description="Filter by status: open, closed, archived, hidden"),
    college_id: int | None = Query(None, description="Head admin explicit college filter"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[BoardIdeaListItem]:
    return idea_board_service.list_ideas(
        db=db,
        user=current_user,
        stage=stage,
        tag=tag,
        search=search,
        featured_only=featured_only,
        status_filter=status_filter,
        college_id=college_id,
    )


@router.post("", response_model=BoardIdeaListItem, status_code=status.HTTP_201_CREATED)
def create_idea(
    payload: BoardIdeaCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BoardIdeaListItem:
    return idea_board_service.create_idea(db=db, user=current_user, payload=payload)


@router.get("/{idea_id}", response_model=BoardIdeaDetailResponse, status_code=status.HTTP_200_OK)
def get_idea_detail(
    idea_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BoardIdeaDetailResponse:
    return idea_board_service.get_idea_detail(db=db, user=current_user, idea_id=idea_id)


@router.patch("/{idea_id}", response_model=BoardIdeaListItem, status_code=status.HTTP_200_OK)
def update_idea(
    idea_id: int,
    payload: BoardIdeaUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BoardIdeaListItem:
    return idea_board_service.update_idea(db=db, user=current_user, idea_id=idea_id, payload=payload)


@router.post("/{idea_id}/react", response_model=BoardReactionSummary, status_code=status.HTTP_200_OK)
def toggle_reaction(
    idea_id: int,
    payload: BoardReactionToggle,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BoardReactionSummary:
    return idea_board_service.toggle_reaction(
        db=db,
        user=current_user,
        idea_id=idea_id,
        reaction_type=payload.type,
    )


@router.post("/{idea_id}/comments", response_model=BoardCommentResponse, status_code=status.HTTP_201_CREATED)
def create_comment(
    idea_id: int,
    payload: BoardCommentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BoardCommentResponse:
    return idea_board_service.create_comment(
        db=db,
        user=current_user,
        idea_id=idea_id,
        payload=payload,
    )


@router.post("/{idea_id}/join-requests", response_model=BoardJoinRequestResponse, status_code=status.HTTP_201_CREATED)
def create_join_request(
    idea_id: int,
    payload: BoardJoinRequestCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BoardJoinRequestResponse:
    return idea_board_service.create_join_request(
        db=db,
        user=current_user,
        idea_id=idea_id,
        payload=payload,
    )


@router.post(
    "/{idea_id}/join-requests/{request_id}/review",
    response_model=BoardJoinRequestResponse,
    status_code=status.HTTP_200_OK,
)
def review_join_request(
    idea_id: int,
    request_id: int,
    payload: BoardJoinRequestReview,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BoardJoinRequestResponse:
    return idea_board_service.review_join_request(
        db=db,
        user=current_user,
        idea_id=idea_id,
        request_id=request_id,
        action=payload.status,
    )


@router.get("/{idea_id}/team-space", response_model=BoardTeamSpaceResponse, status_code=status.HTTP_200_OK)
def get_team_space(
    idea_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BoardTeamSpaceResponse:
    return idea_board_service.get_team_space(db=db, user=current_user, idea_id=idea_id)


@router.put("/{idea_id}/team-space", response_model=BoardTeamSpaceResponse, status_code=status.HTTP_200_OK)
def update_team_space(
    idea_id: int,
    payload: BoardTeamSpaceUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BoardTeamSpaceResponse:
    return idea_board_service.update_team_space(
        db=db,
        user=current_user,
        idea_id=idea_id,
        payload=payload,
    )


@router.post("/{idea_id}/updates", response_model=BoardUpdateResponse, status_code=status.HTTP_201_CREATED)
def create_progress_update(
    idea_id: int,
    payload: BoardProgressUpdateCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BoardUpdateResponse:
    return idea_board_service.create_progress_update(
        db=db,
        user=current_user,
        idea_id=idea_id,
        payload=payload,
    )


@router.post("/{idea_id}/report", response_model=ReportResponse, status_code=status.HTTP_201_CREATED)
def submit_report(
    idea_id: int,
    payload: BoardReportCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ReportResponse:
    # Ensure payload.target_id aligns if reporting the idea itself
    return idea_board_service.submit_report(
        db=db,
        user=current_user,
        payload=payload,
    )
