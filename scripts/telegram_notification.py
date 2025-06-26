from datetime import datetime
from sqlalchemy import Result
from sqlalchemy.orm import Session, selectinload
from telegram import Bot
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
        tasks_to_be_sent_by_category = {}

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
                tasks_to_be_sent_by_category.setdefault(
                    category.category_name, []
                ).append(task)

        telegram_bot: Bot = context.bot

        if tasks_to_be_sent_by_category:

            chat = await telegram_bot.get_chat(user.telegram_chat_id)
            telegram_username = chat.first_name + chat.last_name
            telegram_message = (
                f"Hello {telegram_username} \n"
                "There are task that require your attention \n\n"
            )

            for (
                category_name,
                tasks_list_in_category,
            ) in tasks_to_be_sent_by_category.items():

                for task in tasks_list_in_category:

                    msg = (
                        f"<b>Task name</b>: <code>{task.task_name}</code> \n"
                        f"<b>Task name</b>: <code>{category_name}</code> \n"
                        f"<b>Deadline</b>: <code>{task.deadline.strftime('%d-%b-%Y')}</code> ({(task.deadline - today).days} days left) \n"
                    )
                    telegram_message += msg

            await telegram_bot.send_message(
                user.telegram_chat_id, telegram_message, parse_mode="HTML"
            )
