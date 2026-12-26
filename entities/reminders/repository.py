from sqlalchemy import select
from sqlalchemy.orm import selectinload

from core.models import User, UserSettings, db_helper


def _recipients():
    return (
        select(User)
        .join(User.settings)
        .options(selectinload(User.settings), selectinload(User.notification_settings))
        .where(
            User.is_active.is_(True),
            User.telegram_chat_id.is_not(None),
            UserSettings.telegram_enabled.is_(True)
        )
    )


async def get_scheduled_users() -> list[User]:
    async with db_helper.session_factory() as session:
        result = await session.scalars(_recipients().where(UserSettings.reminder_time.is_not(None)))
        return list(result)


async def get_recipient(user_id: str) -> User | None:
    async with db_helper.session_factory() as session:
        return await session.scalar(_recipients().where(User.id == user_id))