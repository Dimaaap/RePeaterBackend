from enum import Enum
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import String, Text, DateTime, UniqueConstraint, ForeignKey, true, false
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base
from .mixins import UserIdMixin, TimestampMixin, db_enum

if TYPE_CHECKING:
    from .vocabulary_topics import VocabularyTopic


class VocabularyWordStatus(str, Enum):
    NEW = "new"
    LEARNING = "learning"
    LEARNED = "learned"


class VocabularyEnrichmentStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class VocabularyWord(UserIdMixin, TimestampMixin, Base):
    __tablename__ = "vocabulary_words"
    __table_args__ = (UniqueConstraint("user_id", "word", name="uq_vocabulary_user_word"),)

    topic_id: Mapped[int | None] = mapped_column(
        ForeignKey("vocabulary_topics.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    word: Mapped[str] = mapped_column(String(255))
    translation: Mapped[str] = mapped_column(String(255))
    transcription: Mapped[str | None] = mapped_column(String(255))

    example: Mapped[str | None] = mapped_column(Text)
    example_translation: Mapped[str | None] = mapped_column(Text)
    definition: Mapped[str | None] = mapped_column(Text)
    part_of_speech: Mapped[str] = mapped_column(String(100))

    enrichment_status: Mapped[VocabularyEnrichmentStatus] = mapped_column(
        db_enum(VocabularyEnrichmentStatus, "vocabulary_enrichment_status"),
        default=VocabularyEnrichmentStatus.PENDING,
        server_default=VocabularyEnrichmentStatus.PENDING.value,
        nullable=False,
        index=True
    )
    enrichment_version: Mapped[int] = mapped_column(default=1, server_default="1", nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)

    status: Mapped[VocabularyWordStatus] = mapped_column(db_enum(VocabularyWordStatus, "vocabulary_word_status"),
                                                         default=VocabularyWordStatus.NEW,
                                                         server_default=VocabularyWordStatus.NEW.value,
                                                         nullable=False)
    is_active: Mapped[bool] = mapped_column(default=True, server_default=true())
    is_favorite: Mapped[bool] = mapped_column(default=False, server_default=false())

    next_review_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), index=True)
    last_review_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    interval_days: Mapped[int] = mapped_column(default=0, server_default="0")
    correct_count: Mapped[int] = mapped_column(default=0, server_default="0")
    wrong_count: Mapped[int] = mapped_column(default=0, server_default="0")

    topic: Mapped["VocabularyTopic | None"] = relationship(back_populates="words")

    def __str__(self) -> str:
        return f"{self.__class__.__name__}(word={self.word}, translation={self.translation})"