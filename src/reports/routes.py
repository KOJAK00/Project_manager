from fastapi import APIRouter,Depends
from celery.result import AsyncResult
from .service import ReportsService
from src.projects.dependencies import RequireProjectRoles
from src.db.enum import ProjectRole

report_service=ReportsService()
router = APIRouter(
    prefix="/reports",
    tags=["Reports"]
)


@router.post("/projects/{project_id}")
async def create_report(
        project_id: int,
        current_membership = Depends(
        RequireProjectRoles(
            ProjectRole.OWNER,
            ProjectRole.MANAGER
         )
         )):

    return await report_service.create_report(project_id)

@router.get("/{job_id}")
async def get_report_status(
    job_id: str,
    current_membership = Depends(
        RequireProjectRoles(
        ProjectRole.OWNER,
        ProjectRole.MANAGER
         )
         )):


    return await report_service.get_report_status(job_id)