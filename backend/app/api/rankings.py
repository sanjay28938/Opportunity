from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, require_college_admin, require_head_admin
from app.models.user import User
from app.schemas.admission import CrossCollegeRankingsResponse, StudentRankingsResponse
from app.services import ranking_service

router = APIRouter(tags=["performance_rankings"])


@router.get(
    "/college-admin/rankings",
    response_model=StudentRankingsResponse,
    status_code=status.HTTP_200_OK,
    summary="[College Admin] View CUI-based student performance rankings strictly scoped to own college",
)
def get_college_admin_rankings(
    domain_id: int | None = Query(None, ge=1, description="Filter by domain ID (omit for all domains)"),
    college_id: int | None = Query(None, ge=1, description="Optional check; cross-college IDs are forbidden"),
    search: str | None = Query(None, description="Search by student name or university registration number"),
    current_user: User = Depends(require_college_admin),
    db: Session = Depends(get_db),
) -> StudentRankingsResponse:
    data = ranking_service.get_college_student_rankings(
        db,
        actor_user=current_user,
        requested_college_id=college_id,
        domain_id=domain_id,
        search=search,
    )
    return StudentRankingsResponse(**data)


@router.get(
    "/admin/rankings",
    response_model=CrossCollegeRankingsResponse,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Compare college and student CUI performance across colleges and domains",
)
def get_head_admin_rankings(
    college_id: int | None = Query(None, ge=1, description="Optional college ID filter"),
    domain_id: int | None = Query(None, ge=1, description="Optional domain ID filter"),
    search: str | None = Query(None, description="Search by student name or university registration number"),
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> CrossCollegeRankingsResponse:
    data = ranking_service.get_head_admin_rankings(
        db,
        actor_user=current_user,
        college_id=college_id,
        domain_id=domain_id,
        search=search,
    )
    return CrossCollegeRankingsResponse(**data)
