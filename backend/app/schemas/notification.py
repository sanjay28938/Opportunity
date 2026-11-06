from datetime import datetime
from pydantic import BaseModel, ConfigDict


class NotificationItem(BaseModel):
    id: int
    user_id: int
    college_id: int | None = None
    title: str
    message: str
    type: str
    link: str | None = None
    is_read: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class NotificationListResponse(BaseModel):
    items: list[NotificationItem]
    unread_count: int
