import asyncio
import logging
import httpx

from bot.client import TelegramClient
from bot.polling import poll
from core.config import settings
from core.logger_config import setup_bot_logging
from core.models import db_helper
from core.redis_config import close_redis
from entities.reminders.scheduler import run_scheduler

logger = logging.getLogger(__name__)


async def main() -> None:
    if not settings.TELEGRAM_BOT_TOKEN:
        raise SystemExit("TELEGRAM_BOT_TOKEN не задано")

    try:
        async with httpx.AsyncClient(timeout=40) as http:
            client = TelegramClient(http, settings.TELEGRAM_BOT_TOKEN)
            logger.info("Bot started")

            async with asyncio.TaskGroup() as tasks:
                tasks.create_task(poll(client))
                tasks.create_task(run_scheduler(client))
    except Exception:
        logger.critical("Bot crashed", exc_info=True)
        raise
    finally:
        logger.info("Bot stopped")
        await close_redis()
        await db_helper.engine.dispose()

if __name__ == "__main__":
    setup_bot_logging()
    asyncio.run(main())