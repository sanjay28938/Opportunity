import logging
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.schemas.college_intelligence import (
    CohortHealthSummaryResponse,
    ConceptBottlenecksResponse,
    AtRiskStudentsResponse,
    PlacementReadinessResponse,
)
from app.services.academic_intelligence_service import AcademicIntelligenceService
from app.services.error_utils import safe_http_exception

logger = logging.getLogger("opportunity.college_intelligence")
router = APIRouter(prefix="/api/college-intelligence", tags=["academic-intelligence"])


def _verify_college_access(current_user: User, college_id: int) -> None:
    if current_user.role == "head_admin":
        return
    if current_user.role == "college_admin" and current_user.college_id == college_id:
        return
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Unauthorized to access academic intelligence for this college.",
    )


@router.get(
    "/{college_id}/health",
    response_model=CohortHealthSummaryResponse,
    summary="Get cohort health and progress velocity summary",
)
def get_cohort_health(
    college_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> CohortHealthSummaryResponse:
    _verify_college_access(current_user, college_id)
    try:
        return AcademicIntelligenceService.get_cohort_health_summary(db=db, college_id=college_id)
    except ValueError as e:
        raise safe_http_exception(
            status.HTTP_404_NOT_FOUND,
            "College cohort summary not found.",
            e,
            logger=logger,
            context="college_intelligence.get_cohort_health",
        ) from e


@router.get(
    "/{college_id}/bottlenecks",
    response_model=ConceptBottlenecksResponse,
    summary="Get curriculum weak spots and concept bottlenecks",
)
def get_concept_bottlenecks(
    college_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ConceptBottlenecksResponse:
    _verify_college_access(current_user, college_id)
    return AcademicIntelligenceService.get_concept_bottlenecks(db=db, college_id=college_id)


@router.get(
    "/{college_id}/at-risk",
    response_model=AtRiskStudentsResponse,
    summary="Get at-risk students with pedagogical intervention recommendations",
)
def get_at_risk_students(
    college_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> AtRiskStudentsResponse:
    _verify_college_access(current_user, college_id)
    return AcademicIntelligenceService.get_at_risk_students(db=db, college_id=college_id)


@router.get(
    "/{college_id}/placement-readiness",
    response_model=PlacementReadinessResponse,
    summary="Get student placement readiness scoring and candidate leaderboard",
)
def get_placement_readiness(
    college_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> PlacementReadinessResponse:
    _verify_college_access(current_user, college_id)
    return AcademicIntelligenceService.get_placement_readiness(db=db, college_id=college_id)
