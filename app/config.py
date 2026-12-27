"""Runtime configuration, all from environment variables.

Nothing secret is ever hard-coded here. If TELEGRAM_BOT_TOKEN is missing the
service still starts and serves HTTP; it just refuses to talk to Telegram.
"""
import os
from datetime import datetime, timedelta, timezone


def _int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, "") or default)
    except ValueError:
        return default


BOT_TOKEN = (os.environ.get("TELEGRAM_BOT_TOKEN") or "").strip()

# Public base URL of this service (Render sets RENDER_EXTERNAL_URL).
PUBLIC_BASE_URL = (
    os.environ.get("PUBLIC_BASE_URL")
    or os.environ.get("RENDER_EXTERNAL_URL")
    or ""
).rstrip("/")

# Secret path + header secret for the webhook (derived from the token if unset).
WEBHOOK_PATH = os.environ.get("WEBHOOK_PATH", "telegram").strip("/")
WEBHOOK_SECRET = (os.environ.get("WEBHOOK_SECRET") or "").strip()

# Postgres URL (Render Postgres, Neon, Supabase...). Empty -> local SQLite file.
DATABASE_URL = (os.environ.get("DATABASE_URL") or "").strip()
SQLITE_PATH = os.environ.get("SQLITE_PATH", "/tmp/english-bot.db")

# Business rules
FREE_DAILY_QUESTIONS = _int("FREE_DAILY_QUESTIONS", 10)
QUIZ_LENGTH = _int("QUIZ_LENGTH", 5)
CHALLENGE_LENGTH = _int("CHALLENGE_LENGTH", 5)
POINTS_PER_CORRECT = _int("POINTS_PER_CORRECT", 10)

# Stars price list: (days, stars)
PRO_PLANS = [(7, 50), (30, 150)]

ADMIN_ID = _int("ADMIN_ID", 0)

# Learner-facing timezone for the daily counter (default: Asia/Riyadh, +03).
APP_TZ = timezone(timedelta(hours=_int("APP_TZ_OFFSET", 3)))

POLLING = os.environ.get("POLL", "").lower() in ("1", "true", "yes")


def today_str() -> str:
    return datetime.now(APP_TZ).date().isoformat()


def now_iso() -> str:
    return datetime.now(APP_TZ).replace(microsecond=0).isoformat()


def pro_until(days: int) -> str:
    return (datetime.now(APP_TZ).date() + timedelta(days=days)).isoformat()
