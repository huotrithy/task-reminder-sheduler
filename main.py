import os
from datetime import time
from scripts.telegram_notification import send_notification
from scripts.bot_command import start, help, connect
from telegram.ext import ApplicationBuilder, CommandHandler
from dotenv import load_dotenv
import pytz

load_dotenv()
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")


def start_telegram_bot():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help))
    app.add_handler(CommandHandler("connect", connect))

    # Schedule task
    phnom_penh_tz = pytz.timezone("Asia/Phnom_Penh")
    t = time(hour=7, minute=30, second=00, tzinfo=phnom_penh_tz)

    # app.job_queue.run_repeating(send_notification, interval=60, first=5)
    app.job_queue.run_daily(send_notification, t)

    app.run_polling()


if __name__ == "__main__":
    start_telegram_bot()
    # asyncio.run(send_notification())
