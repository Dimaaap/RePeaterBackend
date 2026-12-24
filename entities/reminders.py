import asyncio

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import httpx
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from core.models import User, UserSettings, db_helper
from core.models.user_notification_settings import NotificationType
from core.redis_config import redis_client

TEXTS = {
    "uk": {
        "daily": "Привіт, {name}! 📚 Час повторити слова. Твоя ціль: {count}.",
        "streak": "🔥 Не переривай серію навчання!",
    },
    "en": {
        "daily": "Hi, {name}! 📚 Time to review your words. Your goal: {count}.",
        "streak": "🔥 Keep your learning streak going!",
    },
}


def is_reminder_day(frequency: str, today: date) -> bool:
    if frequency == "weekdays":
        return today.weekday() < 5
    if frequency == "every_other_day":
        return today.toordinal() % 2 == 0
    if frequency == "weekly":
        return today.weekday() == 0

    return True


def is_type_enabled(user: User, notification_type: NotificationType) -> bool:
    rows = [r for r in user.notification_settings if r.notification_type == notification_type]
    return not rows or any(r.is_enabled for r in rows)


def build_message(user: User) -> str:
    texts = TEXTS.get(user.locale, TEXTS["uk"])
    lines = [texts["daily"].format(name=user.first_name or user.username,
                                   count=user.settings.daily_words_count)]

    if is_type_enabled(user, NotificationType.STREAK):
        lines.append(texts["streak"])

    return "\n".join(lines)


async def get_candidates() -> list[User]:
    statement = (
        select(User)
        .join(User.settings)
        .options(selectinload(User.settings), selectinload(User.notification_settings))
        .where(
            User.is_active.is_(True),
            User.telegram_chat_id.is_not(None),
            UserSettings.telegram_enabled.is_(True),
            UserSettings.reminder_time.is_not(None)
        )
    )

    async with db_helper.session_factory() as session:
        result = await session.execute(statement)
        return list(result.scalars().all())


async def remind(client: httpx.AsyncClient, api_url: str, user: User) -> None:
    prefs = user.settings
    now = datetime.now(ZoneInfo(prefs.timezone))
    start = datetime.combine(now.date(), prefs.reminder_time, tzinfo=now.tzinfo)

    if not start <= now < start + timedelta(hours=1):
        return

    if not is_reminder_day(prefs.reminder_frequency, now.date()):
        return

    if not is_type_enabled(user, NotificationType.DAILY):
        return

    key = f"reminder:{user.id}:{now.date().isoformat()}"

    if not await redis_client.set(key, "1", ex=48 * 3600, nx=True):
        return

    try:
        response = await client.post(f"{api_url}/sendMessage",
                                     json={"chat_id": user.telegram_chat_id,
                                           "text": build_message(user)})
    except httpx.HTTPError:
        await redis_client.delete(key)
        raise

    if response.status_code not in (200, 403):
        await redis_client.delete(key)


async def run(client: httpx.AsyncClient, api_url: str) -> None:
    while True:
        try:
            for user in await get_candidates():
                try:
                    await remind(client, api_url, user)
                except Exception as error:
                    print("Reminder error:", user.id, type(error).__name__)
        except Exception as error:
            print("Scheduler error:", type(error).__name__)

        await asyncio.sleep(60)