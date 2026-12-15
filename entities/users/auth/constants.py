from enum import StrEnum


class TokenType(StrEnum):
    ACCESS = "access"
    REFRESH = "refresh"


class RedisPrefix:
    REFRESH_SESSION = "auth:refresh:"
    ACCESS_BLACKLIST = "auth:blacklist:"
    USER_SESSIONS = "auth:user_sessions:"
    OTP = "auth:otp:"