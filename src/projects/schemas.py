from sqlmodel import SQLModel
from datetime import datetime
from src.db.models import ProjectRole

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

class AddMemberSchema(SQLModel):
    user_id: int
    role: ProjectRole 

class ProjectMemberRead(SQLModel):
    user_id: int
    username: str
    email: str
    role: ProjectRole

class UpdateMemberRoleSchema(SQLModel):
    role: ProjectRole