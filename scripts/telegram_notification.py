from datetime import datetime
from sqlalchemy import Result
from sqlalchemy.orm import Session, selectinload
from db.database import get_session
from sqlalchemy.future import select
from telegram.ext import CallbackContext

from models.User import User
from models.Category import Category
from models.Task import Task


async def send_notification(context: CallbackContext):

    s: Session
    async with get_session() as s:
        query = select(User).options(
            selectinload(User.categories).selectinload(Category.tasks)
        )
        result: Result = await s.execute(query)
        users = result.scalars().all()

    today = datetime.now()

    user: User
    for user in users:
        tasks_to_be_sent = []

        if not user.telegram_chat_id:
            continue

        category: Category
        for category in user.categories:

            task: Task
            for task in category.tasks:

                if task.is_delete == True:
                    continue

                if task.is_to_send == False:
                    continue

                if (task.deadline - today).days > user.within_days_to_send:
                    continue

                # Task to be send today
                tasks_to_be_sent.append(task)

        if tasks_to_be_sent:
            msg_lines = [f"<b>Tasks to be sent for you:</b>"]
            for task in tasks_to_be_sent:
                msg_lines.append(
                    f"- <b>{task.task_name}</b> "
                    # f"(Category: <code>{task.category.category_name}</code>, "
                    f"Deadline: <b>{task.deadline.strftime('%Y-%m-%d %H:%M')}</b>)"
                )
            message = "\n".join(msg_lines)

            await context.bot.send_message(
                user.telegram_chat_id, message, parse_mode="HTML"
            )
