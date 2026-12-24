from sqlalchemy.ext.asyncio import AsyncSession

from core.models import User, UserNotificationSettings
from core.models.user_notification_settings import NotificationChannel
from entities.user_settings.crud import ensure_user_settings
from entities.user_notifications.schema import (
    CreateUserNotificationSettings,
    UpdateNotificationPreferences
)


async def create_user_notification_settings(
        session: AsyncSession,
        settings_data: list[CreateUserNotificationSettings]
) -> list[UserNotificationSettings]:

    notifications = [UserNotificationSettings(**item.model_dump()) for item in settings_data]

    session.add_all(notifications)
    await session.flush()
    return notifications


async def update_notification_preferences(
        session: AsyncSession,
        user: User,
        data: UpdateNotificationPreferences
) -> None:
    settings = ensure_user_settings(user)

    if data.email_enabled is not None:
        settings.email_enabled = data.email_enabled

    if data.telegram_enabled is not None:
        settings.telegram_enabled = data.telegram_enabled

    rows = {(row.notification_type, row.channel): row for row in user.notification_settings}

    for notification_type, is_enabled in data.notifications.items():
        for channel in NotificationChannel:
            row = rows.get((notification_type, channel))

            if row is None:
                user.notification_settings.append(UserNotificationSettings(
                    notification_type=notification_type,
                    channel=channel,
                    is_enabled=is_enabled,
                ))
            else:
                row.is_enabled = is_enabled

    await session.commit()