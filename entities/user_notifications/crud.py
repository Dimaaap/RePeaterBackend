from sqlalchemy.ext.asyncio import AsyncSession

from core.models import UserNotificationSettings
from entities.user_notifications.schema import CreateUserNotificationSettings


async def create_user_notification_settings(
        session: AsyncSession,
        settings_data: list[CreateUserNotificationSettings]
) -> list[UserNotificationSettings]:

    notifications = [UserNotificationSettings(**item.model_dump()) for item in settings_data]

    session.add_all(notifications)
    await session.flush()
    return notifications