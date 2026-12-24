from pydantic import BaseModel, ConfigDict, Field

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


class UpdateNotificationSettings(BaseModel):
    email_enabled: bool
    telegram_enabled: bool

    notifications: dict[NotificationType, bool]


class UpdateNotificationPreferences(BaseModel):
    email_enabled: bool | None = None
    telegram_enabled: bool | None = None
    notifications: dict[NotificationType, bool] = Field(default_factory=dict)