import logging
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.models.subscription import SubscriptionTier, CollegeLicensePackage
from app.schemas.subscription import (
    SubscriptionTierResponse,
    UserSubscriptionStatusResponse,
    AssignSubscriptionRequest,
    CollegePackageCreate,
    CollegePackageResponse,
    ClaimSeatRequest,
)
from app.services.error_utils import safe_http_exception
from app.services.subscription_service import SubscriptionService

logger = logging.getLogger("opportunity.subscriptions")
router = APIRouter(prefix="/api/subscriptions", tags=["subscriptions-and-licenses"])


@router.get(
    "/tiers",
    response_model=list[SubscriptionTierResponse],
    summary="List all available subscription and licensing tiers",
)
def get_tiers(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[SubscriptionTierResponse]:
    SubscriptionService.seed_default_tiers(db)
    tiers = db.execute(select(SubscriptionTier).order_by(SubscriptionTier.id.asc())).scalars().all()
    return [SubscriptionTierResponse.model_validate(t) for t in tiers]


@router.get(
    "/my-status",
    response_model=UserSubscriptionStatusResponse,
    summary="Get subscription and domain entitlement status for current user",
)
def get_my_subscription_status(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> UserSubscriptionStatusResponse:
    return SubscriptionService.get_user_subscription_status(db=db, user_id=current_user.id)


@router.post(
    "/assign",
    response_model=UserSubscriptionStatusResponse,
    summary="Assign or upgrade a subscription tier (Admin only)",
)
def assign_subscription(
    payload: AssignSubscriptionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> UserSubscriptionStatusResponse:
    if current_user.role != "head_admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators can directly assign subscriptions.",
        )
    try:
        SubscriptionService.assign_subscription(
            db=db,
            user_id=payload.user_id,
            tier_code=payload.tier_code,
            duration_days=payload.duration_days,
        )
        return SubscriptionService.get_user_subscription_status(db=db, user_id=payload.user_id)
    except ValueError as e:
        raise safe_http_exception(
            status.HTTP_400_BAD_REQUEST,
            "Invalid subscription or license package request.",
            e,
            logger=logger,
            context="subscriptions",
        ) from e


@router.post(
    "/college-packages",
    response_model=CollegePackageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create or renew an institutional college license package",
)
def create_college_package(
    payload: CollegePackageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> CollegePackageResponse:
    if current_user.role != "head_admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators can create institutional license packages.",
        )
    try:
        return SubscriptionService.create_college_package(db=db, payload=payload)
    except ValueError as e:
        raise safe_http_exception(
            status.HTTP_400_BAD_REQUEST,
            "Invalid subscription or license package request.",
            e,
            logger=logger,
            context="subscriptions",
        ) from e


@router.post(
    "/claim-college-seat",
    response_model=UserSubscriptionStatusResponse,
    summary="Claim an institutional student seat using a college package code",
)
def claim_college_seat(
    payload: ClaimSeatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> UserSubscriptionStatusResponse:
    try:
        return SubscriptionService.claim_college_seat(
            db=db,
            user_id=current_user.id,
            package_code=payload.package_code,
        )
    except ValueError as e:
        raise safe_http_exception(
            status.HTTP_400_BAD_REQUEST,
            "Invalid subscription or license package request.",
            e,
            logger=logger,
            context="subscriptions",
        ) from e
