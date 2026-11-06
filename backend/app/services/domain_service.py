from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.domain import Domain, Skill


def list_domains(db: Session) -> list[Domain]:
    """Returns all available technical career domains with their core skill requirements."""
    stmt = (
        select(Domain)
        .options(selectinload(Domain.skills))
        .order_by(Domain.name.asc())
    )
    return list(db.execute(stmt).scalars().all())


def get_domain_by_id(db: Session, domain_id: int) -> Domain | None:
    """Finds a specific domain by primary key."""
    stmt = (
        select(Domain)
        .options(selectinload(Domain.skills))
        .where(Domain.id == domain_id)
    )
    return db.execute(stmt).scalar_one_or_none()


def get_domain_by_name(db: Session, name: str) -> Domain | None:
    """Finds a specific domain by exact or normalized name."""
    stmt = (
        select(Domain)
        .options(selectinload(Domain.skills))
        .where(func.lower(Domain.name) == name.strip().lower())
    )
    return db.execute(stmt).scalar_one_or_none()
