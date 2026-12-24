from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from entities.users.validators import UserValidationMixin, UserNameValidationMixin, EmailValidationMixin, \
    OtpValidationMixin
from utils.custom_validators.nanoid_string_validator import NanoIdString
from entities.user_settings.schema import UserSettingsSchema
from entities.user_notifications.schema import UserNotificationSettingsSchema


class UserBase(UserValidationMixin, UserNameValidationMixin, EmailValidationMixin, BaseModel):
    username: str = Field(min_length=3, max_length=255)
    email: EmailStr

    first_name: str | None = Field(default=None, max_length=255)
    last_name: str | None = Field(default=None, max_length=255)
    avatar: str | None = Field(default=None, max_length=255)

    timezone: str = "Europe/Kyiv"
    locale: str = "uk"


class CreateUser(UserBase):
    password_hash: str | None = None

    is_active: bool = False
    is_verified: bool = False


class UpdateUser(UserValidationMixin, BaseModel):
    username: str | None = Field(default=None, min_length=3, max_length=255)
    email: EmailStr | None = None

    first_name: str | None = Field(default=None, max_length=255)
    last_name: str | None = Field(default=None, max_length=255)

    avatar: str | None = Field(default=None, max_length=255)

    timezone: str | None = None
    locale: str | None = None


class UpdateUserPartial(UpdateUser):
    ...


class UserSchema(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: NanoIdString
    is_active: bool
    is_verified: bool

    joined_at: datetime
    updated_at: datetime
    last_login_at: datetime | None = None

    full_name: str

    telegram_connected: bool = False
    settings: UserSettingsSchema | None = None
    notification_settings: list[UserNotificationSettingsSchema] = Field(default_factory=list)


class SignupRequest(UserNameValidationMixin, EmailValidationMixin, BaseModel):
    username: str = Field(min_length=3, max_length=255)
    email: EmailStr
    password: str
    first_name: str | None = Field(default=None, max_length=255)
    last_name: str | None = Field(default=None, max_length=255)


class LoginSchema(BaseModel, EmailValidationMixin):
    email: EmailStr
    password: str


class VerifyOTPRequest(EmailValidationMixin, OtpValidationMixin, BaseModel):
    email: EmailStr
    otp: str = Field(min_length=6, max_length=6)


class ForgotPasswordRequest(EmailValidationMixin, BaseModel):
    email: EmailStr


class ResetPasswordRequest(EmailValidationMixin, OtpValidationMixin, BaseModel):
    email: EmailStr
    otp: str = Field(min_length=6, max_length=6)
    new_password: str


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8)


class EmailChangeRequest(BaseModel):
    new_email: EmailStr
    current_password: str

    @field_validator("new_email")
    @classmethod
    def normalize_new_email(cls, value: str) -> str:
        return value.strip().lower()


class EmailChangeConfirm(OtpValidationMixin, BaseModel):
    new_email: EmailStr
    otp: str = Field(min_length=6, max_length=6)

    @field_validator("new_email")
    @classmethod
    def normalize_new_email(cls, value: str) -> str:
        return value.strip().lower()


class DeleteAccountSchema(BaseModel):
    password: str


class ResendOTPRequest(BaseModel, EmailValidationMixin):
    email: EmailStr