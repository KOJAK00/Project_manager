from src.db.main import engine
import pandas as pd
from sqlmodel.ext.asyncio.session import AsyncSession 
from src.db.models import Project,ProjectMember
from sqlmodel import insert

async def import_projects_async(file_path: str):
    df = pd.read_excel(file_path, engine="openpyxl")

    batch_size = 5000

    async with AsyncSession(engine) as session:

        for start in range(0, len(df), batch_size):
            chunk = df.iloc[start:start + batch_size]

            VALID_ROLES = {"OWNER", "MANAGER", "MEMBER", "VIEWER"}

            member_records = []
            project_records = []

            for _, row in chunk.iterrows():

                role = row.get("role")

                if pd.isna(role) or role not in VALID_ROLES:
                    role = "OWNER"

                project_records.append({
                    "id": row["id"],
                    "name": row["name"],
                    "description": row["description"],
                })

                member_records.append({
                    "user_id": row["user_id"],
                    "project_id": row["id"],
                    "role": role,
                })


            await session.execute(insert(Project), project_records)
            await session.execute(insert(ProjectMember), member_records)
            await session.commit()
            

    return {"status": "completed"}