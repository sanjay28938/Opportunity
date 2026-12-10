from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.domain import DomainResponse, SkillResponse
from app.services import domain_service
from app.services.domain_registry import (
    get_domain_registry_entry,
    get_domain_registry_entry_by_name,
    list_all_registry_domains,
)

router = APIRouter(prefix="/domains", tags=["domains"])


@router.get(
    "/registry/all",
    response_model=list[DomainResponse],
    status_code=status.HTTP_200_OK,
    summary="List all career domains including active, authoring, and proposed tracks",
)
def list_registry_domains() -> list[DomainResponse]:
    """Returns the complete career domain catalog across active and future tracks."""
    registry_entries = list_all_registry_domains()
    return [
        DomainResponse(
            id=entry.id,
            name=entry.name,
            description=entry.description,
            skills=[
                SkillResponse(id=idx + 1, name=comp, is_core=True)
                for idx, comp in enumerate(entry.suggested_competencies)
            ],
            status=entry.status.value,
            category=entry.category,
            is_enrollable=entry.is_enrollable,
            curriculum_ready=entry.curriculum_ready,
            suggested_competencies=entry.suggested_competencies,
            created_at=None,
        )
        for entry in registry_entries
    ]


@router.get(
    "",
    response_model=list[DomainResponse],
    status_code=status.HTTP_200_OK,
    summary="List all technical career domains with core skills",
)
def list_domains(db: Session = Depends(get_db)) -> list[DomainResponse]:
    domains = domain_service.list_domains(db)
    results: list[DomainResponse] = []
    for d in domains:
        entry = get_domain_registry_entry(d.id) or get_domain_registry_entry_by_name(d.name)
        status_val = entry.status.value if entry else ("AUTHORING_ONLY" if "forward deployed" in d.name.lower() else "ACTIVE")
        category_val = entry.category if entry else "software_engineering"
        enrollable = entry.is_enrollable if entry else (status_val == "ACTIVE")
        curriculum_ok = entry.curriculum_ready if entry else (status_val == "ACTIVE")
        competencies = entry.suggested_competencies if entry else [s.name for s in d.skills]

        results.append(
            DomainResponse(
                id=d.id,
                name=d.name,
                description=d.description,
                skills=[
                    SkillResponse(id=s.id, name=s.name, is_core=s.is_core)
                    for s in d.skills
                ],
                status=status_val,
                category=category_val,
                is_enrollable=enrollable,
                curriculum_ready=curriculum_ok,
                suggested_competencies=competencies,
                created_at=d.created_at,
            )
        )
    return results


@router.get(
    "/{domain_id}",
    response_model=DomainResponse,
    status_code=status.HTTP_200_OK,
    summary="Get details of a specific technical domain",
)
def get_domain(domain_id: int, db: Session = Depends(get_db)) -> DomainResponse:
    domain = domain_service.get_domain_by_id(db, domain_id)
    if not domain:
        # Check if it exists in the future registry
        entry = get_domain_registry_entry(domain_id)
        if entry:
            return DomainResponse(
                id=entry.id,
                name=entry.name,
                description=entry.description,
                skills=[
                    SkillResponse(id=idx + 1, name=comp, is_core=True)
                    for idx, comp in enumerate(entry.suggested_competencies)
                ],
                status=entry.status.value,
                category=entry.category,
                is_enrollable=entry.is_enrollable,
                curriculum_ready=entry.curriculum_ready,
                suggested_competencies=entry.suggested_competencies,
                created_at=None,
            )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Domain not found.",
        )

    entry = get_domain_registry_entry(domain.id) or get_domain_registry_entry_by_name(domain.name)
    status_val = entry.status.value if entry else ("AUTHORING_ONLY" if "forward deployed" in domain.name.lower() else "ACTIVE")
    category_val = entry.category if entry else "software_engineering"
    enrollable = entry.is_enrollable if entry else (status_val == "ACTIVE")
    curriculum_ok = entry.curriculum_ready if entry else (status_val == "ACTIVE")
    competencies = entry.suggested_competencies if entry else [s.name for s in domain.skills]

    return DomainResponse(
        id=domain.id,
        name=domain.name,
        description=domain.description,
        skills=[
            SkillResponse(id=s.id, name=s.name, is_core=s.is_core)
            for s in domain.skills
        ],
        status=status_val,
        category=category_val,
        is_enrollable=enrollable,
        curriculum_ready=curriculum_ok,
        suggested_competencies=competencies,
        created_at=domain.created_at,
    )

