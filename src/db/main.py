from sqlmodel import create_engine,text,SQLModel
from sqlalchemy.ext.asyncio import AsyncEngine
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.orm import sessionmaker
from src.config import Config
from sqlalchemy.pool import NullPool
engine = AsyncEngine(
    create_engine(
        url = Config.DATABASE_URL, 
        poolclass=NullPool,
    )
)
async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

async def get_session()-> AsyncSession:
     async_session =sessionmaker(
         bind=engine,
         class_= AsyncSession,
         expire_on_commit=False
     )
     async with async_session() as session:
         yield session