import json
from datetime import datetime, timezone

from core.redis_config import redis_client
from .constants import RedisPrefix
from core.config import settings


async def create_refresh_session(user_id: str, jti: str, expires_at: datetime) -> None:
    now = datetime.now(timezone.utc)
    ttl = int((expires_at - now).total_seconds())

    if ttl <= 0:
        raise ValueError("Refresh token has expired")

    session_data = {
        "user_id": user_id,
        "jti": jti
    }

    session_key = f"{RedisPrefix.REFRESH_SESSION}{jti}"
    user_sessions_key = f"{RedisPrefix.USER_SESSIONS}{user_id}"

    async with redis_client.pipeline(transaction=True) as pipe:
        pipe.set(session_key, json.dumps(session_data), ex=ttl)
        pipe.sadd(user_sessions_key, jti)
        pipe.expire(
            user_sessions_key,
            settings.jwt.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
        )
        await pipe.execute()


async def consume_refresh_session(user_id: str, jti: str) -> bool:
    session_key = f"{RedisPrefix.REFRESH_SESSION}{jti}"
    user_sessions_key = f"{RedisPrefix.USER_SESSIONS}{user_id}"

    session_data = await redis_client.getdel(session_key)

    if not session_data:
        return False

    try:
        session = json.loads(session_data)
    except (TypeError, json.JSONDecodeError):
        await redis_client.srem(user_sessions_key, jti)
        return False

    await redis_client.srem(user_sessions_key, jti)

    return session.get("user_id") == user_id and session.get("jti") == jti


async def revoke_refresh_session(user_id: str, jti: str) -> None:
    session_key = f"{RedisPrefix.REFRESH_SESSION}{jti}"
    user_sessions_key = f"{RedisPrefix.USER_SESSIONS}{user_id}"

    async with redis_client.pipeline(transaction=True) as pipe:
        pipe.delete(session_key)
        pipe.srem(user_sessions_key, jti)
        await pipe.execute()


async def revoke_all_refresh_sessions(user_id: str) -> None:
    user_sessions_key = f"{RedisPrefix.USER_SESSIONS}{user_id}"

    session_ids = await redis_client.smembers(user_sessions_key)

    if not session_ids:
        return

    async with redis_client.pipeline(transaction=True) as pipe:
        for jti in session_ids:
            pipe.delete(f"{RedisPrefix.REFRESH_SESSION}{jti}")

        pipe.delete(user_sessions_key)
        await pipe.execute()


async def is_refresh_session_active(
    user_id: str,
    jti: str,
) -> bool:
    session_key = f"{RedisPrefix.REFRESH_SESSION}{jti}"
    session_data = await redis_client.get(session_key)

    if not session_data:
        return False

    try:
        session = json.loads(session_data)
    except (TypeError, json.JSONDecodeError):
        return False

    return session.get("user_id") == user_id and session.get("jti") == jti