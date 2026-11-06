from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.portfolio import PortfolioResponse
from app.services import portfolio_service

router = APIRouter(prefix="/plans", tags=["portfolio"])


@router.get(
    "/{plan_id}/portfolio",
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
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
