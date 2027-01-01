import asyncio
import logging

from sqlalchemy import update

from core.models import db_helper, VocabularyWord
from core.models.vocabluary import VocabularyEnrichmentStatus

from entities.vocabulary.enrichment import vocabulary_enrichment_service

logger = logging.getLogger(__name__)

MAX_RETRIES = 3
enrichment_semaphore = asyncio.Semaphore(2)


async def enrich_vocabulary_word(word_id: int, user_id: str, version: int) -> None:
    async with enrichment_semaphore:
        async with db_helper.session_factory() as session:
            statement = (
                update(VocabularyWord).where(
                    VocabularyWord.id == word_id,
                    VocabularyWord.user_id == user_id,
                    VocabularyWord.enrichment_version == version,
                    VocabularyWord.enrichment_status == VocabularyEnrichmentStatus.PENDING
                )
                .values(
                    enrichment_status=VocabularyEnrichmentStatus.PROCESSING
                )
                .returning(
                    VocabularyWord.word,
                    VocabularyWord.translation
                )
            )

            result = await session.execute(statement)

            word_data = result.one_or_none()

            await session.commit()
        if word_data is None:
            return

        word, translation = word_data
        for attempt in range(MAX_RETRIES):
            try:
                enrichment = await vocabulary_enrichment_service.enrich_word(
                    word=word,
                    translation=translation
                )

                async with db_helper.session_factory() as session:
                    statement = (
                        update(VocabularyWord)
                        .where(
                            VocabularyWord.id == word_id,
                            VocabularyWord.user_id == user_id,
                            VocabularyWord.enrichment_version == version,
                            VocabularyWord.enrichment_status ==
                            VocabularyEnrichmentStatus.PROCESSING
                        )
                        .values(
                            **enrichment.model_dump(),
                            enrichment_status=VocabularyEnrichmentStatus.COMPLETED
                        )
                    )

                    await session.execute(statement)
                    await session.commit()

                return
            except Exception:
                logger.exception(
                    "Failed to enrich word %s. Attempt %s%s",
                    word_id,
                    attempt + 1,
                    MAX_RETRIES
                )