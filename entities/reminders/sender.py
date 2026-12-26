import logging

from bot import keyboards
from bot.client import TelegramClient, TelegramError
from bot.texts import t
from core.models import User, db_helper
from core.models.user_notification_settings import NotificationType
from entities.reminders.schedule import is_type_enabled
from entities.users import crud, telegram

logger = logging.getLogger(__name__)


def build_message(user: User) -> str:
    lines = [t(user.locale, "reminder",
               name=user.first_name or user.username,
               count=user.settings.daily_words_count)]

    if is_type_enabled(user, NotificationType.STREAK):
        lines.append(t(user.locale, "streak"))

    return "\n".join(lines)


async def send_reminder(client: TelegramClient, user: User) -> None:
    try:
        await client.send_message(user.telegram_chat_id, build_message(user),
                                  keyboards.reminder_actions(user.locale))
        logger.info("Reminder sent", extra={"user_id": user.id})
    except TelegramError as error:
        if error.status_code != 403:
            raise
        logger.warning("Bot blocked by user, disconnecting", extra={"user_id": user.id})

        async with db_helper.session_factory() as session:
            if stored := await crud.get_user_by_id(session, user.id):
                await telegram.disconnect(session, stored)