from fastapi import APIRouter,status,Depends,BackgroundTasks,UploadFile, File
from .services import project_services
from src.db.main import get_session
from sqlmodel.ext.asyncio.session import AsyncSession
from .schemas import ProjectCreate,ProjectRead,ProjectWithRole,ProjectMemberRead,UpdateMemberRoleSchema,ProjectUpdate,AddMemberSchema
from typing import List
from .dependencies import RequireProjectRoles,get_project_membership
from src.auth.dependencies import get_current_user,IsVerified
from src.db.enum import ProjectRole
from src.db.models import User



projects_router = APIRouter()
projectservices = project_services()
is_verified=IsVerified()

@projects_router.post("/import")
async def import_projects_excel(
    file: UploadFile = File(...)
):
    return await projectservices.import_projects_excel(file)
@projects_router.post(
    "/Create_project",  status_code=status.HTTP_201_CREATED
)
async def create_project(
data: ProjectCreate,
bg_tasks : BackgroundTasks,
current_user  = Depends(get_current_user),
session: AsyncSession = Depends(get_session)
):
    return await projectservices.create_project(data,bg_tasks,current_user,session)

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
    bg_tasks : BackgroundTasks,
    data: ProjectUpdate,
    current_user : User =Depends(get_current_user),
    _= Depends(RequireProjectRoles(ProjectRole.OWNER,ProjectRole.MANAGER)),
    session: AsyncSession = Depends(get_session)
):
    return await projectservices.update_project(project_id,bg_tasks,data,current_user,session)

@projects_router.delete("/{project_id}")
async def delete_project(
    project_id: int,
    bg_tasks: BackgroundTasks,
    current_user: User=Depends(get_current_user),
    _= Depends(RequireProjectRoles(ProjectRole.OWNER)),
    session: AsyncSession = Depends(get_session)
):
    return await projectservices.delete_project(project_id,bg_tasks,current_user,session)
@projects_router.post(
    "/{project_id}/members"
)
async def add_member(
    project_id: int,
    bg_tasks: BackgroundTasks,
    data: AddMemberSchema,
    current_user: User =Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
    _= Depends(
        RequireProjectRoles(
            ProjectRole.OWNER,
            ProjectRole.MANAGER
        )
    )
):
    return await projectservices.add_member(
        project_id,
        bg_tasks,
        data,
        current_user,
        session
    )

@projects_router.get(
    "/{project_id}/members",
    response_model=list[ProjectMemberRead]
)
async def get_members(
    project_id: int,
    session: AsyncSession = Depends(get_session),

    _  = Depends(
        get_project_membership
    )
):
    return await projectservices.get_members(
        project_id,
        session
    )
@projects_router.patch(
    "/{project_id}/members/{user_id}"
)
async def update_member_role(
    project_id: int,
    user_id: int,
    bg_tasks: BackgroundTasks,
    data: UpdateMemberRoleSchema,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),

    current_membership = Depends(
        RequireProjectRoles(
            ProjectRole.OWNER,
            ProjectRole.MANAGER
        )
    )
):
    return await projectservices.update_member_role(
        project_id,
        user_id,
        bg_tasks,
        data,
        current_user,
        session,
        current_membership
    )
@projects_router.delete(
    "/{project_id}/members/{user_id}"
)
async def remove_member(
    project_id: int,
    user_id: int,
    session: AsyncSession = Depends(get_session),

    current_membership= Depends(
        RequireProjectRoles(
            ProjectRole.OWNER,
            ProjectRole.MANAGER
        )
    )
):
    return await projectservices.remove_member(
        project_id,
        user_id,
        session,
        current_membership
    )

