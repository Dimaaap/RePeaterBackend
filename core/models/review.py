from typing import TYPE_CHECKING
from datetime import date, datetime
from enum import Enum

from sqlalchemy import DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base
from .mixins import UserIdMixin, CreatedAtMixin, db_enum

if TYPE_CHECKING:
    from .review_session_word import ReviewSessionWord


class SessionStatus(str, Enum):
    PLANNED = "planned"
    STARTED = "started"
    NOT_FINISHED = "not_finished"
    FINISHED = "finished"



class ReviewSession(UserIdMixin, CreatedAtMixin, Base):
    __tablename__ = "review_sessions"

    session_date: Mapped[date]
    planned_words_count: Mapped[int]
    completed_words_count: Mapped[int] = mapped_column(default=0, server_default="0")
    status: Mapped[SessionStatus] = mapped_column(
        db_enum(SessionStatus, "review_session_status"),
        default=SessionStatus.PLANNED, server_default=SessionStatus.PLANNED.value
    )

    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    words: Mapped[list["ReviewSessionWord"]] = relationship(
        back_populates="session", cascade="all, delete-orphan",
        passive_deletes=True, order_by="ReviewSessionWord.position"
    )

    def __str__(self) -> str:
        return (f"{self.__class__.__name__}"
                f"(session_date={self.session_date}, planned_words_count={self.planned_words_count}, "
                f"completed_words_count={self.completed_words_count})")