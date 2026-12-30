from contextlib import asynccontextmanager

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from core.models import VocabularyWord
from core.models.vocabluary import VocabularyWordStatus

from entities.vocabulary import crud
from entities.vocabulary.schema import CreateVocabularyWord, UpdateVocabularyWord
from entities.vocabulary_topics import crud as vocabulary_topics_crud

class VocabularyWordNotFoundError(Exception):
    ...


class VocabularyTopicNotFoundError(Exception):
    ...


class VocabularyWordAlreadyError(Exception):
    ...


class VocabularyService:

    @staticmethod
    @asynccontextmanager
    async def _transaction(session: AsyncSession):
        try:
            yield

            await session.commit()
        except IntegrityError as error:
            await session.rollback()

            sqlstate = getattr(error.orig, "sqlstate", None)

            if sqlstate == "23505":
                raise VocabularyWordAlreadyError("This word already exists in your vocabulary") from error

            if sqlstate == "23503":
                raise VocabularyTopicNotFoundError("Vocabulary topic not found") from error

            raise
        except Exception:
            await session.rollback()
            raise

    @staticmethod
    async def _validate_topic(session: AsyncSession, topic_id: int | None, user_id: str) -> None:
        if topic_id is None:
            return

        topic = await vocabulary_topics_crud.get_topic_by_id(session, topic_id, user_id)

        if topic is None:
            raise VocabularyTopicNotFoundError("Vocabulary topic not found")


    @staticmethod
    async def _validate_word_uniqueness(session: AsyncSession, word: str,
                                        user_id: str, exclude_word_id: int | None = None) -> None:
        existing_word = await crud.get_word_by_name(session, word, user_id, exclude_word_id)

        if existing_word is not None:
            raise VocabularyWordAlreadyError("Vocabulary word already exists")

    @staticmethod
    async def get_words(session: AsyncSession, user_id: str, topic_id: int | None = None,
                        word_status: VocabularyWordStatus | None = None, is_favorite: bool | None = None,
                        is_active: bool | None = None, search: str | None = None,
                        without_topic: bool = False) -> list[VocabularyWord]:
        return await crud.get_words(
            session=session,
            user_id=user_id,
            topic_id=topic_id,
            word_status=word_status,
            is_favorite=is_favorite,
            is_active=is_active,
            search=search,
            without_topic=without_topic
        )

    @staticmethod
    async def get_word_by_id(
            session: AsyncSession,
            word_id: int,
            user_id: str,
            for_update: bool = False,
    ) -> VocabularyWord:
        word = await crud.get_word_by_id(
            session=session,
            word_id=word_id,
            user_id=user_id,
            for_update=for_update
        )

        if word is None:
            raise VocabularyWordNotFoundError(
                "Vocabulary word not found"
            )

        return word

    async def create_word(
            self,
            session: AsyncSession,
            user_id: str,
            data: CreateVocabularyWord,
    ) -> VocabularyWord:
        async with self._transaction(session):
            await self._validate_topic(
                session=session,
                topic_id=data.topic_id,
                user_id=user_id
            )

            await self._validate_word_uniqueness(
                session=session,
                word=data.word,
                user_id=user_id
            )

            word = await crud.create_word(
                session=session,
                user_id=user_id,
                data=data
            )

        await session.refresh(word)

        return word

    async def update_word(
            self,
            session: AsyncSession,
            word_id: int,
            user_id: str,
            data: UpdateVocabularyWord,
    ) -> VocabularyWord:
        async with self._transaction(session):
            word = await self.get_word_by_id(
                session=session,
                word_id=word_id,
                user_id=user_id,
                for_update=True
            )

            if "topic_id" in data.model_fields_set:
                await self._validate_topic(
                    session=session,
                    topic_id=data.topic_id,
                    user_id=user_id
                )

            if data.word is not None and data.word != word.word:
                await self._validate_word_uniqueness(
                    session=session,
                    word=data.word,
                    user_id=user_id,
                    exclude_word_id=word.id
                )

            word = await crud.update_word(
                session=session,
                word=word,
                data=data
            )

        await session.refresh(word)

        return word

    async def delete_word(
            self,
            session: AsyncSession,
            word_id: int,
            user_id: str,
    ) -> None:
        async with self._transaction(session):
            word = await self.get_word_by_id(
                session=session,
                word_id=word_id,
                user_id=user_id,
                for_update=True
            )

            await crud.delete_word(
                session=session,
                word=word
            )

    async def toggle_favorite(
            self,
            session: AsyncSession,
            word_id: int,
            user_id: str,
    ) -> VocabularyWord:
        async with self._transaction(session):
            word = await self.get_word_by_id(
                session=session,
                word_id=word_id,
                user_id=user_id,
                for_update=True
            )

            word = await crud.toggle_favorite(
                session=session,
                word=word
            )

        await session.refresh(word)

        return word

vocabulary_service = VocabularyService()
