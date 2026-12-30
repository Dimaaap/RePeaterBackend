from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession

from core.models import VocabularyWord
from core.models.vocabluary import VocabularyWordStatus
from entities.vocabulary.schema import (CreateVocabularyWord, UpdateVocabularyWord)


async def get_words(session: AsyncSession, user_id: str, topic_id: int | None = None,
                    word_status: VocabularyWordStatus | None = None, is_favorite: bool | None = None,
                    is_active: bool | None = None, search: str | None = None,
                    without_topic: bool = False) -> list[VocabularyWord]:
    statement = select(VocabularyWord).where(VocabularyWord.user_id == user_id)

    if topic_id is not None:
        statement = statement.where(VocabularyWord.topic_id == topic_id)

    if without_topic:
        statement = statement.where(VocabularyWord.topic_id.is_(None))

    if word_status is not None:
        statement = statement.where(VocabularyWord.status == word_status)

    if is_favorite is not None:
        statement = statement.where(VocabularyWord.is_favorite == is_favorite)

    if is_active is not None:
        statement = statement.where(VocabularyWord.is_active == is_active)

    if search and search.strip():
        search_value = search.strip()

        statement = statement.where(
            or_(
                VocabularyWord.word.icontains(search_value, autoescape=False),
                VocabularyWord.translation.icontains(search_value, autoescape=False)
            )
        )

    statement = statement.order_by(
        VocabularyWord.created_at.desc(),
        VocabularyWord.id.desc()
    )

    result = await session.execute(statement)

    return list(result.scalars().all())


async def get_word_by_id(
        session: AsyncSession,
        word_id: int,
        user_id: str,
        for_update: bool = False,
) -> VocabularyWord | None:
    statement = select(VocabularyWord).where(
        VocabularyWord.id == word_id,
        VocabularyWord.user_id == user_id
    )

    if for_update:
        statement = statement.with_for_update()

    result = await session.execute(statement)

    return result.scalar_one_or_none()


async def get_word_by_name(
        session: AsyncSession,
        word: str,
        user_id: str,
        exclude_word_id: int | None = None,
) -> VocabularyWord | None:
    statement = select(VocabularyWord).where(
        VocabularyWord.user_id == user_id,
        func.lower(VocabularyWord.word) == func.lower(word.strip())
    )

    if exclude_word_id is not None:
        statement = statement.where(
            VocabularyWord.id != exclude_word_id
        )

    statement = statement.limit(1)

    result = await session.execute(statement)

    return result.scalar_one_or_none()


async def create_word(
        session: AsyncSession,
        user_id: str,
        data: CreateVocabularyWord,
) -> VocabularyWord:
    word = VocabularyWord(
        user_id=user_id,
        **data.model_dump()
    )

    session.add(word)

    await session.flush()

    return word


async def update_word(
        session: AsyncSession,
        word: VocabularyWord,
        data: UpdateVocabularyWord,
) -> VocabularyWord:
    update_data = data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(word, field, value)

    await session.flush()

    return word


async def delete_word(
        session: AsyncSession,
        word: VocabularyWord,
) -> None:
    await session.delete(word)

    await session.flush()


async def toggle_favorite(
        session: AsyncSession,
        word: VocabularyWord,
) -> VocabularyWord:
    word.is_favorite = not word.is_favorite

    await session.flush()

    return word