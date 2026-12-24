import secrets

from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import settings
from core.models import User
from core.redis_config import redis_client
from entities.users import crud
from entities.user_settings.crud import ensure_user_settings

PREFIX = "telegram:link:"
TTL_SECONDS = 600


async def create_link(user_id: str) -> str:
    token = secrets.token_urlsafe(32)
    await redis_client.set(f"{PREFIX}{token}", user_id, ex=TTL_SECONDS)

    return f"https://t.me/{settings.TELEGRAM_BOT_USERNAME}?start={token}"


async def connect(session: AsyncSession, token: str, chat_id: int) -> bool:
    user_id = await redis_client.getdel(f"{PREFIX}{token}")

    if not user_id:
        return False

    user = await crud.get_user_by_id(session, user_id)

    if user is None or not user.is_active:
        return False

    await session.execute(
        update(User).where(User.telegram_chat_id == chat_id).values(telegram_chat_id=None)
    )

    user.telegram_chat_id = chat_id
    ensure_user_settings(user).telegram_enabled = True
    await session.commit()

    return True


async def disconnect(session: AsyncSession, user: User) -> None:
    user.telegram_chat_id = None
    ensure_user_settings(user).telegram_enabled = False

    await session.commit()