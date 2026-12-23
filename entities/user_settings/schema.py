from datetime import datetime, time

from pydantic import BaseModel, ConfigDict, Field


class UserSettingsBase(BaseModel):
    daily_words_count: int = Field(default=20, ge=1)
    timezone: str
    reminder_time: time | None = None


class CreateUserSettings(UserSettingsBase):
    pass


class UpdateUserSettings(CreateUserSettings):
    timezone: str | None = None
    daily_words_count: int | None = Field(default=None, ge=1)


class UserSettingsSchema(UserSettingsBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: str

    created_at: datetime
    updated_at: datetime