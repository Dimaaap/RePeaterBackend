
from urllib.parse import quote_plus

from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class RedisSettings(BaseModel):
    REDIS_HOST: str
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: str | None = None
    REDIS_DB: int = 0

    @property
    def redis_url(self) -> str:
        auth = (
            f":{quote_plus(self.REDIS_PASSWORD)}@"
            if self.REDIS_PASSWORD
            else ""
        )

        return (
            f"redis://{auth}"
            f"{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
        )


class JWTSettings(BaseModel):
    JWT_SECRET_KEY: str
    JWT_ALGORITHMS: str = "HS256"

    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    COOKIE_SECURE: bool = False
    COOKIE_SAMESITE: str = "lax"


class SMTPSettings(BaseModel):
    SMTP_HOST: str
    SMTP_PORT: int = 587
    SMTP_USERNAME: str
    SMTP_PASSWORD: str
    SMTP_MAIL_FROM: str

    SMTP_STARTTLS: bool = True
    SMTP_SSL_BF: bool = False
    SMTP_TLS: bool = True
    SMTP_USE_CREDENTIALS: bool = True
    SMTP_VALIDATE_CERTS: bool = True


class OTPSettings(BaseModel):
    OTP_SECRET: str
    OTP_EXPIRE_SECONDS: int = 300
    OTP_RESEND_COOLDOWN: int = 60
    OTP_MAX_ATTEMPTS: int = 5


class Settings(BaseSettings):

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    DB_USER: str
    DB_PASSWORD: str
    DB_HOST: str
    DB_NAME: str

    PROGRAM_MODE: str = "0"

    # Redis
    REDIS_HOST: str
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: str | None = None
    REDIS_DB: int = 0

    # JWT
    JWT_SECRET_KEY: str
    JWT_ALGORITHMS: str = "HS256"

    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    COOKIE_SECURE: bool = False
    COOKIE_SAMESITE: str = "lax"

    # SMTP
    SMTP_HOST: str
    SMTP_PORT: int = 587
    SMTP_USERNAME: str
    SMTP_PASSWORD: str
    SMTP_MAIL_FROM: str

    SMTP_STARTTLS: bool = True
    SMTP_SSL_BF: bool = False
    SMTP_TLS: bool = True
    SMTP_USE_CREDENTIALS: bool = True
    SMTP_VALIDATE_CERTS: bool = True

    # OTP
    OTP_SECRET: str
    OTP_EXPIRE_SECONDS: int = 300
    OTP_RESEND_COOLDOWN: int = 60
    OTP_MAX_ATTEMPTS: int = 5

    # TELEGRAM
    TELEGRAM_BOT_TOKEN: str = ""
    TELEGRAM_BOT_USERNAME: str = ""

    @property
    def db_url(self) -> str:
        user = quote_plus(self.DB_USER)
        password = quote_plus(self.DB_PASSWORD)

        return (
            f"postgresql+asyncpg://{user}:{password}"
            f"@{self.DB_HOST}/{self.DB_NAME}"
        )

    @property
    def echo(self) -> bool:
        return self.PROGRAM_MODE == "1"

    @property
    def redis(self) -> RedisSettings:
        return RedisSettings(
            REDIS_HOST=self.REDIS_HOST,
            REDIS_PORT=self.REDIS_PORT,
            REDIS_PASSWORD=self.REDIS_PASSWORD,
            REDIS_DB=self.REDIS_DB,
        )

    @property
    def jwt(self) -> JWTSettings:
        return JWTSettings(
            JWT_SECRET_KEY=self.JWT_SECRET_KEY,
            JWT_ALGORITHMS=self.JWT_ALGORITHMS,
            ACCESS_TOKEN_EXPIRE_MINUTES=self.ACCESS_TOKEN_EXPIRE_MINUTES,
            REFRESH_TOKEN_EXPIRE_DAYS=self.REFRESH_TOKEN_EXPIRE_DAYS,
            COOKIE_SECURE=self.COOKIE_SECURE,
            COOKIE_SAMESITE=self.COOKIE_SAMESITE,
        )

    @property
    def smtp(self) -> SMTPSettings:
        return SMTPSettings(
            SMTP_HOST=self.SMTP_HOST,
            SMTP_PORT=self.SMTP_PORT,
            SMTP_USERNAME=self.SMTP_USERNAME,
            SMTP_PASSWORD=self.SMTP_PASSWORD,
            SMTP_MAIL_FROM=self.SMTP_MAIL_FROM,
            SMTP_STARTTLS=self.SMTP_STARTTLS,
            SMTP_SSL_BF=self.SMTP_SSL_BF,
            SMTP_TLS=self.SMTP_TLS,
            SMTP_USE_CREDENTIALS=self.SMTP_USE_CREDENTIALS,
            SMTP_VALIDATE_CERTS=self.SMTP_VALIDATE_CERTS,
        )

    @property
    def otp(self) -> OTPSettings:
        return OTPSettings(
            OTP_SECRET=self.OTP_SECRET,
            OTP_EXPIRE_SECONDS=self.OTP_EXPIRE_SECONDS,
            OTP_RESEND_COOLDOWN=self.OTP_RESEND_COOLDOWN,
            OTP_MAX_ATTEMPTS=self.OTP_MAX_ATTEMPTS,
        )


settings = Settings()
