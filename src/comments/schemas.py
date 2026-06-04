from pydantic import BaseModel,EmailStr
from datetime import datetime

class CommentCreate(BaseModel):
    content: str

class CommentRead(BaseModel):
    id: int
    content: str
    user_id: int
    task_id: int
    created_at: datetime    