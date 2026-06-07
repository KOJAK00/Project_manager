from celery.result import AsyncResult
from src.celery_tasks import generate_project_report1,c_app
class ReportsService:
    async def create_report(self,project_id: int):

        task = generate_project_report1.delay(project_id)

        return {
            "job_id": task.id,
            "status": task.status
        }
   
    async def get_report_status(self,job_id: str):

        result = AsyncResult(
            job_id,
            app=c_app
        )

        response = {
            "job_id": job_id,
            "status": result.status
        }

        if result.successful():
            response["report"] = result.result

        return response