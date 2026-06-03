from datetime import datetime
from sqlalchemy import Column, Integer,String, Enum as SQLEnum
from pydantic import EmailStr
from sqlmodel import SQLModel, Field,Relationship
import sqlalchemy.dialects.postgresql as pg
from .enum import ProjectRole

class ProjectMember(SQLModel, table=True):
    __tablename__ = "project_members"
    user_id: int = Field(foreign_key="users.id", primary_key=True)
    project_id: int = Field(foreign_key="projects.id", primary_key=True)
    role: ProjectRole = Field(sa_column=Column(SQLEnum(ProjectRole),nullable=False))

class User(SQLModel, table=True):
    __tablename__ = "users"
    id: int | None = Field(default=None,sa_column=Column(Integer,primary_key=True,autoincrement=True,nullable=False))
    username: str = Field(sa_column=Column(String(50),unique=True,nullable=False))
    email: EmailStr = Field(sa_column=Column(String(255),unique=True,nullable=False))
    hashed_password: str = Field(sa_column=Column(String(255),nullable=False))
    is_verified: bool = Field(default=False)
    projects: list["Project"] = Relationship(
        back_populates="users",
        link_model=ProjectMember
    )



class Project(SQLModel, table=True):
    __tablename__ = "projects"
    id: int | None = Field(default=None,sa_column=Column(Integer,primary_key=True,autoincrement=True,nullable=False))
    name : str = Field(sa_column=Column(String(50),unique=True,nullable=False))
    description : str = Field(sa_column=Column(String(255),nullable=False))
    created_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, default=datetime.now))
    users: list["User"] = Relationship(
        back_populates="projects",
        link_model=ProjectMember
    )