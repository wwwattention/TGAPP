import os

from dotenv import find_dotenv, load_dotenv

# One .env in the repository root serves the backend and the bot.
load_dotenv(find_dotenv())


def env(name: str, default: str = "") -> str:
    """Read a variable. An empty value counts as not set."""
    return os.getenv(name) or default


TELEGRAM_BOT_TOKEN = env("TELEGRAM_BOT_TOKEN")
BOT_SECRET = env("BOT_SECRET")
BACKEND_URL = env("BACKEND_URL", "http://127.0.0.1:8000").rstrip("/")
OUTBOX_PATH = env("OUTBOX_PATH", "outbox.sqlite3")

APP_NAME = env("APP_NAME", "Corner Coffee")
WEB_APP_URL = env("WEB_APP_URL")
COMMUNITY_URL = env("COMMUNITY_URL")
SUPPORT_CONTACT = env("SUPPORT_CONTACT")
TERMS_URL = env("TERMS_URL")

ADMIN_IDS = {int(value) for value in env("ADMIN_IDS").split(",") if value.strip()}
