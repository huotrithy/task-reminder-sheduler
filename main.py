import os
import logging
from datetime import time
from scripts.telegram_notification import send_notification
from scripts.bot_command import start, help, connect, remind
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from telegram.error import NetworkError
from dotenv import load_dotenv
import pytz

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
# set higher logging level for httpx to avoid all GET and POST requests being logged
logging.getLogger("httpx").setLevel(logging.WARNING)

logger = logging.getLogger(__name__)

load_dotenv()
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Log the error and send a telegram message to notify the developer."""
    if isinstance(context.error, NetworkError):
        logger.warning(f"Network error occurred: {context.error}")
    else:
        logger.error(msg="Exception while handling an update:", exc_info=context.error)


def start_telegram_bot():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help))
    app.add_handler(CommandHandler("connect", connect))
    app.add_handler(CommandHandler("remind", remind))

    # Add error handler
    app.add_error_handler(error_handler)

    # Schedule task
    phnom_penh_tz = pytz.timezone("Asia/Phnom_Penh")
    t = time(hour=7, minute=30, second=00, tzinfo=phnom_penh_tz)

    # app.job_queue.run_repeating(send_notification, interval=5, first=5)
    app.job_queue.run_daily(send_notification, t)

    app.run_polling()


if __name__ == "__main__":
    start_telegram_bot()
    # asyncio.run(send_notification())
