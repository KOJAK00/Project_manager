from fastapi import APIRouter,status,Depends
from .services import project_services
from src.db.main import get_session
from sqlmodel.ext.asyncio.session import AsyncSession
from .schemas import ProjectCreate,ProjectRead,ProjectWithRole,ProjectUpdate
from src.db.models import User
from typing import List
from src.auth.dependencies import get_current_user,IsVerified

projects_router = APIRouter()
projectservices = project_services()
is_verified=IsVerified()

@projects_router.post(
    "/Create_project",  status_code=status.HTTP_201_CREATED
)
async def create_project(
data: ProjectCreate,
current_user  = Depends(get_current_user),
session: AsyncSession = Depends(get_session)
):
    return await projectservices.create_project(data,current_user,session)

@projects_router.get("/",response_model=List[ProjectWithRole])
async def get_my_projects(
    current_user=Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    return await projectservices.get_my_projects(
        current_user,
        session
    )

@projects_router.get("/{id}",response_model=ProjectRead)
async def get_project(
    id: int,
    current_user=Depends(get_current_user),
    session: AsyncSession =Depends(get_session)
):
    return await projectservices.get_project(id,current_user,session)
@projects_router.post("/{id}",status_code=status.HTTP_202_ACCEPTED,response_model=ProjectRead)
async def update_project(
    project_id: int,
    data: ProjectUpdate,
    user = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    return await projectservices.update_project(project_id,user,data,session)
@projects_router.delete("/{id}")
async def delete_project(
    project_id: int,
    user = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    return await projectservices.delete_project(project_id,user,session)