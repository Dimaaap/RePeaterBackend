import asyncio
import logging

from bot.client import TelegramClient
from bot.router import dispatch
from bot.texts import COMMANDS

logger = logging.getLogger(__name__)


async def register_commands(client: TelegramClient) -> None:
    try:
        await client.set_commands(COMMANDS["uk"])
        await client.set_commands(COMMANDS["en"], language_code="en")
    except Exception as error:
        logger.warning("Cannot register commands: %s", type(error).__name__)


async def poll(client: TelegramClient) -> None:
    await register_commands(client)
    offset = 0

    while True:
        try:
            updates = await client.get_updates(offset)
        except Exception as error:
            logger.warning("Polling error: %s", type(error).__name__)
            await asyncio.sleep(5)
            continue
        for update in updates:
            offset = update["update_id"] + 1

            try:
                await dispatch(client, update)
            except Exception:
                logger.exception("Update %s failed", update["update_id"])