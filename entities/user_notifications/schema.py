from pydantic import BaseModel, ConfigDict

from core.models.user_notification_settings import NotificationType, NotificationChannel


class UserNotificationSettingsBase(BaseModel):
    notification_type: NotificationType
    channel: NotificationChannel
    is_enabled: bool = True


class CreateUserNotificationSettings(UserNotificationSettingsBase):
    ...


class UpdateUserNotificationSettings(CreateUserNotificationSettings):
    notification_type: NotificationType | None = None
    channel: NotificationChannel | None = None
    is_enabled: bool | None = None


class UserNotificationSettingsSchema(UserNotificationSettingsBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: str