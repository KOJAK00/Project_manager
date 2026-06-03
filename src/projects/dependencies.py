from fastapi import Depends
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from src.db.enum import ProjectRole
from src.db.main import get_session
from src.auth.dependencies import get_current_user
from src.db.models import ProjectMember, User
from src.errors import InsufficientPermission,YoureNotMember
async def get_project_membership(
    project_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    statement = select(ProjectMember).where(
        ProjectMember.project_id == project_id,
        ProjectMember.user_id == current_user.id,
    )

    result = await session.exec(statement)

    membership = result.first()

    if membership is None:
        raise YoureNotMember()

    return membership

class RequireProjectRoles:
    def __init__(self, *roles: ProjectRole):
        self.roles = roles

    async def __call__(
        self,
        membership: ProjectMember = Depends(
            get_project_membership
        ),
    ):
        if membership.role not in self.roles:
            raise InsufficientPermission()
        return membership