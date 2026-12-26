from typing import TYPE_CHECKING
from datetime import date
from enum import Enum

from sqlalchemy import Text, JSON, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base
from .mixins import UserIdMixin, CreatedAtMixin, db_enum

if TYPE_CHECKING:
    from .vocabluary import VocabularyWord


class CefrLevel(str, Enum):
    A1 = "A1"
    A2 = "A2"
    B1 = "B1"
    B2 = "B2"
    C1 = "C1"
    C2 = "C2"


class UserWordOfTheDay(UserIdMixin, CreatedAtMixin, Base):
    __tablename__ = "user_words_of_the_day"
    __table_args__ = (UniqueConstraint("user_id", "words_date", name="uq_word_of_day_user_date"),)

    word_id: Mapped[int] = mapped_column(ForeignKey("vocabulary_words.id", ondelete="CASCADE"))
    word_date: Mapped[date]
    definition_en: Mapped[str | None] = mapped_column(Text)
    definition_uk: Mapped[str | None] = mapped_column(Text)
    part_of_speech: Mapped[str | None] = mapped_column(Text)
    pronunciation: Mapped[str | None] = mapped_column(Text)
    example_en: Mapped[str | None] = mapped_column(Text)
    example_uk: Mapped[str | None] = mapped_column(Text)
    synonyms: Mapped[list[str] | None] = mapped_column(JSON)
    common_phrases: Mapped[list[str] | None] = mapped_column(JSON)
    level: Mapped[CefrLevel | None] = mapped_column(db_enum(CefrLevel, "cefr_level"))

    word: Mapped["VocabularyWord"] = relationship()
    
    def __str__(self) -> str:
        return (f"{self.__class__.__name__}"
                f"(word_date={self.word_date}, definition: en={self.definition_en}, uk={self.definition_uk})")
