from sqlalchemy.ext.asyncio import AsyncSession

from core.models import User, UserSettings
from entities.user_settings.schema import CreateUserSettings, UpdateUserSettings


async def create_user_settings(session: AsyncSession, settings_data: CreateUserSettings) -> UserSettings:
    settings = UserSettings(**settings_data.model_dump())

    session.add(settings)
    await session.flush()
    return settings


def ensure_user_settings(user: User) -> UserSettings:
    if user.settings is None:
        user.settings = UserSettings(timezone=user.timezone)

    return user.settings


async def update_user_settings(session: AsyncSession, user: User, data: UpdateUserSettings) -> None:
    settings = ensure_user_settings(user)

    for key, value in data.model_dump(exclude_unset=True).items():
        if value is None and key != "reminder_time":
            continue

        setattr(settings, key, value)

        if key == "timezone":
            user.timezone = value

    await session.commit()