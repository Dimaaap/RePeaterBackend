from enum import Enum

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base
from .mixins import CreatedAtMixin, db_enum


class ConditionType(str, Enum):
    WORDS_ADDED = "words_added"
    WORDS_REVIEWED = "words_reviewed"
    STREAK_DAYS = "streak_days"
    SESSION_FINISHED = "sessions_finished"


class Achievement(CreatedAtMixin, Base):
    __tablename__ = "achievements"

    code: Mapped[str] = mapped_column(String(50), unique=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    description: Mapped[str | None] = mapped_column(Text)

    icon: Mapped[str | None] = mapped_column(String(100))
    condition_type: Mapped[ConditionType] = mapped_column(db_enum(ConditionType, "condition_type"))
    condition_value: Mapped[int]