from bot.client import TelegramClient
from bot.handlers import callbacks, commands


async def dispatch(client: TelegramClient, update: dict) -> None:
    if callback := update.get("callback_query"):
        await callbacks.handle(client, callback)
    elif message := update.get("message"):
        await commands.handle(client, message)