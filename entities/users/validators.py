from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import field_validator


class UserValidationMixin:

    @field_validator("timezone")
    @classmethod
    def validate_timezone(cls, value: str | None) -> str | None:
        if value is not None:
            try:
                ZoneInfo(value)
            except (ZoneInfoNotFoundError, ValueError):
                raise ValueError("Invalid timezone")

        return value

    @field_validator("locale")
    @classmethod
    def validate_locale(cls, value: str | None) -> str | None:
        if value is not None and value not in {"uk", "en"}:
            raise ValueError("Unsupported locale")

        return value
