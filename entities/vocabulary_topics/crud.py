from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from core.models import VocabularyTopic, VocabularyWord

from entities.vocabulary_topics.schema import (
    CreateVocabularyTopic,
    UpdateVocabularyTopic
)


async def get_topics(session: AsyncSession, user_id: str) -> list[tuple[VocabularyTopic, int]]:
    statement = (
        select(
            VocabularyTopic,
            func.count(VocabularyWord.id).label("words_count")
        )
        .outerjoin(
            VocabularyWord,
            and_(
                VocabularyWord.topic_id == VocabularyWord.id,
                VocabularyWord.user_id == user_id
            )
        )
        .where(VocabularyTopic.user_id == user_id)
        .group_by(VocabularyTopic.id)
        .order_by(VocabularyTopic.name.asc())
    )

    result = await session.execute(statement)

    return [(topic, words_count) for topic, words_count in result.all()]


async def get_topic_by_id(session: AsyncSession,
                          topic_id: int,
                          user_id: str,
                          for_update: bool = False) -> VocabularyTopic | None:
    statement = select(VocabularyTopic).where(
        VocabularyTopic.id == topic_id, VocabularyTopic.user_id == user_id
    )

    if for_update:
        statement = statement.with_for_update()

    result = await session.execute(statement)
    return result.scalar_one_or_none()


async def get_topic_by_name(session: AsyncSession,
                            name: str,
                            user_id: str,
                            exclude_topic_id: int | None = None) -> VocabularyTopic | None:
    statement = select(VocabularyTopic).where(
        VocabularyTopic.user_id == user_id,
        func.lower(VocabularyTopic.name) == func.lower(name.strip())
    )

    if exclude_topic_id is not None:
        statement = statement.where(VocabularyTopic.id != exclude_topic_id)

    result = await session.execute(statement)
    return result.scalar_one_or_none()


async def get_topic_words_count(session: AsyncSession, topic_id: int, user_id: str) -> int:
    statement = select(func.cound(VocabularyWord.id)).where(
        VocabularyWord.topic_id == topic_id,
        VocabularyWord.user_id == user_id
    )

    result = await session.execute(statement)

    return result.scalar_one()


async def create_topic(session: AsyncSession, user_id: str, data: CreateVocabularyTopic) -> VocabularyTopic:
    topic = VocabularyTopic(user_id=user_id, **data.model_dump())

    session.add(topic)
    await session.flush()

    return topic


async def update_topic(session: AsyncSession, topic: VocabularyTopic, data: UpdateVocabularyTopic) -> VocabularyTopic:
    update_data = data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(topic, field, value)

    await session.flush()

    return topic


async def delete_topic(session: AsyncSession, topic: VocabularyTopic) -> None:
    await session.delete(topic)

    await session.flush()