import asyncio
import logging
from datetime import datetime
from zoneinfo import ZoneInfo

from bot.client import TelegramClient
from core.models import User
from core.models.user_notification_settings import NotificationType
from core.redis_config import redis_client
from entities.reminders import repository, snooze
from entities.reminders.schedule import due_date, is_type_enabled, sent_key
from entities.reminders.sender import send_reminder

logger = logging.getLogger(__name__)

CHECK_INTERVAL = 60
SENT_TTL = 48 * 3_600


async def remind_if_due(client: TelegramClient, user: User) -> None:
    prefs = user.settings
    now = datetime.now(ZoneInfo(prefs.timezone))
    day = due_date(now, prefs.reminder_time, prefs.reminder_frequency)

    if day is None or not is_type_enabled(user, NotificationType.DAILY):
        return

    key = sent_key(user.id, day)

    if not await redis_client.set(key, "1", ex=SENT_TTL, nx=True):
        return

    try:
        await send_reminder(client, user)
    except Exception:
        await redis_client.delete(key)
        raise


async def send_scheduled(client: TelegramClient) -> None:
    for user in await repository.get_scheduled_users():
        try:
            await remind_if_due(client, user)
        except Exception as error:
            logger.exception("Reminder for %s failed: %s", user.id, type(error).__name__)


async def send_snoozed(client: TelegramClient) -> None:
    for user_id in await snooze.pop_due():
        try:
            user = await repository.get_recipient(user_id)

            if user and is_type_enabled(user, NotificationType.DAILY):
                await send_reminder(client, user)
        except Exception as error:
            logger.error("Snoozed reminder for %s failed: %s", user_id, type(error).__name__)
            await snooze.schedule(user_id, delay=CHECK_INTERVAL)


async def run_scheduler(client: TelegramClient) -> None:
    while True:
        for job in (send_scheduled, send_snoozed):
            try:
                await job(client)
            except Exception as error:
                logger.error("Scheduler error in %s: %s", job.__name__, type(error).__name__)

        await asyncio.sleep(CHECK_INTERVAL)

