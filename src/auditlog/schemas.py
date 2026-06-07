from sqlmodel import SQLModel
from datetime import datetime
from src.db.enum import AuditAction


class AuditLogResponse(SQLModel):
    id: int
    action: AuditAction
    entity_type: str
    entity_id: int
    user_id: int
    created_at: datetime