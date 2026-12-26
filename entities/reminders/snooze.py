import time

from core.redis_config import redis_client

KEY = "reminder:snoozed"
DELAY_SECONDS = 3_600


async def schedule(user_id: str, delay: int = DELAY_SECONDS) -> None:
    await redis_client.zadd(KEY, { user_id: time.time() + delay })


async def pop_due() -> list[str]:
    due = await redis_client.zrangebyscore(KEY, 0, time.time())

    return [user_id for user_id in due if await redis_client.zrem(KEY, user_id)]