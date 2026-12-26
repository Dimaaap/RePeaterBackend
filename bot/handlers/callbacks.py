from datetime import time
import logging

from bot import keyboards, views
from bot.client import TelegramClient, TelegramError
from bot.texts import t
from core.models import db_helper
from entities.reminders import snooze
from entities.user_settings.crud import ensure_user_settings, update_user_settings
from entities.user_settings.schema import UpdateUserSettings
from entities.users import telegram

SUBMENUS = {
    "time": keyboards.time_menu,
    "freq": keyboards.frequency_menu,
    "count": keyboards.count_menu,
}

logger = logging.getLogger(__name__)


def parse_change(action: str, value: str) -> UpdateUserSettings | None:
    if action == "time" and value in keyboards.TIMES:
        return UpdateUserSettings(reminder_time=time.fromisoformat(value))
    if action == "freq" and value in keyboards.FREQUENCIES:
        return UpdateUserSettings(reminder_frequency=value)
    if action == "count" and value in map(str, keyboards.WORD_COUNTS):
        return UpdateUserSettings(daily_words_count=int(value))

    return None


async def handle(client: TelegramClient, callback: dict) -> None:
    message = callback.get("message", {})
    chat = message.get("chat", {})
    action, _, value = callback.get("data", "").partition("|")
    notice = ""

    try:
        if chat.get("type") != "private":
            return

        async with db_helper.session_factory() as session:
            user = await telegram.get_user_by_chat_id(session, chat["id"])

            if user is None:
                notice = t(None, "not_linked")
                return

            if action == "snooze":
                await snooze.schedule(user.id)
                logger.info("Reminder snoozed", extra={"user_id": user.id})
                notice = t(user.locale, "snoozed")
                return

            keyboard = None

            if action == "toggle":
                prefs = ensure_user_settings(user)
                prefs.telegram_enabled = not prefs.telegram_enabled
                await session.commit()
                logger.info("Reminders toggled", extra={"user_id": user.id, "enabled": prefs.telegram_enabled})

            elif change := parse_change(action, value):
                await update_user_settings(session, user, change)
                logger.info("Settings changed", extra={"user_id": user.id, "setting": action})
            elif action in SUBMENUS and not value:
                keyboard = SUBMENUS[action](user.locale)
            elif action != "menu":
                return

            try:
                await client.edit_message(chat["id"], message["message_id"],
                                          views.settings_text(user),
                                          keyboard or keyboards.main_menu(user))
            except TelegramError as error:
                if error.status_code != 400:
                    raise
    finally:
        await client.answer_callback(callback["id"], notice)