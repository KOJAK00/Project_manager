from .schemas import ProjectCreate,ProjectUpdate,ProjectWithRole,AddMemberSchema,UpdateMemberRoleSchema
from src.db.models import User,Project,ProjectMember,ProjectRole,AuditAction
from sqlmodel.ext.asyncio.session import AsyncSession
from src.errors import ProjectalreadyExists,YoureNotMember,UserNotFound,InsufficientPermission,ProjectNotFound,MemberAlreadyExists,MemberNotfound
from sqlmodel import select
from src.db.enum import ROLE_LEVELS
from src.auditlog.service import AuditService
audit_service = AuditService()

class project_services():
    async def get_project_by_name(self,name: str,session: AsyncSession):
        statement = select(Project).where(Project.name == name)

        result = await session.exec(statement)

        return result.first()

    async def project_exists(self, name , session: AsyncSession):
        project = await self.get_project_by_name(name, session)

        return True if project is not None  else False
    
    async def create_project(
        self,
        data: ProjectCreate,
        bg_tasks,
        current_user: User,
        session: AsyncSession
    ):
        project = Project(**data.model_dump())
        if await self.project_exists(project.name,session):
            raise ProjectalreadyExists
        session.add(project)
        await session.commit()
        await session.refresh(project)
        bg_tasks.add_task(
            audit_service.create_log,
            action=AuditAction.CREATE_PROJECT,
            entity_type="PROJECT",
            entity_id=project.id,
            user_id=current_user.id,
            session=session
        ) 
        membership = ProjectMember(
            user_id=current_user.id,
            project_id=project.id,
            role=ProjectRole.OWNER
        )

        session.add(membership)
        await session.commit()

        return {
        "message": "Project created successfully",
        "project": project,
        "member": membership
        }

    async def get_my_projects(
        self,
        current_user: User,
        session: AsyncSession
    ):
        statement = (
            select(Project, ProjectMember.role)
            .join(ProjectMember)
            .where(ProjectMember.user_id == current_user.id)
        )

        result = await session.exec(statement)

        return [
        ProjectWithRole(
        id=project.id,
        name=project.name,
        description=project.description,
        created_at=project.created_at,
        role=role,
    )
    for project, role in result.all()
]
    async def get_project(
    self,
    project_id: int,
    current_user: User,
    session: AsyncSession
):
        membership = await session.exec(
            select(Project).join(ProjectMember).where(
                ProjectMember.project_id == project_id,
                ProjectMember.user_id == current_user.id
            )
        )

        if not membership.first():
            raise YoureNotMember()

        project = await session.get(Project, project_id)

        return project 
    async def update_project(
    self,
    project_id: int,
    bg_tasks,
    data: ProjectUpdate,
    current_user,
    session: AsyncSession
):
        
            project = await session.get(Project, project_id)
            if not project:
                raise ProjectNotFound()
            update_data = data.model_dump(
                exclude_unset=True
            )
            if "name" in update_data:
                existing = await self.get_project_by_name(
                    update_data["name"],
                    session
                )
                print(existing)
                print(type(existing))
                if existing and existing.id != project_id:
                    raise ProjectalreadyExists()
                
            for key, value in update_data.items():
                setattr(project, key, value)

            session.add(project)

            bg_tasks.add_task(
            audit_service.create_log,
            action=AuditAction.UPDATE_PROJECT,
            entity_type="PROJECT",
            entity_id=project.id,
            user_id=current_user.id,
            session=session
        ) 
            await session.commit()
            await session.refresh(project)

            return project
    
    async def delete_project(
        self,
        project_id: int,
        bg_tasks,
        current_user,
        session: AsyncSession
    ):
        
            project = await session.get(
                Project,
                project_id
            )
            bg_tasks.add_task(
            audit_service.create_log,
            action=AuditAction.DELETE_PROJECT,
            entity_type="PROJECT",
            entity_id=project.id,
            user_id=current_user.id,
            session=session
        ) 
            await session.delete(project)

            await session.commit()
            return {"message": "Project deleted successfully"}
    

    async def add_member(
        self,
        project_id: int,
        bg_tasks,
        data: AddMemberSchema,
        current_user,
        session: AsyncSession,
    ):
        project = await session.get(Project, project_id)

        if not project:
            raise ProjectNotFound()

        user = await session.get(User, data.user_id)

        if not user:
            raise UserNotFound()

        statement = select(ProjectMember).where(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == data.user_id
        )

        result = await session.exec(statement)

        if result.first():
            raise MemberAlreadyExists()

        member = ProjectMember(
            user_id=data.user_id,
            project_id=project_id,
            role=data.role
        )
        bg_tasks.add_task(
            audit_service.create_log,
            action=AuditAction.ADD_MEMBER,
            entity_type="PROJECT",
            entity_id=project.id,
            user_id=current_user.id,
            session=session
        ) 

        session.add(member)

        await session.commit()

        await session.refresh(member)

        return member
    
    async def get_members(
        self,
        project_id: int,
        session: AsyncSession
    ):
        statement = (
            select(
                User.id,
                User.username,
                User.email,
                ProjectMember.role
            )
            .join(
                ProjectMember,
                User.id == ProjectMember.user_id
            )
            .where(
                ProjectMember.project_id == project_id
            )
        )

        result = await session.exec(statement)

        rows = result.all()

        return [
            {
                "user_id": user_id,
                "username": username,
                "email": email,
                "role": role
            }
            for user_id, username, email, role in rows
        ]
    
    async def update_member_role(
        self,
        project_id: int,
        user_id: int,
        bg_tasks,
        data: UpdateMemberRoleSchema,
        current_user,
        session: AsyncSession,
        current_membership
    ):
        member = await session.get(
            ProjectMember,
            (user_id, project_id)
        )

        if not member:
            raise MemberNotfound()
        
        if ROLE_LEVELS[member.role] >= ROLE_LEVELS[current_membership.role] or ROLE_LEVELS[data.role]>ROLE_LEVELS[current_membership.role]:
            raise InsufficientPermission()
        member.role = data.role

        session.add(member)

        await session.commit()

        await session.refresh(member)
        bg_tasks.add_task(
            audit_service.create_log,
            action=AuditAction.CHANGE_ROLE,
            entity_type="PROJECT",
            entity_id=project_id,
            user_id=current_user.id,
            session=session
        ) 
        return member
    
    async def remove_member(
    self,
    project_id: int,
    user_id: int,
    session: AsyncSession,
    current_membership
):
        member = await session.get(
            ProjectMember,
            (user_id, project_id)
        )
        if ROLE_LEVELS[member.role] >= ROLE_LEVELS[current_membership.role]:
            raise InsufficientPermission()
        if not member:
            raise MemberNotfound()

        await session.delete(member)

        await session.commit()

        return {
            "message": "Member removed successfully"
        }