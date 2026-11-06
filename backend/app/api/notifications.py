from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.notification import NotificationListResponse, NotificationItem
from app.services import notification_service

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get(
    "",
    response_model=NotificationListResponse,
    status_code=status.HTTP_200_OK,
    summary="Get notifications for the current authenticated user",
)
def get_notifications(
    unread_only: bool = Query(False, description="Filter only unread notifications"),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> NotificationListResponse:
    items, unread_count = notification_service.get_user_notifications(
        db, user_id=current_user.id, unread_only=unread_only, limit=limit
    )
    return NotificationListResponse(
        items=[NotificationItem.model_validate(n) for n in items],
        unread_count=unread_count,
    )


@router.patch(
    "/{notification_id}/read",
    status_code=status.HTTP_200_OK,
    summary="Mark a specific notification as read",
)
def mark_read(
    notification_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    success = notification_service.mark_notification_as_read(db, notification_id, current_user.id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found.")
    return {"status": "ok", "id": notification_id, "is_read": True}


@router.post(
    "/read-all",
    status_code=status.HTTP_200_OK,
    summary="Mark all user notifications as read",
)
def mark_all_read(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    count = notification_service.mark_all_notifications_as_read(db, current_user.id)
    return {"status": "ok", "marked_read_count": count}
