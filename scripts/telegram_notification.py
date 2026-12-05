import html
import logging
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

logger = logging.getLogger(__name__)

# Longest user-entered value shown in a message, so one task always fits in a
# single Telegram message (4096 char limit).
MAX_FIELD_LENGTH = 500


def _safe_text(value) -> str:
    """Truncate overly long text and escape it for Telegram HTML parse mode."""
    text = str(value or "")
    if len(text) > MAX_FIELD_LENGTH:
        text = text[: MAX_FIELD_LENGTH - 3] + "..."
    return html.escape(text)


async def process_user_notification(user: User, context: CallbackContext):
    """Process and send notifications for a single user."""
    today = datetime.now()
    try:
        tasks_to_be_sent = []

        if not user.telegram_chat_id:
            return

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
                    "confirm_by": task.confirm_by,
                    "confirm_by_date": task.confirm_by_date,
                }
                tasks_to_be_sent.append(task_to_sent)

        telegram_bot: Bot = context.bot

        if tasks_to_be_sent:

            chat = await telegram_bot.get_chat(user.telegram_chat_id)
            telegram_username = (chat.first_name or "") + (
                " " + chat.last_name if chat.last_name else ""
            )
            header = (
                f"Hello {html.escape(telegram_username)} \n"
                "There are task that require your attention \n\n"
            )

            messages = []
            current_message = header

            for task in tasks_to_be_sent:
                msg = (
                    f"<b>Task</b> : <code>{_safe_text(task['task_name'])}</code> \n"
                    f"<b>Category</b> : <code>{_safe_text(task['category_name'])}</code> \n"
                )
                if task["deadline"]:
                    msg += f"<b>Deadline</b> : <code>{task['deadline'].strftime('%d-%b-%Y')}</code> ({(task['deadline'] - today).days} days left) \n"
                else:
                    msg += "<b>Deadline</b> : <code>Not set</code> \n"
                msg += f"<b>Reminder Deadline</b> : <code>{task['reminder_deadline'].strftime('%d-%b-%Y')}</code>\n"
                if task["confirm_by"]:
                    msg += f"<b>Confirm By</b> : <code>{_safe_text(task['confirm_by'])}</code>\n"
                    if task["confirm_by_date"]:
                        msg += f"<b>Confirm By Date</b> : <code>{task['confirm_by_date'].strftime('%d-%b-%Y')}</code>\n"
                msg += "\n"

                # Telegram message limit is 4096 characters. Chunks of 4000 are safer.
                if len(current_message) + len(msg) > 4000:
                    messages.append(current_message)
                    current_message = msg  # Start new chunk with current task
                else:
                    current_message += msg

            if current_message:
                messages.append(current_message)

            for msg in messages:
                await telegram_bot.send_message(
                    user.telegram_chat_id, msg, parse_mode="HTML"
                )

            # After send success, log history
            s: Session
            async with get_session() as s:
                for task in tasks_to_be_sent:
                    history = NotificationHistory(
                        task_name=task["task_name"],
                        # column is NOT NULL; fall back for tasks without a deadline
                        deadline=task["deadline"] or task["reminder_deadline"],
                        category_name=task["category_name"],
                        task_id=task["id"],
                    )
                    s.add(history)
                await s.commit()

    except Exception as e:
        logger.error(f"Fail to send notification for user {user.id}: {e}", exc_info=True)


async def send_notification(context: CallbackContext):

    s: Session
    async with get_session() as s:
        query = select(User).options(
            selectinload(User.categories).selectinload(Category.tasks)
        )
        result: Result = await s.execute(query)
        users = result.scalars().all()

    user: User
    for user in users:
        await process_user_notification(user, context)
