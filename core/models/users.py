import os
from typing import TYPE_CHECKING
from datetime import datetime

from dotenv import load_dotenv
from sqlalchemy import String, Boolean, BigInteger, DateTime, func, false
from sqlalchemy.orm import Mapped, mapped_column, relationship

from utils.generate_nanoid import generate_nanoid
from .base import BaseWithoutId

if TYPE_CHECKING:
    from .user_settings import UserSettings
    from .user_notification_settings import UserNotificationSettings

load_dotenv()


class User(BaseWithoutId):
    id: Mapped[str] = mapped_column(
        String(int(os.getenv("NANOID_KEY_SIZE"))),
        primary_key=True,
        default=generate_nanoid
    )
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    username: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)

    password_hash: Mapped[str] = mapped_column(String(255), nullable=True)
    avatar: Mapped[str] = mapped_column(String(255), nullable=True, default=None)

    first_name: Mapped[str] = mapped_column(String(255), nullable=True, default=None)
    last_name: Mapped[str] = mapped_column(String(255), nullable=True, default=None)

    is_active: Mapped[bool] = mapped_column(Boolean, default=False, server_default=false())
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, server_default=false())

    timezone: Mapped[str] = mapped_column(String(100), nullable=False,
                                          default="Europe/Kyiv", server_default="Europe/Kyiv")
    locale: Mapped[str] = mapped_column(String(10), nullable=False, default="uk", server_default="uk")

    telegram_chat_id: Mapped[int | None] = mapped_column(BigInteger, unique=True, nullable=True)

    joined_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),
                                                server_default=func.now(),
                                                nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(),
                                                 onupdate=func.now(), nullable=False)
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True, default=None)

    settings: Mapped["UserSettings"] = relationship(back_populates="user", uselist=False, cascade="all, delete-orphan",
                                                    passive_deletes=True)
    notification_settings: Mapped[list["UserNotificationSettings"]] = relationship(back_populates="user",
                                                                                   cascade="all, delete-orphan",
                                                                                   passive_deletes=True)

    @property
    def full_name(self) -> str:
        return f"{self.first_name or ''} {self.last_name or ''}".strip()

    @property
    def telegram_connected(self) -> bool:
        return self.telegram_chat_id is not None


    def __str__(self) -> str:
        return f"{self.__class__.__name__}(username={self.username}, full_name={self.full_name})"