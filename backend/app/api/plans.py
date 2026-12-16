import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.ai.base import AIServiceError, AIValidationError
from app.api.deps import get_db, get_current_user, check_plan_generation_rate_limit
from app.config import settings
from app.models.user import User
from app.schemas.plan import (
    PlanResponse,
    PlanSummaryResponse,
    PlanStepResponse,
)
from app.schemas.hint import HintRequest, HintResponse, PracticeAttemptResponse
from app.schemas.portfolio import PortfolioResponse
from app.services import profile_service, plan_service, hint_service, portfolio_service
from app.services.error_utils import safe_http_exception

logger = logging.getLogger("opportunity.api.plans")

router = APIRouter(tags=["plans"])


@router.post(
    "/plans/generate",
    response_model=PlanResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Generate a comprehensive AI career plan using student profile",
)
def generate_user_plan(
    current_user: User = Depends(check_plan_generation_rate_limit),
    db: Session = Depends(get_db),
) -> PlanResponse:
    # 1. Verify student profile exists and onboarding is complete
    profile = profile_service.get_profile_by_user_id(db, current_user.id)
    if not profile or not profile.onboarding_completed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please complete your student profile onboarding before generating a career plan.",
        )

    if current_user.role == "student" and profile.domain_id:
        from app.services import admission_service

        ok, reason = admission_service.is_domain_enabled_for_college(
            db, current_user.college_id, profile.domain_id
        )
        if not ok:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=reason or "Your selected learning domain is disabled for your college.",
            )

    # 2. Execute plan generation pipeline and persist
    try:
        plan = plan_service.generate_and_save_plan(
            db=db,
            user=current_user,
            profile=profile,
        )
        plan.next_checkpoint = plan_service.get_next_checkpoint(plan)
        return plan
    except (AIServiceError, AIValidationError) as exc:
        logger.error("Plan generation error: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Our AI is busy, please try again in a minute.",
        )


@router.get(
    "/plans",
    response_model=list[PlanSummaryResponse],
    status_code=status.HTTP_200_OK,
    summary="List all generated plans for the current student",
)
def list_user_plans(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[PlanSummaryResponse]:
    plans = plan_service.get_user_plans(db, current_user.id)
    return [
        PlanSummaryResponse(
            id=p.id,
            user_id=p.user_id,
            target_role=p.target_role,
            duration_months=getattr(p, "duration_months", 3),
            roadmap_pattern=getattr(p, "roadmap_pattern", "pattern_2"),
            starting_level=getattr(p, "starting_level", "beginner"),
            next_checkpoint=plan_service.get_next_checkpoint(p),
            prompt_version=p.prompt_version,
            source=getattr(p, "source", "ai"),
            created_at=p.created_at,
            total_steps=len(p.steps),
            completed_steps=sum(1 for s in p.steps if s.is_done),
        )
        for p in plans
    ]


@router.get(
    "/plans/quota",
    status_code=status.HTTP_200_OK,
    summary="Get remaining plan generation attempts for today",
)
def get_plan_generation_quota(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, int]:
    used = plan_service.count_today_plans_for_user(db, current_user.id)
    limit = settings.MAX_PLANS_PER_USER_PER_DAY
    return {
        "used_today": used,
        "max_per_day": limit,
        "remaining": max(0, limit - used),
    }


@router.get(
    "/plans/{plan_id}",
    response_model=PlanResponse,
    status_code=status.HTTP_200_OK,
    summary="Get full details of a specific plan with steps",
)
def get_user_plan_by_id(
    plan_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PlanResponse:
    plan = plan_service.get_plan_by_id(db, plan_id, current_user.id)
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Plan not found.",
        )
    plan.next_checkpoint = plan_service.get_next_checkpoint(plan)
    return plan


@router.patch(
    "/plan-steps/{step_id}",
    response_model=PlanStepResponse,
    status_code=status.HTTP_200_OK,
    summary="Toggle completion status of a roadmap step",
)
def toggle_step_completion(
    step_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PlanStepResponse:
    step = plan_service.toggle_plan_step(db, step_id, current_user.id)
    if not step:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Plan step not found.",
        )
    return step


@router.post(
    "/plan-steps/{step_id}/hint",
    response_model=HintResponse,
    status_code=status.HTTP_200_OK,
    summary="Unlock progressive hint for a practice problem",
)
def request_step_hint(
    step_id: int,
    payload: HintRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> HintResponse:
    return hint_service.request_hint_for_step(
        db=db,
        user_id=current_user.id,
        step_id=step_id,
        payload=payload,
    )


@router.get(
    "/plan-steps/{step_id}/hints",
    response_model=list[PracticeAttemptResponse],
    status_code=status.HTTP_200_OK,
    summary="Get all unlocked hints for a plan step",
)
def get_step_hints(
    step_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[PracticeAttemptResponse]:
    return hint_service.get_step_hints(
        db=db,
        user_id=current_user.id,
        step_id=step_id,
    )


@router.get(
    "/plans/{plan_id}/portfolio",
    response_model=PortfolioResponse,
    status_code=status.HTTP_200_OK,
    summary="Generate GitHub-ready READMEs, ATS resume bullet points, and categorized skill matrix for a plan",
)
def get_plan_portfolio(
    plan_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PortfolioResponse:
    try:
        return portfolio_service.get_plan_portfolio(
            db=db,
            plan_id=plan_id,
            user_id=current_user.id,
        )
    except ValueError as e:
        raise safe_http_exception(
            status.HTTP_404_NOT_FOUND,
            "Study plan not found.",
            e,
            logger=logger,
            context="plans.get_plan_portfolio",
        ) from e

