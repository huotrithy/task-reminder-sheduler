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
from models.NotificationHistory import NotificationHistory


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

        try:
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

                    if (
                        task.reminder_deadline.date() - today.date()
                    ).days > task.reminder_period_day:
                        continue

                    # Task to be send today
                    task_to_sent = {
                        "id": task.id,
                        "task_name": task.task_name,
                        "deadline": task.deadline,
                        "reminder_deadline": task.reminder_deadline,
                        "category_name": category.category_name,
                    }
                    tasks_to_be_sent.append(task_to_sent)

            telegram_bot: Bot = context.bot

            if tasks_to_be_sent:

                chat = await telegram_bot.get_chat(user.telegram_chat_id)
                telegram_username = chat.first_name + chat.last_name
                telegram_message = (
                    f"Hello {telegram_username} \n"
                    "There are task that require your attention \n\n"
                )

                for task in tasks_to_be_sent:
                    msg = (
                        f"<b>Task</b> : <code>{task['task_name']}</code> \n"
                        f"<b>Category</b> : <code>{task['category_name']}</code> \n"
                        f"<b>Deadline</b> : <code>{task['deadline'].strftime('%d-%b-%Y')}</code> ({(task['deadline'] - today).days} days left) \n"
                        f"<b>Reminder Deadline</b> : <code>{task['reminder_deadline'].strftime('%d-%b-%Y')}</code>\n\n"
                    )
                    telegram_message += msg

                await telegram_bot.send_message(
                    user.telegram_chat_id, telegram_message, parse_mode="HTML"
                )

                # After send success, log history
                s: Session
                async with get_session() as s:
                    for task in tasks_to_be_sent:
                        history = NotificationHistory(
                            task_name=task["task_name"],
                            deadline=task["deadline"],
                            category_name=task["category_name"],
                            task_id=task["id"],
                        )
                        s.add(history)

        except Exception as e:
            print("Fail to send notification: ", e)
