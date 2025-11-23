# bot/config.py
import os
from dotenv import load_dotenv

load_dotenv()  # подхватит .env из корня проекта

TOKEN = os.getenv("BOT_TOKEN")  # берём из .env
TARGET_CHANNEL_ID = int(os.getenv("TARGET_CHANNEL_ID", "0"))
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

if not TOKEN:
    raise RuntimeError("BOT_TOKEN не найден. Добавь его в .env")
if not TARGET_CHANNEL_ID == 0:
    raise RuntimeError("TARGET_CHANEL_ID не указан в .env")