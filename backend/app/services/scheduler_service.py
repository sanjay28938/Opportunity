from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.cohort import CohortCheckpoint
from app.models.user import User
from app.services.notification_service import notify_users
from app.services.audit_service import log_event


def run_checkpoint_scheduler(db: Session) -> dict[str, int]:
    """
    Idempotent checkpoint evaluation engine.
    - Automatically opens scheduled checkpoints when scheduled_date <= now.
    - Idempotent: Can be executed repeatedly, safely restarted, and catches up on any missed checkpoints.
    """
    now = datetime.now(timezone.utc)

    # 1. Open scheduled checkpoints whose time has arrived
    candidates = list(
        db.execute(
            select(CohortCheckpoint).where(
                CohortCheckpoint.status == "scheduled",
                CohortCheckpoint.scheduled_date <= now,
            )
        ).scalars().all()
    )

    opened_count = 0
    for cp in candidates:
        cp.status = "open"
        cp.opened_at = now
        opened_count += 1

        # Notify enrolled students
        students = list(
            db.execute(
                select(User).where(User.college_id == cp.college_id, User.role == "student")
            ).scalars().all()
        )
        student_ids = [s.id for s in students]
        notify_users(
            db=db,
            user_ids=student_ids,
            college_id=cp.college_id,
            title=f"Checkpoint #{cp.checkpoint_index} is Now Open!",
            message=f"Official milestone Checkpoint #{cp.checkpoint_index} is now open for evaluation. Please visit your dashboard to begin.",
            type="checkpoint_opened",
            link="/dashboard",
        )

        log_event(
            db=db,
            action="checkpoint_auto_opened",
            actor_role="system",
            target_college_id=cp.college_id,
            details={
                "checkpoint_id": cp.id,
                "checkpoint_index": cp.checkpoint_index,
                "scheduled_date": str(cp.scheduled_date),
            },
        )

    if opened_count > 0:
        db.commit()

    return {"opened": opened_count}
