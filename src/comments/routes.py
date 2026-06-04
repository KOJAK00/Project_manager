from fastapi import APIRouter,Depends
from .schemas import CommentRead,CommentCreate
from src.db.models import User
from src.db.main import get_session
from src.auth.dependencies import get_current_user
from sqlmodel.ext.asyncio.session import AsyncSession
from src.projects.dependencies import RequireProjectRoles,ProjectRole,get_project_membership
from typing import List
from .service import CommentService
comment_service = CommentService()
comments_router = APIRouter()

@comments_router.post(
    "projects/{project_id}/tasks/{task_id}/comments",
    response_model=CommentRead
)
async def create_comment(
    project_id: int,
    task_id: int,
    data: CommentCreate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
    _=Depends(
        RequireProjectRoles(
            ProjectRole.OWNER,
            ProjectRole.MANAGER,
            ProjectRole.MEMBER
        )
    )
):
    return await comment_service.create_comment(task_id,data,current_user,session)

@comments_router.get(
    "/projects/{project_id}/tasks/{task_id}/comments",
    response_model=list[CommentRead]
)
async def get_task_comments(
    project_id: int,
    task_id: int,
    session: AsyncSession = Depends(get_session),
    _= Depends(get_project_membership)
):
    return await comment_service.get_task_comments(
        task_id,
        session
    )