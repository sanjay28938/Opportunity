import logging
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.community import (
    CommunityProblemCreate,
    CommunityProblemDetailResponse,
    CommunityProblemResponse,
    ProblemSolutionCreate,
    ProblemSolutionResponse,
)
from app.services import community_service
from app.services.error_utils import safe_http_exception

logger = logging.getLogger("opportunity.community")
router = APIRouter(prefix="/community", tags=["community"])


@router.get(
    "/problems",
    response_model=list[CommunityProblemResponse],
    status_code=status.HTTP_200_OK,
    summary="List technical problems & questions posted by students/faculty in the user's college",
)
def list_campus_problems(
    domain: str | None = Query(default=None, description="Optional domain filter"),
    status_filter: str | None = Query(default=None, alias="status", description="Filter by status: open/resolved"),
    college_id: int | None = Query(default=None, description="Head admin explicit college filter"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[CommunityProblemResponse]:
    try:
        return community_service.list_problems(
            db=db,
            user=current_user,
            domain=domain,
            status_filter=status_filter,
            college_id=college_id,
        )
    except ValueError as e:
        raise safe_http_exception(
            status.HTTP_400_BAD_REQUEST,
            "Invalid community problem request.",
            e,
            logger=logger,
            context="community",
        ) from e


@router.post(
    "/problems",
    response_model=CommunityProblemResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Post a new technical problem, error log, or concept query to the student's college hub",
)
def post_campus_problem(
    payload: CommunityProblemCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CommunityProblemResponse:
    try:
        return community_service.create_problem(db=db, user=current_user, payload=payload)
    except ValueError as e:
        raise safe_http_exception(
            status.HTTP_400_BAD_REQUEST,
            "Invalid community problem request.",
            e,
            logger=logger,
            context="community",
        ) from e


@router.get(
    "/problems/{problem_id}",
    response_model=CommunityProblemDetailResponse,
    status_code=status.HTTP_200_OK,
    summary="Get problem details, code snippets, and all submitted peer/faculty solutions",
)
def get_campus_problem_detail(
    problem_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CommunityProblemDetailResponse:
    try:
        return community_service.get_problem(db=db, user=current_user, problem_id=problem_id)
    except ValueError as e:
        raise safe_http_exception(
            status.HTTP_404_NOT_FOUND,
            "Community problem not found.",
            e,
            logger=logger,
            context="community.get_problem",
        ) from e


@router.post(
    "/problems/{problem_id}/solutions",
    response_model=ProblemSolutionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Post a solution, explanation, or code fix to an existing campus problem",
)
def post_problem_solution(
    problem_id: int,
    payload: ProblemSolutionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProblemSolutionResponse:
    try:
        return community_service.create_solution(
            db=db,
            user=current_user,
            problem_id=problem_id,
            payload=payload,
        )
    except ValueError as e:
        raise safe_http_exception(
            status.HTTP_400_BAD_REQUEST,
            "Invalid community problem request.",
            e,
            logger=logger,
            context="community",
        ) from e


@router.post(
    "/solutions/{solution_id}/accept",
    response_model=ProblemSolutionResponse,
    status_code=status.HTTP_200_OK,
    summary="Mark a solution as accepted/verified (Author or College Admin only)",
)
def accept_problem_solution(
    solution_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProblemSolutionResponse:
    try:
        return community_service.accept_solution(
            db=db,
            user=current_user,
            solution_id=solution_id,
        )
    except ValueError as e:
        raise safe_http_exception(
            status.HTTP_403_FORBIDDEN,
            "Not authorized to accept this solution.",
            e,
            logger=logger,
            context="community.accept_solution",
        ) from e
