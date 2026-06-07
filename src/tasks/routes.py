from fastapi import APIRouter, Depends, BackgroundTasks
from sqlmodel.ext.asyncio.session import AsyncSession
from src.db.main import get_session
from .schemas import TaskCreate, TaskRead,AssignTaskSchema,UpdateTaskStatus
from .service import TaskService
from src.projects.dependencies import RequireProjectRoles,ProjectRole,get_project_membership,get_current_user
from typing import List
from src. db.models import User
tasks_router = APIRouter()
task_service = TaskService()

@tasks_router.post(
    "projects/{project_id}/tasks/create_task",
    response_model=TaskRead)
async def create_task(
    project_id: int,
    bg_tasks: BackgroundTasks,
    data: TaskCreate,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
    _ = Depends(
        RequireProjectRoles(
            ProjectRole.OWNER,
            ProjectRole.MANAGER
        )
    )
):
    return await task_service.create_task(project_id,bg_tasks,data,user,session)

@tasks_router.get("/projects/{project_id}/tasks/",response_model=List[TaskRead])
async def get_project_tasks(
    project_id: int,
    session: AsyncSession=Depends(get_session),
    _= Depends(get_project_membership)
):
    return await task_service.get_project_tasks(project_id,session)

@tasks_router.get("projects/{project_id}/tasks/{task_id}",response_model=TaskRead)
async def get_task(
        project_id: int,
        task_id: int,
        session: AsyncSession= Depends(get_session),
        _=Depends(get_project_membership)
    ):
    return await task_service.get_task(project_id,task_id,session)

@tasks_router.patch("projects/{project_id}/tasks/{task_id}/assign")
async def assign_task(
    project_id: int,
    task_id: int,
    data: AssignTaskSchema,
    session: AsyncSession = Depends(get_session),
    _=Depends(
        RequireProjectRoles(
        ProjectRole.OWNER,
        ProjectRole.MANAGER
    ))
):
    return await task_service.assign_task(project_id,task_id,data,session)
        
@tasks_router.patch("projects/tasks/{task_id}/status")
async def update_task_status(
    task_id: int,
    bg_tasks:BackgroundTasks,
    data: UpdateTaskStatus,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
    _ = Depends(
        RequireProjectRoles(
            ProjectRole.OWNER,
            ProjectRole.MANAGER,
            ProjectRole.MEMBER
        )
    )
):
    return await task_service.update_task_status(task_id,bg_tasks,data,user,session)        

@tasks_router.delete("projects/tasks/{task_id}")
async def delete_task(
    task_id: int,
    bg_task: BackgroundTasks,
    user:User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
    _ = Depends(
        RequireProjectRoles(
            ProjectRole.OWNER,
            ProjectRole.MANAGER
        )
    )
):
    return await task_service.delete_task(task_id,bg_task,user,session)