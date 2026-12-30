from contextlib import asynccontextmanager

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from core.models import VocabularyTopic

from entities.vocabulary_topics import crud
from entities.vocabulary_topics.schema import (
    CreateVocabularyTopic, UpdateVocabularyTopic,
    VocabularyTopicSchema
)


class VocabularyTopicNotFoundError(Exception):
    ...


class VocabularyTopicAlreadyExistsError(Exception):
    ...


class VocabularyTopicService:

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
                raise VocabularyTopicAlreadyExistsError("A topic with this name already exists") from error

            raise

        except Exception:
            await session.rollback()
            raise

    @staticmethod
    def _build_topic_schema(
            topic: VocabularyTopic,
            words_count: int = 0
    ) -> VocabularyTopicSchema:
        return VocabularyTopicSchema(
            id=topic.id,
            name=topic.name,
            words_count=words_count,
            created_at=topic.created_at,
            updated_at=topic.updated_at
        )

    @staticmethod
    async def _validate_topic_uniqueness(
            session: AsyncSession, name: str, user_id: str, exclude_topic_id: int | None = None
    ) -> None:
        existing_topic = await crud.get_topic_by_name(session, name, user_id, exclude_topic_id)

        if existing_topic is not None:
            raise VocabularyTopicAlreadyExistsError("A topic with this name already exists")

    @staticmethod
    async def _get_topic_or_raise(session: AsyncSession,
                                  topic_id: int,
                                  user_id: str,
                                  for_update: bool = False) -> VocabularyTopic:
        topic = await crud.get_topic_by_id(session, topic_id, user_id, for_update)

        if topic is None:
            raise VocabularyTopicNotFoundError("Vocabulary topic was not found")

        return topic

    async def get_topics(self, session: AsyncSession, user_id: str) -> list[VocabularyTopicSchema]:
        topics = await crud.get_topics(session, user_id)

        return [
            self._build_topic_schema(topic, words_count) for topic, words_count in topics
        ]

    async def get_topic_by_id(self, session: AsyncSession, topic_id: int, user_id: str) -> VocabularyTopicSchema:
        topic = await self._get_topic_or_raise(session, topic_id, user_id)

        words_count = await crud.get_topic_words_count(session, topic.id, user_id)

        return self._build_topic_schema(topic, words_count)

    async def create_topic(self,
                           session: AsyncSession,
                           user_id: str,
                           data: CreateVocabularyTopic) -> VocabularyTopicSchema:
        async with self._transaction(session):
            await self._validate_topic_uniqueness(session, data.name, user_id)

            topic = await crud.create_topic(session, user_id, data)

            await session.refresh(topic)
            result = self._build_topic_schema(topic, 0)

        return result

    async def update_topic(self,
                           session: AsyncSession,
                           topic_id: int,
                           user_id: str,
                           data: UpdateVocabularyTopic) -> VocabularyTopicSchema:
        async with self._transaction(session):
            topic = await self._get_topic_or_raise(session, topic_id, user_id, True)

            if data.name != topic.name:
                await self._validate_topic_uniqueness(session, data.name, user_id, topic.id)

            topic = await crud.update_topic(session, topic, data)
            await session.refresh(topic)

            words_count = await crud.get_topic_words_count(session, topic.id, user_id)

            result = self._build_topic_schema(topic, words_count)

        return result

    async def delete_topic(
            self,
            session: AsyncSession,
            topic_id: int,
            user_id: str,
    ) -> None:
        async with self._transaction(session):
            topic = await self._get_topic_or_raise(
                session=session,
                topic_id=topic_id,
                user_id=user_id,
                for_update=True
            )

            await crud.delete_topic(
                session=session,
                topic=topic
            )

vocabulary_topic_service = VocabularyTopicService()