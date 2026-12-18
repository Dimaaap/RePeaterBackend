import os
from enum import Enum
from typing import TYPE_CHECKING

from sqlalchemy import String, Boolean, ForeignKey, Enum as SQLAlchemyEnum, UniqueConstraint, true
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.models.base import Base

if TYPE_CHECKING:
    from .users import User


class NotificationType(str, Enum):
    DAILY = "daily"
    STREAK = "streak"
    ACHIEVEMENT = "achievement"
    DAILY_GOAL = "daily_goal"
    WORD_OF_THE_DAY = "word_of_the_day"


class NotificationChannel(str, Enum):
    EMAIL = "email"
    TELEGRAM = "telegram"


class UserNotificationSettings(Base):
    __tablename__ = "user_notification_settings"

    __table_args__ = (
        UniqueConstraint(
            "user_id", "notification_type", "channel",
            name="uq_user_notification_type_channel"
        ),
    )

    user_id: Mapped[str] = mapped_column(String(int(os.getenv("NANOID_KEY_SIZE"))),
                                         ForeignKey("users.id", ondelete="CASCADE"),
                                         nullable=False)

    notification_type: Mapped[NotificationType] = mapped_column(
        SQLAlchemyEnum(NotificationType, name="notification_type", native_enum=True,
                       values_callable=lambda enum: [item.value for item in enum]),
        nullable=False
    )

    channel: Mapped[NotificationChannel] = mapped_column(
        SQLAlchemyEnum(NotificationChannel, name="notification_channel", native_enum=True,
                       values_callable=lambda enum: [item.value for item in enum]),
        nullable=False
    )

    is_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=true())

    user: Mapped["User"] = relationship(back_populates="notification_settings")