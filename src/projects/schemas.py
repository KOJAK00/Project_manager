from sqlmodel import SQLModel
from datetime import datetime

class ProjectCreate(SQLModel):
    name: str
    description: str

class ProjectRead(SQLModel):
    id: int
    name: str
    description: str
    created_at: datetime 

class ProjectWithRole(ProjectRead):
    role : str    

class ProjectUpdate(SQLModel):
    name: str | None = None
    description: str | None = None    