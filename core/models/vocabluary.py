from datetime import datetime

from sqlalchemy import String, Text, DateTime, UniqueConstraint, true
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base
from .mixins import UserIdMixin, TimestampMixin


class VocabularyWord(UserIdMixin, TimestampMixin, Base):
    __tablename__ = "vocabulary_words"
    __table_args__ = (UniqueConstraint("user_id", "word", name="uq_vocabulary_user_word"),)

    word: Mapped[str] = mapped_column(String(255))
    translation: Mapped[str] = mapped_column(String(255))
    example: Mapped[str | None] = mapped_column(Text)
    notes: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(default=True, server_default=true())

    next_review_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), index=True)
    last_review_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    interval_days: Mapped[int] = mapped_column(default=0, server_default="0")
    correct_count: Mapped[int] = mapped_column(default=0, server_default="0")
    wrong_count: Mapped[int] = mapped_column(default=0, server_default="0")

    def __str__(self) -> str:
        return f"{self.__class__.__name__}(word={self.word}, translation={self.translation})"