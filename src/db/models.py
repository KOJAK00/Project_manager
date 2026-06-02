from datetime import datetime
from sqlalchemy import Column, Integer,String,DateTime
from pydantic import EmailStr
from sqlmodel import SQLModel, Field


class User(SQLModel, table=True):
    __tablename__ = "users"

    id: int | None = Field(
        default=None,
        sa_column=Column(
            Integer,
            primary_key=True,
            autoincrement=True,
            nullable=False
        )
    )
    username: str = Field(
        sa_column=Column(
            String(50),
            unique=True,
            nullable=False
        )
    )

    email: EmailStr = Field(
        sa_column=Column(
            String(255),
            unique=True,
            nullable=False
        )
    )

    hashed_password: str = Field(
        sa_column=Column(
            String(255),
            nullable=False
        )
    )

    is_verified: bool = Field(default=False)