import os
from datetime import datetime

from sqlalchemy import String, ForeignKey, DateTime, Enum, func
from sqlalchemy.orm import Mapped, mapped_column


def db_enum(enum_class, name: str) -> Enum:
    return Enum(enum_class, name=name, values_callable=lambda e: [item.value for item in e])


class UserIdMixin:
    __abstract__ = True

    user_id: Mapped[str] = mapped_column(String(int(os.getenv("NANOID_KEY_SIZE"))),
                                         ForeignKey('users.id', ondelete="CASCADE"),
                                         nullable=False, index=True)


class CreatedAtMixin:
    __abstract__ = True

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),
                                                 server_default=func.now(), nullable=False)


class TimestampMixin(CreatedAtMixin):
    __abstract__ = True

    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(),
                                                 onupdate=func.now(), nullable=False)