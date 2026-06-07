from sqlmodel.ext.asyncio.session import AsyncSession 
from src.db.main import engine
from src.db.enum import TaskStatus
from sqlmodel import select,func
from src.db.models import Task

async def create_report(project_id: int):

    async with AsyncSession(engine) as session:

        total_tasks = await session.scalar(
        select(func.count(Task.id))
        ) or 0

        completed_tasks = await session.scalar(
            select(func.count(Task.id)).where(
                Task.project_id == project_id,
                Task.status == TaskStatus.DONE
            )
            ) or 0

        pending_tasks = await session.scalar(
            select(func.count(Task.id)).where(
                Task.project_id == project_id,
                Task.status.in_([TaskStatus.IN_PROGRESS, TaskStatus.TODO])
            )
            ) or 0

        return {
            "project_id": project_id,
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "pending_tasks": pending_tasks,
            "completion_rate": (
                round((completed_tasks / total_tasks) * 100, 2)
                if total_tasks
                else 0
            )
        }