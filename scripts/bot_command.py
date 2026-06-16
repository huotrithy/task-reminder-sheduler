# /start
# /connect
# /help

from telegram import Update
from telegram.ext import ContextTypes
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from db.database import get_session
from models.User import User
from models.Category import Category
from scripts.telegram_notification import process_user_notification

HELP_MESSAGE = (
    "You can use the following commands to interact with me:\n"
    "/connect - Connect your account\n"
    "/remind - Send reminders immediately\n"
    "/help - Show help message"
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = f"Hello {update.effective_user.full_name}.\n" + HELP_MESSAGE
    await update.message.reply_text(msg)


async def help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(HELP_MESSAGE)


async def connect(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.message.chat_id
    msg = (
        "Please copy this Chat ID and save it into your app to connect to this bot \n"
        f"<b>Chat ID: </b> <code>{chat_id}</code>"
    )

    await update.message.reply_text(msg, parse_mode="HTML")


async def remind(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.message.chat_id

    async with get_session() as session:
        query = (
            select(User)
            .where(User.telegram_chat_id == str(chat_id))
            .options(selectinload(User.categories).selectinload(Category.tasks))
        )
        result = await session.execute(query)
        user = result.scalar_one_or_none()

    if not user:
        await update.message.reply_text(
            "Your account is not connected. Use /connect to find your Chat ID."
        )
        return

    await update.message.reply_text("Checking for tasks and sending reminders...")
    await process_user_notification(user, context)

