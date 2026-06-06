from sqlmodel import SQLModel
from datetime import datetime


class NotificationCreate(SQLModel):
    user_id: int
    message: str

class NotificationResponse(SQLModel):
    id: int
    user_id: int
    message: str
    is_read: bool
    created_at: datetime

class NotificationUpdate(SQLModel):
    is_read: bool = True