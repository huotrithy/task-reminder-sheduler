# /start
# /connect
# /help

from telegram import Update
from telegram.ext import ContextTypes

HELP_MESSAGE = (
    "You can use the following commands to interact with me:\n"
    "/connect - Connect your account\n"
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
