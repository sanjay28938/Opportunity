import logging
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, or_
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.models.badge import Badge, UserBadge
from app.schemas.badge import (
    BadgeResponse,
    UserBadgeResponse,
    AwardAdminBadgeRequest,
    StudentCompetencyProfileResponse,
)
from app.services.badge_service import BadgeService
from app.services.error_utils import safe_http_exception

logger = logging.getLogger("opportunity.badges")
router = APIRouter(prefix="/api/badges", tags=["badges-and-recognition"])


@router.get(
    "/catalog",
    response_model=list[BadgeResponse],
    summary="Get complete catalog of platform recognition badges",
)
def get_badge_catalog(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[BadgeResponse]:
    BadgeService.seed_default_badges(db)
    badges = db.execute(select(Badge).order_by(Badge.id.asc())).scalars().all()
    return [BadgeResponse.model_validate(b) for b in badges]


@router.get(
    "/my-badges",
    response_model=list[UserBadgeResponse],
    summary="Get recognition badges earned by the current user",
)
def get_my_badges(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[UserBadgeResponse]:
    BadgeService.evaluate_and_award_badges(db, current_user.id)
    user_badges = db.execute(
        select(UserBadge)
        .where(UserBadge.user_id == current_user.id)
        .order_by(UserBadge.awarded_at.desc())
    ).scalars().all()

    return [
        UserBadgeResponse(
            id=ub.id,
            badge=BadgeResponse.model_validate(ub.badge),
            awarded_at=ub.awarded_at,
            award_reason=ub.award_reason,
            extra_metadata=ub.extra_metadata or {},
        )
        for ub in user_badges
    ]


@router.post(
    "/award-admin",
    response_model=UserBadgeResponse,
    summary="Confer Head Admin fellowship honor to a student",
)
def award_admin_badge(
    payload: AwardAdminBadgeRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> UserBadgeResponse:
    if current_user.role != "head_admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators can confer Head Admin honors.",
        )

    try:
        ub = BadgeService.award_admin_badge(
            db=db,
            user_id=payload.user_id,
            badge_slug=payload.badge_slug,
            admin_user_id=current_user.id,
            reason=payload.reason,
        )
        return UserBadgeResponse(
            id=ub.id,
            badge=BadgeResponse.model_validate(ub.badge),
            awarded_at=ub.awarded_at,
            award_reason=ub.award_reason,
            extra_metadata=ub.extra_metadata or {},
        )
    except ValueError as e:
        raise safe_http_exception(
            status.HTTP_400_BAD_REQUEST,
            "Invalid badge assignment request.",
            e,
            logger=logger,
            context="badges.award_admin_badge",
        ) from e


@router.get(
    "/competency-profile",
    response_model=StudentCompetencyProfileResponse,
    summary="Get multidimensional competency profile for current user",
)
def get_my_competency_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> StudentCompetencyProfileResponse:
    return BadgeService.get_student_competency_profile(db=db, user_id=current_user.id)


@router.get(
    "/competency-profile/{user_id}",
    response_model=StudentCompetencyProfileResponse,
    summary="Get verified competency profile for an authorized student",
)
def get_student_competency_profile(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> StudentCompetencyProfileResponse:
    target_user = db.execute(select(User).where(User.id == user_id)).scalar_one_or_none()
    if not target_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found.")

    if current_user.role == "head_admin" or current_user.id == user_id:
        pass
    elif current_user.role == "college_admin":
        if not current_user.college_id or target_user.college_id != current_user.college_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="College Administrators may only access competency profiles within their own institution.",
            )
    elif current_user.role == "hr":
        from app.models.company import Company, RecruitmentShortlist, ShortlistCandidate
        hr_company = db.execute(
            select(Company).where(Company.created_by_user_id == current_user.id)
        ).scalar_one_or_none()
        ownership_cond = (
            or_(
                RecruitmentShortlist.submitted_by_hr_id == current_user.id,
                RecruitmentShortlist.company_id == hr_company.id,
            )
            if hr_company
            else (RecruitmentShortlist.submitted_by_hr_id == current_user.id)
        )
        shortlisted = db.execute(
            select(ShortlistCandidate)
            .join(RecruitmentShortlist, ShortlistCandidate.shortlist_id == RecruitmentShortlist.id)
            .where(
                ShortlistCandidate.student_id == user_id,
                ShortlistCandidate.status == "approved",
                RecruitmentShortlist.status == "approved",
                ownership_cond,
            )
        ).scalars().first()
        if not shortlisted:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to view competency profile outside an approved shortlist.",
            )
    else:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access another user's competency profile.",
        )

    try:
        return BadgeService.get_student_competency_profile(db=db, user_id=user_id)
    except ValueError as e:
        raise safe_http_exception(
            status.HTTP_404_NOT_FOUND,
            "Competency profile not found.",
            e,
            logger=logger,
            context="badges.get_student_competency_profile",
        ) from e
