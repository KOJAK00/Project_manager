from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from src.db.models import User
from src.db.models import Notification
from .schemas import NotificationCreate
from src.errors import UserNotFound,NotificationNotFound

class NotificationService:
    async def create_notification(
        self,
        notification_data: NotificationCreate,
        session: AsyncSession
    ):
        notification = Notification(
            **notification_data.model_dump()
        )
        statement = select(User).where(User.id == notification.user_id)
        result = await session.exec(statement)
        if not result.first():
            raise UserNotFound()
        
        session.add(notification)   
        await session.commit()
        await session.refresh(notification)
        return notification
    
    async def get_my_notifications(
        self,
        user:User,
        session: AsyncSession
    ):
        statement = (
            select(Notification)
            .where(Notification.user_id == user.id)
            .order_by(Notification.created_at.desc())
        )

        result = await session.exec(statement)

        return result.all()
    
    async def get_notification(
        self,
        notification_id: int,
        user:User,
        session: AsyncSession
    ):
        statement = (
            select(Notification)
            .where(Notification.id == notification_id,Notification.user_id == user.id))

        result = await session.exec(statement)
        notification = result.first()

        if not notification:
            raise NotificationNotFound()
        
        return notification
    
    async def mark_as_read(
        self,
        notification_id: int,
        current_user:User,
        session: AsyncSession
    ):
        notification = await self.get_notification(notification_id,current_user,session)

        notification.is_read = True

        session.add(notification)

        await session.commit()

        await session.refresh(notification)

        return notification
    
    async def delete_notification(
        self,
        current_user:User,
        notification_id: int,
        session: AsyncSession
    ):
        notification = await self.get_notification(
            current_user,
            notification_id,
            session
        )


        await session.delete(notification)

        await session.commit()

        return {"Notification Deleted succefully"}