from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy.ext.asyncio import AsyncSession

from core.models import User
from entities.users.auth.dependencies import get_current_user, get_db
from entities.vocabulary_topics.schema import (
    CreateVocabularyTopic, UpdateVocabularyTopic, VocabularyTopicSchema
)
from entities.vocabulary_topics.service import (
    vocabulary_topic_service,
    VocabularyTopicNotFoundError,
    VocabularyTopicAlreadyExistsError
)

async def handle_vocabulary_topic_errors():
    try:
        yield

    except VocabularyTopicNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        ) from error

    except VocabularyTopicAlreadyExistsError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error)
        ) from error


router = APIRouter(
    tags=["Vocabulary Topics"],
    dependencies=[Depends(handle_vocabulary_topic_errors)]
)


@router.get("", response_model=list[VocabularyTopicSchema])
async def get_topics(
        current_user: Annotated[User, Depends(get_current_user)],
        session: Annotated[AsyncSession, Depends(get_db)],
):
    return await vocabulary_topic_service.get_topics(
        session=session,
        user_id=current_user.id
    )


@router.get("/{topic_id}", response_model=VocabularyTopicSchema)
async def get_topic_by_id(
        topic_id: Annotated[int, Path(gt=0)],
        current_user: Annotated[User, Depends(get_current_user)],
        session: Annotated[AsyncSession, Depends(get_db)],
):
    return await vocabulary_topic_service.get_topic_by_id(
        session=session,
        topic_id=topic_id,
        user_id=current_user.id
    )


@router.post(
    "",
    response_model=VocabularyTopicSchema,
    status_code=status.HTTP_201_CREATED
)
async def create_topic(
        data: CreateVocabularyTopic,
        current_user: Annotated[User, Depends(get_current_user)],
        session: Annotated[AsyncSession, Depends(get_db)],
):
    return await vocabulary_topic_service.create_topic(
        session=session,
        user_id=current_user.id,
        data=data
    )


@router.patch("/{topic_id}", response_model=VocabularyTopicSchema)
async def update_topic(
        topic_id: Annotated[int, Path(gt=0)],
        data: UpdateVocabularyTopic,
        current_user: Annotated[User, Depends(get_current_user)],
        session: Annotated[AsyncSession, Depends(get_db)],
):
    return await vocabulary_topic_service.update_topic(
        session=session,
        topic_id=topic_id,
        user_id=current_user.id,
        data=data
    )


@router.delete(
    "/{topic_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
async def delete_topic(
        topic_id: Annotated[int, Path(gt=0)],
        current_user: Annotated[User, Depends(get_current_user)],
        session: Annotated[AsyncSession, Depends(get_db)],
):
    await vocabulary_topic_service.delete_topic(
        session=session,
        topic_id=topic_id,
        user_id=current_user.id
    )