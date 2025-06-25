from sqlalchemy import Result
from sqlalchemy.orm import Session, selectinload
from models.User import User
from db.database import get_session
from sqlalchemy.future import select
from models.Category import Category
from models.Task import Task


async def send_notification():

    s: Session
    async with get_session() as s:
        query = select(User).options(
            selectinload(User.categories).selectinload(Category.tasks)
        )
        result: Result = await s.execute(query)
        users = result.scalars().all()

    user: User
    for user in users:
        category: Category
        for category in user.categories:
            task: Task
            for task in category.tasks:
                print(task.task_name)
