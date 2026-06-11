from pydantic import BaseModel
from src.db.enum import TaskStatus,TaskPriority
from datetime import datetime,date
class TaskCreate(BaseModel):
    title: str
    description: str | None = None
    task_priority : TaskPriority
    due_date: date

class TaskRead(TaskCreate):
    id: int 
    status: TaskStatus     
    project_id: int 
    assigned_to: int | None = None
    created_at: datetime

class AssignTaskSchema(BaseModel):
    user_id: int

class UpdateTaskStatus(BaseModel):
    status: TaskStatus