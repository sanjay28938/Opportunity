from typing import Any
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog
from app.models.user import User


def log_event(
    db: Session,
    action: str,
    actor_user: User | None = None,
    actor_email: str | None = None,
    actor_role: str | None = None,
    target_user_id: int | None = None,
    target_college_id: int | None = None,
    details: dict[str, Any] | None = None,
) -> AuditLog:
    """Records an administrative audit event with actor, target, action, and JSON details."""
    final_email = actor_user.email if actor_user else actor_email
    final_role = actor_user.role if actor_user else (actor_role or "system")
    actor_id = actor_user.id if actor_user else None

    entry = AuditLog(
        actor_user_id=actor_id,
        actor_email=final_email,
        actor_role=final_role,
        action=action,
        target_user_id=target_user_id,
        target_college_id=target_college_id,
        details_json=details or {},
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


def list_audit_logs(
    db: Session,
    page: int = 1,
    page_size: int = 20,
    action: str | None = None,
    college_id: int | None = None,
    search: str | None = None,
) -> tuple[list[AuditLog], int]:
    """Lists audit logs with optional filtering by action, college, and search query."""
    page = max(1, page)
    page_size = max(1, min(page_size, 100))

    query = select(AuditLog)

    if action and action.strip() and action.strip().lower() != "all":
        query = query.where(AuditLog.action == action.strip())

    if college_id:
        query = query.where(AuditLog.target_college_id == college_id)

    if search and search.strip():
        term = f"%{search.strip()}%"
        query = query.where(
            (AuditLog.actor_email.ilike(term))
            | (AuditLog.action.ilike(term))
        )

    # Get total count
    count_stmt = select(func.count()).select_from(query.subquery())
    total_count = db.execute(count_stmt).scalar() or 0

    # Paginate descending by timestamp
    stmt = (
        query.order_by(desc(AuditLog.created_at))
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    records = list(db.execute(stmt).scalars().all())

    return records, total_count
