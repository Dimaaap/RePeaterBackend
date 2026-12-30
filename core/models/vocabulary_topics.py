from typing import TYPE_CHECKING

from sqlalchemy import String, Index, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base
from .mixins import UserIdMixin, TimestampMixin

if TYPE_CHECKING:
    from .vocabluary import VocabularyWord


class VocabularyTopic(UserIdMixin, TimestampMixin, Base):
    __tablename__ = "vocabulary_topics"

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    words: Mapped[list["VocabularyWord"]] = relationship(back_populates="topic", passive_deletes=True)

    def __str__(self) -> str:
        return f"{self.__class__.__name__}(name={self.name})"


Index(
    "uq_topic_user_name",
    VocabularyTopic.user_id,
    func.lower(VocabularyTopic.name),
    unique=True
)