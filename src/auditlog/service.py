from sqlmodel.ext.asyncio.session import AsyncSession
from src.db.models import AuditLog
from sqlmodel import select
class AuditService:

    async def create_log(
        self,
        action: str,
        entity_type: str,
        entity_id: int,
        user_id: int,
        session: AsyncSession
    ):
        log = AuditLog(
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            user_id=user_id
        )

        session.add(log)

        await session.commit()

    async def get_logs(
                self,
                session: AsyncSession
        ):
            
            statement = (
                select(AuditLog)
                .order_by(AuditLog.created_at.desc())
            )

            result = await session.exec(statement)

            return result.all()
