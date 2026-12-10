from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.schemas.profile import (
    ProfileUpsertRequest,
    ProfileResponse,
    ChangeDomainRequest,
    OnboardingStatusResponse,
)
from app.services import profile_service

router = APIRouter(prefix="/profile", tags=["profile"])


@router.get(
    "",
    response_model=ProfileResponse,
    status_code=status.HTTP_200_OK,
    summary="Get current user's profile",
)
def get_current_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProfileResponse:
    profile = profile_service.get_profile_by_user_id(db, current_user.id)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found. Please complete profile onboarding.",
        )
    return ProfileResponse(**profile_service.serialize_profile_with_context(db, profile))


@router.get(
    "/onboarding-status",
    response_model=OnboardingStatusResponse,
    status_code=status.HTTP_200_OK,
    summary="Get current student's onboarding completion status",
)
def get_onboarding_status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OnboardingStatusResponse:
    status_data = profile_service.get_onboarding_status(db, current_user.id)
    return OnboardingStatusResponse(**status_data)


@router.put(
    "",
    response_model=ProfileResponse,
    status_code=status.HTTP_200_OK,
    summary="Create or update current user's profile",
)
def upsert_current_profile(
    payload: ProfileUpsertRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProfileResponse:
    profile = profile_service.upsert_profile(db, current_user.id, payload)
    return ProfileResponse(**profile_service.serialize_profile_with_context(db, profile))


@router.post(
    "/change-domain",
    response_model=ProfileResponse,
    status_code=status.HTTP_200_OK,
    summary="Change career domain track for the current student",
)
def change_domain(
    payload: ChangeDomainRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProfileResponse:
    profile = profile_service.change_student_domain(
        db=db,
        user_id=current_user.id,
        new_domain_id=payload.domain_id,
    )
    return ProfileResponse(**profile_service.serialize_profile_with_context(db, profile))
