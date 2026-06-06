from fastapi import APIRouter, Depends, status
from .schemas import NotificationCreate,NotificationResponse
from sqlmodel.ext.asyncio.session import AsyncSession
from src.db.main import get_session
from src.db.models import User
from src.auth.dependencies import get_current_user
from .service import NotificationService

notification_router = APIRouter()
notification_service = NotificationService()
@notification_router.post("/create_notification",response_model=NotificationResponse,status_code=status.HTTP_201_CREATED)
async def create_notification(
        notification_data: NotificationCreate,
        _= Depends(get_current_user),
        session: AsyncSession = Depends(get_session)
    ):
    return await notification_service.create_notification(notification_data,session)
@notification_router.get("/",response_model=list[NotificationResponse])
async def get_my_notificition(
            user: User= Depends(get_current_user),
            session: AsyncSession= Depends(get_session)):
    return await notification_service.get_my_notifications(user,session)

@notification_router.patch("/mark_read/{notification_id}",response_model=NotificationResponse,status_code=status.HTTP_202_ACCEPTED)
async def mark_as_read(
    notification_id: int,
    user: User= Depends(get_current_user),
    session: AsyncSession= Depends(get_session)
):
    return await notification_service.mark_as_read(notification_id,user,session)

@notification_router.delete("/delete_notification/{notification_id}",status_code=status.HTTP_204_NO_CONTENT)
async def delete_notification(
    notification_id: int,
    user: User= Depends(get_current_user),
    session: AsyncSession= Depends(get_session)
):
    return await notification_service.delete_notification(notification_id,user,session)