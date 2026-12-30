from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Path, status
from sqlalchemy.ext.asyncio import AsyncSession

from core.models import User
from core.models.vocabluary import VocabularyWordStatus

from entities.users.auth.dependencies import get_current_user, get_db
from entities.vocabulary.schema import (CreateVocabularyWord, UpdateVocabularyWord, VocabularyWordSchema)
from entities.vocabulary.service import (vocabulary_service, VocabularyWordNotFoundError, VocabularyTopicNotFoundError,
                                         VocabularyWordAlreadyError)

async def handle_vocabulary_errors():
    try:
        yield

    except (VocabularyWordNotFoundError, VocabularyTopicNotFoundError) as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        ) from error

    except VocabularyWordAlreadyError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error)
        ) from error

router = APIRouter(
    tags=["Vocabulary"],
    dependencies=[Depends(handle_vocabulary_errors)],
)


@router.get("/", response_model=list[VocabularyWordSchema])
async def get_words(
        current_user: Annotated[User, Depends(get_current_user)],
        session: Annotated[AsyncSession, Depends(get_db)],
        topic_id: Annotated[int | None, Query(gt=0)] = None,
        word_status: Annotated[VocabularyWordStatus | None, Query(alias="status")] = None,
        is_favorite: bool | None = None,
        is_active: bool | None = None,
        search: Annotated[str | None, Query(max_length=255)] = None,
        without_topic: bool = False
):
    if topic_id is not None and without_topic:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot filter by topic_id and without_topic simultaneously"
        )

    return await vocabulary_service.get_words(
        session=session,
        user_id=current_user.id,
        topic_id=topic_id,
        word_status=word_status,
        is_favorite=is_favorite,
        is_active=is_active,
        search=search,
        without_topic=without_topic
    )


@router.get("/{word_id}", response_model=VocabularyWordSchema)
async def get_word_by_id(
        word_id: Annotated[int, Path(gt=0)],
        current_user: Annotated[User, Depends(get_current_user)],
        session: Annotated[AsyncSession, Depends(get_db)],
):
    return await vocabulary_service.get_word_by_id(
        session=session,
        word_id=word_id,
        user_id=current_user.id
    )


@router.post(
    "",
    response_model=VocabularyWordSchema,
    status_code=status.HTTP_201_CREATED
)
async def create_word(
        data: CreateVocabularyWord,
        current_user: Annotated[User, Depends(get_current_user)],
        session: Annotated[AsyncSession, Depends(get_db)],
):
    return await vocabulary_service.create_word(
        session=session,
        user_id=current_user.id,
        data=data
    )


@router.patch("/{word_id}", response_model=VocabularyWordSchema)
async def update_word(
        word_id: Annotated[int, Path(gt=0)],
        data: UpdateVocabularyWord,
        current_user: Annotated[User, Depends(get_current_user)],
        session: Annotated[AsyncSession, Depends(get_db)],
):
    return await vocabulary_service.update_word(
        session=session,
        word_id=word_id,
        user_id=current_user.id,
        data=data
    )


@router.delete(
    "/{word_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
async def delete_word(
        word_id: Annotated[int, Path(gt=0)],
        current_user: Annotated[User, Depends(get_current_user)],
        session: Annotated[AsyncSession, Depends(get_db)],
):
    await vocabulary_service.delete_word(
        session=session,
        word_id=word_id,
        user_id=current_user.id
    )


@router.post(
    "/{word_id}/toggle-favorite",
    response_model=VocabularyWordSchema
)
async def toggle_favorite(
        word_id: Annotated[int, Path(gt=0)],
        current_user: Annotated[User, Depends(get_current_user)],
        session: Annotated[AsyncSession, Depends(get_db)],
):
    return await vocabulary_service.toggle_favorite(
        session=session,
        word_id=word_id,
        user_id=current_user.id
    )