import asyncio
from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from core.models import User, db_helper
from core.models.user_notification_settings import NotificationType
from core.redis_config import redis_client
from entities.reminders import is_reminder_day, is_type_enabled


async def main():
    async with db_helper.session_factory() as session:
        result = await session.execute(select(User).options(
            selectinload(User.settings), selectinload(User.notification_settings)))

        for user in result.scalars():
            s = user.settings
            print(f"\n{user.username}")

            if s is None:
                print("  немає налаштувань")
                continue

            now = datetime.now(ZoneInfo(s.timezone))
            key = f"reminder:{user.id}:{now.date().isoformat()}"

            print("  активний:", user.is_active)
            print("  Telegram підключений:", user.telegram_chat_id is not None)
            print("  Telegram увімкнений:", s.telegram_enabled)
            print("  час нагадування:", s.reminder_time)
            print("  частота:", s.reminder_frequency)
            print("  часовий пояс:", s.timezone, "| зараз там:", now.strftime("%H:%M"))
            print("  сьогодні день нагадування:", is_reminder_day(s.reminder_frequency, now.date()))
            print("  тип daily увімкнений:", is_type_enabled(user, NotificationType.DAILY))
            print("  сьогодні вже надсилалось:", bool(await redis_client.exists(key)))


asyncio.run(main())