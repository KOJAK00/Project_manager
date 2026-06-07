import asyncio

from src.db.main import async_session_maker
from src.db.models import (
    User,
    Project,
    ProjectMember,
    Task,
    Comment,
    Notification,
)

from src.auth.utils import generate_password_hash


async def seed():
    print("SEED STARTED")

    async with async_session_maker() as session:

        # -----------------------------
        # Users
        # -----------------------------
        admin = User(
            username="admin",
            email="admin@test.com",
            hashed_password=generate_password_hash("password123"),
            is_verified=True,
        )

        manager = User(
            username="manager",
            email="manager@test.com",
            hashed_password=generate_password_hash("password123"),
            is_verified=True,
        )

        member = User(
            username="member",
            email="member@test.com",
            hashed_password=generate_password_hash("password123"),
            is_verified=True,
        )

        viewer = User(
            username="viewer",
            email="viewer@test.com",
            hashed_password=generate_password_hash("password123"),
            is_verified=True,
        )

        session.add_all([admin, manager, member, viewer])

        await session.flush()

        # -----------------------------
        # Project
        # -----------------------------
        project = Project(
            name="Task Management System",
            description="Seed project",
        )

        session.add(project)

        await session.flush()

        # -----------------------------
        # Project Members
        # -----------------------------
        project_members = [
            ProjectMember(
                project_id=project.id,
                user_id=admin.id,
                role="OWNER",
            ),
            ProjectMember(
                project_id=project.id,
                user_id=manager.id,
                role="MANAGER",
            ),
            ProjectMember(
                project_id=project.id,
                user_id=member.id,
                role="MEMBER",
            ),
            ProjectMember(
                project_id=project.id,
                user_id=viewer.id,
                role="VIEWER",
            ),
        ]

        session.add_all(project_members)

        # -----------------------------
        # Tasks
        # -----------------------------
        task1 = Task(
            title="Setup Database",
            description="Create PostgreSQL schema",
            project_id=project.id,
            assignee_id=member.id,
        )

        task2 = Task(
            title="Implement JWT",
            description="Authentication module",
            project_id=project.id,
            assignee_id=manager.id,
        )

        session.add_all([task1, task2])

        await session.flush()

        # -----------------------------
        # Comments
        # -----------------------------
        comment = Comment(
            task_id=task1.id,
            user_id=manager.id,
            content="Please finish today",
        )

        session.add(comment)

        # -----------------------------
        # Notifications
        # -----------------------------
        notifications = [
            Notification(
                user_id=member.id,
                message="You have been assigned task Setup Database",
                is_read=False,
            ),
            Notification(
                user_id=manager.id,
                message="You have been added to project Task Management System",
                is_read=True,
            ),
        ]

        session.add_all(notifications)

        # -----------------------------
        # Commit Everything
        # -----------------------------
        await session.commit()

        print("SEED COMPLETED")


if __name__ == "__main__":
    asyncio.run(seed())