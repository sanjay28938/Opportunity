from datetime import datetime, timezone
from sqlalchemy import select, update, desc, func
from sqlalchemy.orm import Session
from app.models.notification import Notification


def create_notification(
    db: Session,
    user_id: int,
    title: str,
    message: str,
    type: str,
    college_id: int | None = None,
    link: str | None = None,
) -> Notification:
    notif = Notification(
        user_id=user_id,
        college_id=college_id,
        title=title,
        message=message,
        type=type,
        link=link,
        is_read=False,
    )
    db.add(notif)
    db.commit()
    db.refresh(notif)
    return notif


def notify_users(
    db: Session,
    user_ids: list[int],
    title: str,
    message: str,
    type: str,
    college_id: int | None = None,
    link: str | None = None,
) -> int:
    if not user_ids:
        return 0
    notifs = [
        Notification(
            user_id=uid,
            college_id=college_id,
            title=title,
            message=message,
            type=type,
            link=link,
            is_read=False,
        )
        for uid in user_ids
    ]
    db.add_all(notifs)
    db.commit()
    return len(notifs)


def get_user_notifications(
    db: Session,
    user_id: int,
    unread_only: bool = False,
    limit: int = 50,
) -> tuple[list[Notification], int]:
    stmt = select(Notification).where(Notification.user_id == user_id)
    if unread_only:
        stmt = stmt.where(Notification.is_read.is_(False))
    stmt = stmt.order_by(desc(Notification.created_at)).limit(limit)
    items = list(db.execute(stmt).scalars().all())

    unread_count = db.execute(
        select(func.count(Notification.id)).where(
            Notification.user_id == user_id,
            Notification.is_read.is_(False),
        )
    ).scalar_one()

    return items, unread_count


def mark_notification_as_read(db: Session, notification_id: int, user_id: int) -> bool:
    notif = db.execute(
        select(Notification).where(
            Notification.id == notification_id,
            Notification.user_id == user_id,
        )
    ).scalar_one_or_none()
    if not notif:
        return False
    notif.is_read = True
    db.commit()
    return True


def mark_all_notifications_as_read(db: Session, user_id: int) -> int:
    result = db.execute(
        update(Notification)
        .where(Notification.user_id == user_id, Notification.is_read.is_(False))
        .values(is_read=True)
    )
    db.commit()
    return result.rowcount
