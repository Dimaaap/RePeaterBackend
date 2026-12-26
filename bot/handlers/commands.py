import logging
from datetime import datetime

from bot import keyboards, views
from bot.client import TelegramClient
from bot.texts import t
from core.models import db_helper
from entities.user_settings.crud import update_user_settings
from entities.user_settings.schema import UpdateUserSettings
from entities.users import telegram

logger = logging.getLogger(__name__)


async def handle(client: TelegramClient, message: dict) -> None:
    chat = message.get("chat", {})
    parts = message.get("text", "").split()

    if chat.get("type") != "private" or not parts or not parts[0].startswith("/"):
        return

    command, args = parts[0].split("@")[0], parts[1:]
    chat_id = chat["id"]

    async with db_helper.session_factory() as session:
        if command == "/start" and args:
            connected = await telegram.connect(session, args[0], chat_id)
            user = await telegram.get_user_by_chat_id(session, chat_id) if connected else None
            locale = user.locale if user else None
            if user:
                logger.info("Telegram connected", extra={"user_id": user.id})
            else:
                logger.warning("Invalid Telegram link")
            await client.send_message(chat_id, t(locale, "connected" if connected else "bad_link"))
            return
        user = await telegram.get_user_by_chat_id(session, chat_id)

        if user is None:
            await client.send_message(chat_id, t(None, "not_linked"))
            return

        if command in ("/settings", "/time", "/stop", "/help"):
            logger.info("Command received", extra={"user_id": user.id, "command": command})

        if command == "/settings":
            await client.send_message(chat_id, views.settings_text(user), keyboards.main_menu(user))
        elif command == "/time":
            await set_time(client, session, user, args)
        elif command == "/stop":
            await telegram.disconnect(session, user)
            logger.info("Telegram disconnected", extra={"user_id": user.id})
            await client.send_message(chat_id, t(user.locale, "disconnected"))
        else:
            await client.send_message(chat_id, t(user.locale, "help"))


async def set_time(client: TelegramClient, session, user, args: list[str]) -> None:
    try:
        value = datetime.strptime(args[0], "%H:%M").time()
    except (IndexError, ValueError):
        await client.send_message(user.telegram_chat_id, t(user.locale, "time_usage"))
        return

    await update_user_settings(session, user, UpdateUserSettings(reminder_time=value))
    await client.send_message(user.telegram_chat_id, views.settings_text(user),
                              keyboards.main_menu(user))