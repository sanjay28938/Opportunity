from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.domain import DomainResponse, SkillResponse
from app.services import domain_service

router = APIRouter(prefix="/domains", tags=["domains"])


@router.get(
    "",
    response_model=list[DomainResponse],
    status_code=status.HTTP_200_OK,
    summary="List all technical career domains with core skills",
)
def list_domains(db: Session = Depends(get_db)) -> list[DomainResponse]:
    domains = domain_service.list_domains(db)
    return [
        DomainResponse(
            id=d.id,
            name=d.name,
            description=d.description,
            skills=[
                SkillResponse(id=s.id, name=s.name, is_core=s.is_core)
                for s in d.skills
            ],
            created_at=d.created_at,
        )
        for d in domains
    ]


@router.get(
    "/{domain_id}",
    response_model=DomainResponse,
    status_code=status.HTTP_200_OK,
    summary="Get details of a specific technical domain",
)
def get_domain(domain_id: int, db: Session = Depends(get_db)) -> DomainResponse:
    domain = domain_service.get_domain_by_id(db, domain_id)
    if not domain:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Domain not found.",
        )
    return DomainResponse(
        id=domain.id,
        name=domain.name,
        description=domain.description,
        skills=[
            SkillResponse(id=s.id, name=s.name, is_core=s.is_core)
            for s in domain.skills
        ],
        created_at=domain.created_at,
    )
