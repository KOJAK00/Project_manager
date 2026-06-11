from sqlmodel.ext.asyncio.session import AsyncSession
from src.db.models import Task, Project, ProjectMember
from .schemas import TaskCreate,AssignTaskSchema,UpdateTaskStatus
from src.errors import ProjectNotFound,TaskNotfound,TaskAlreaadyAssigned,UserNotInProject,DueDateOnHoliday
from sqlmodel import select
from src.auditlog.service import AuditService
from src.db.enum import AuditAction
import httpx
audit_service = AuditService()
class TaskService:

    async def is_holiday(
        self,
        date_str: str,
        country_code: str = "TR"
    ) -> tuple[bool, str | None]:
        
        year = date_str.split("-")[0]
        url = (
            f"https://date.nager.at/api/v3/PublicHolidays/"
            f"{year}/{country_code}"
        )
        async with httpx.AsyncClient() as client:
            response = await client.get(url)
        response.raise_for_status()
        holidays = response.json()
        for holiday in holidays:
            if holiday["date"] == date_str:
                return True, holiday["name"]
        return False, None
    
    async def create_task(
        self,
        project_id: int,
        bg_tasks,
        data: TaskCreate,
        user,
        session: AsyncSession
    ):
        if data.due_date:
            is_holiday, holiday_name = await self.is_holiday(
            data.due_date.isoformat(),
            "TR"
        ) 
            if is_holiday:
                raise DueDateOnHoliday()
        project = await session.get(Project, project_id)
        if not project:
            raise ProjectNotFound()
        
    
        task = Task(**data.model_dump(),project_id=project_id)
        session.add(task)
        await session.commit()
        await session.refresh(task)

        bg_tasks.add_task(
            audit_service.create_log,
            action=AuditAction.CREATE_TASK,
            entity_type="TASK",
            entity_id=task.id,
            user_id=user.id,
            session=session
        ) 
        return task
    
    async def get_project_tasks(
        self,
        project_id: int,
        session: AsyncSession
    ):
        statement = (select(Task).where(Task.project_id == project_id))
        result = await session.exec(statement)
        return result.all()
    
    async def get_task(
        self,
        project_id: int,
        task_id: int,
        session: AsyncSession
    ):
        statement = (
            select(Task)
            .where(
                Task.id == task_id,
                Task.project_id == project_id
            ))
        result = await session.exec(statement)
        task = result.first()
        if not task:
            raise TaskNotfound()

        return task
    
    async def assign_task(self,project_id: int,task_id: int,data:AssignTaskSchema,session:AsyncSession):
        task = await session.get(Task, task_id)
        if not task:
            raise TaskNotfound()
        member = await session.exec(
        select(ProjectMember).where(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == data.user_id
        )
    )
        result = member.first()
        if not result:
            raise UserNotInProject()
        if task.assigned_to == data.user_id:
            raise TaskAlreaadyAssigned()
        task.assigned_to = data.user_id

        await session.commit()
        await session.refresh(task)

        return {"message":f"task is assigned to {result.user_id}",
                "data":task
                }
    
    async def update_task_status(
        self,
        task_id: int,
        bg_tasks,
        data: UpdateTaskStatus,
        user,
        session: AsyncSession
    ):
        task = await session.get(Task, task_id)

        if not task:
            raise TaskNotfound()

        task.status = data.status

        await session.commit()
        await session.refresh(task)
        bg_tasks.add_task(
            audit_service.create_log,
            action=AuditAction.UPDATE_TASK,
            entity_type="TASK",
            entity_id=task.id,
            user_id=user.id,
            session=session
        ) 
        return task
    
    async def delete_task(
        self,
        task_id: int,
        bg_task,
        user,
        session: AsyncSession
    ):
        task = await session.get(Task, task_id)

        if not task:
            raise TaskNotfound()
        bg_task.add_task(
            audit_service.create_log,
            action=AuditAction.DELETE_TASK,
            entity_type="TASK",
            entity_id=task.id,
            user_id=user.id,
            session=session
        ) 
        await session.delete(task)
        await session.commit()

        return {
            "message": "Task deleted successfully"
        }