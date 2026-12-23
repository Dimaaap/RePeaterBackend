from sqlalchemy.ext.asyncio import AsyncSession

from core.models import UserSettings
from entities.user_settings.schema import CreateUserSettings


async def create_user_settings(session: AsyncSession, settings_data: CreateUserSettings) -> UserSettings:
    settings = UserSettings(**settings_data.model_dump())

    session.add(settings)
    await session.flush()
    return settings