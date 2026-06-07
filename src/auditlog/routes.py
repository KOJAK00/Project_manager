from src.db.main import get_session
from fastapi import APIRouter,Depends
from .service import AuditService
from .schemas import AuditLogResponse
from sqlmodel.ext.asyncio.session import AsyncSession

audit_router = APIRouter()
audit_service = AuditService()

@audit_router.get("/",response_model=list[AuditLogResponse])
async def get_logs(
    session :AsyncSession = Depends(get_session)
):
    return await audit_service.get_logs(session)