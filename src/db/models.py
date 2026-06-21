from datetime import datetime,date
from sqlalchemy import Column, Integer,String, Enum as SQLEnum,ForeignKey,Boolean,DateTime
from pydantic import EmailStr
from sqlmodel import SQLModel, Field,Relationship
import sqlalchemy.dialects.postgresql as pg
from .enum import ProjectRole,TaskStatus,TaskPriority,AuditAction

class ProjectMember(SQLModel, table=True):
    __tablename__ = "project_members"
    user_id: int = Field(foreign_key="users.id", primary_key=True)
    project_id: int = Field(foreign_key="projects.id", primary_key=True)
    role: ProjectRole = Field(sa_type=SQLEnum(ProjectRole),nullable=False)

class User(SQLModel, table=True):
    __tablename__ = "users"
    id: int | None = Field(default=None,sa_column=Column(Integer,primary_key=True,autoincrement=True,nullable=False))
    username: str = Field(sa_column=Column(String(50),unique=True,nullable=False))
    email: EmailStr = Field(sa_column=Column(String(255),unique=True,nullable=False))
    hashed_password: str = Field(sa_column=Column(String(255),nullable=False))
    is_verified: bool = Field(default=False)
    reset_code_hash: str = Field(sa_column=Column(String(64), nullable=True))
    reset_code_expires_at:datetime = Field(sa_column=Column(DateTime, nullable=True))
    reset_code_attempts:int = Field(sa_column=Column(Integer, default=0))
    projects: list["Project"] = Relationship(back_populates="users",link_model=ProjectMember)
    tasks: list["Task"] = Relationship(back_populates="assignee")
    comments: list["Comment"] = Relationship(back_populates="user")


class Project(SQLModel, table=True):
    __tablename__ = "projects"
    id: int | None = Field(default=None,sa_column=Column(Integer,primary_key=True,autoincrement=True,nullable=False))
    name : str = Field(sa_column=Column(String(50),unique=True,nullable=False))
    description : str = Field(sa_column=Column(String(255),nullable=False))
    created_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, default=datetime.now))
    users: list["User"] = Relationship(back_populates="projects",link_model=ProjectMember)
    tasks: list["Task"] = Relationship(back_populates="project")

class Task(SQLModel, table=True):
    __tablename__ = "tasks"

    id: int | None = Field(default=None,primary_key=True)
    title: str = Field(sa_column=Column(String(100), nullable=False))
    description: str | None = Field(default=None,sa_column=Column(String(500)))
    status: TaskStatus = Field(sa_type=SQLEnum(TaskStatus),default=TaskStatus.TODO)
    task_priority: TaskPriority = Field(sa_type=SQLEnum(TaskPriority),default=TaskPriority.LOW)    
    project_id: int = Field(foreign_key="projects.id")
    assigned_to: int | None = Field(default=None,foreign_key="users.id")
    created_at: datetime = Field(sa_column=Column(pg.TIMESTAMP,default=datetime.now()))
    due_date: date | None = Field(default=None)
    project: "Project" = Relationship(back_populates="tasks")   
    assignee: "User" = Relationship(back_populates="tasks") 
    comments: list["Comment"] = Relationship(back_populates="task")


class Comment(SQLModel, table=True):
    __tablename__ = "comments"
    id: int | None = Field(default=None, primary_key=True)
    content: str = Field(sa_column=Column(String(1000), nullable=False))
    task_id: int = Field(foreign_key="tasks.id")
    user_id: int = Field(foreign_key="users.id")
    created_at: datetime = Field(sa_column=Column(pg.TIMESTAMP,default=datetime.utcnow))
    task: "Task" = Relationship(back_populates="comments")
    user: "User" = Relationship(back_populates="comments")   

class Notification(SQLModel, table=True):
    __tablename__ = "notifications"
    id: int | None = Field(
        default=None,
        sa_column=Column(Integer,primary_key=True,autoincrement=True))
    user_id: int = Field(sa_column=Column(Integer,ForeignKey("users.id", ondelete="CASCADE"),nullable=False))
    message: str = Field(sa_column=Column(String(500),nullable=False))
    is_read: bool = Field(default=False,sa_column=Column(Boolean,nullable=False,default=False))
    created_at: datetime = Field(default_factory=datetime.utcnow,sa_column=Column(DateTime,nullable=False))

class AuditLog(SQLModel, table=True):
    __tablename__ = "audit_logs"

    id: int | None = Field(default=None,sa_column=Column(Integer,primary_key=True,autoincrement=True))
    action: AuditAction= Field(sa_type=SQLEnum(AuditAction),nullable=False)
    entity_type: str = Field(sa_column=Column(String(500),nullable=False))
    entity_id: int= Field(sa_column=Column(Integer,nullable=False))
    user_id: int = Field(foreign_key="users.id")
    created_at: datetime = Field(default_factory=datetime.utcnow,sa_column=Column(DateTime,nullable=False))