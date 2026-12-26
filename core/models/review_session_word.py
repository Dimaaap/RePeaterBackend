from typing import TYPE_CHECKING
from datetime import datetime
from enum import Enum

from sqlalchemy import UniqueConstraint, ForeignKey, Text, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base
from .mixins import db_enum

if TYPE_CHECKING:
    from .review import ReviewSession
    from .vocabluary import VocabularyWord

class Direction(str, Enum):
    UKR_ENG = "ukr-eng"
    ENG_UKR = "eng-ukr"


class AnswerMode(str, Enum):
    TYPED = "typed"
    KNOWN = "known"
    REVEALED = "revealed"


class ReviewWordStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    SKIPPED = "skipped"


class ReviewSessionWord(Base):
    __tablename__ = "review_session_words"
    __table_args__ = (
        UniqueConstraint("session_id", "word_id", name="uq_session_word"),
        UniqueConstraint("session_id", "position", name="uq_session_position")
    )

    session_id: Mapped[int] = mapped_column(ForeignKey("review_sessions.id", ondelete="CASCADE"))
    word_id: Mapped[int] = mapped_column(ForeignKey("vocabulary_words.id", ondelete="CASCADE"), index=True)

    position: Mapped[int]
    direction: Mapped[Direction] = mapped_column(db_enum(Direction, "review_direction"))
    answer: Mapped[str | None] = mapped_column(Text)
    answer_mode: Mapped[AnswerMode | None] = mapped_column(db_enum(AnswerMode, "answer_mode"))
    is_correct: Mapped[bool | None]

    status: Mapped[ReviewWordStatus] = mapped_column(
        db_enum(ReviewWordStatus, "review_word_status"),
        default=ReviewWordStatus.PENDING, server_default=ReviewWordStatus.PENDING.value
    )

    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    session: Mapped["ReviewSession"] = relationship(back_populates="words")
    word: Mapped["VocabularyWord"] = relationship()

    def __str__(self) -> str:
        return f"{self.__class__.__name__}(position={self.position}, direction={self.direction}, answer={self.answer})"