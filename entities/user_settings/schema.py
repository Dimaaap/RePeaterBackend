from typing import Literal
from entities.users.validators import UserValidationMixin

from datetime import datetime, time

from pydantic import BaseModel, ConfigDict, Field

ReviewMode = Literal["smart", "random"]
TranslationDirection = Literal["en_uk", "uk_en", "both"]
ReminderFrequency = Literal["daily", "weekdays", "every_other_day", "weekly"]


class UserSettingsBase(BaseModel):
    daily_words_count: int = Field(default=20, ge=1)
    timezone: str
    reminder_time: time | None = None
    reminder_frequency: ReminderFrequency = "daily"

    review_mode: ReviewMode = "smart"
    translation_direction: TranslationDirection = "en_uk"


class CreateUserSettings(UserSettingsBase):
    pass


class UpdateUserSettings(UserValidationMixin, BaseModel):
    daily_words_count: int | None = Field(default=None, ge=1, le=500)
    timezone: str | None = Field(default=None, max_length=100)
    reminder_time: time | None = None
    review_mode: ReviewMode | None = None
    translation_direction: TranslationDirection | None = None
    reminder_frequency: ReminderFrequency | None = None


class UserSettingsSchema(UserSettingsBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: str

    email_enabled: bool
    telegram_enabled: bool

    created_at: datetime
    updated_at: datetime