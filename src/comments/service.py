from sqlmodel import select
from src.db.models import Comment, Task
from src.errors import TaskNotfound


class CommentService:

    async def create_comment(
        self,
        task_id: int,
        data,
        current_user,
        session
    ):
        task = await session.get(Task, task_id)
        if not task:
            raise TaskNotfound()
        
        comment = Comment(
            content=data.content,
            task_id=task_id,
            user_id=current_user.id
        )
        session.add(comment)
        await session.commit()
        await session.refresh(comment)

        return comment
    async def get_task_comments(
        self,
        task_id: int,
        session
    ):
        task = await session.get(Task, task_id)

        if not task:
            raise TaskNotfound()

        result = await session.exec(
            select(Comment)
            .where(Comment.task_id == task_id)
            .order_by(Comment.created_at.desc())
        )

        return result.all()