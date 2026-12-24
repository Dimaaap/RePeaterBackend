import os
from datetime import time, datetime
from typing import TYPE_CHECKING

from sqlalchemy import Integer, String, Time, Boolean, DateTime, ForeignKey, func, true, false
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.models.base import Base

if TYPE_CHECKING:
    from .users import User


class UserSettings(Base):
    __tablename__ = 'user_settings'

    user_id: Mapped[str] = mapped_column(String(int(os.getenv("NANOID_KEY_SIZE"))),
                                         ForeignKey("users.id", ondelete="CASCADE"),
                                         unique=True, nullable=False)
    daily_words_count: Mapped[int] = mapped_column(Integer, nullable=False, default=20, server_default="20")
    timezone: Mapped[str] = mapped_column(String(100),
                                          nullable=False,
                                          default="Europe/Kyiv",
                                          server_default="Europe/Kyiv")
    reminder_time: Mapped[time | None] = mapped_column(Time, nullable=True, default=None)

    email_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=true())
    telegram_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default=false())
    review_mode: Mapped[str] = mapped_column(String(20), nullable=False, default="smart", server_default="smart")
    translation_direction: Mapped[str] = mapped_column(String(10), nullable=False,
                                                       default="en_uk", server_default="en_uk")
    reminder_frequency: Mapped[str] = mapped_column(String(20), nullable=False, default="daily", server_default="daily")

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(),
                                                 onupdate=func.now(), nullable=False)

    user: Mapped["User"] = relationship(back_populates="settings")

    def __str__(self) -> str:
        return f"{self.__class__.__name__}(user_id={self.user_id}, daily_words_count={self.daily_words_count})"