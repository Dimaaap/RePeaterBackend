from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from core.models import User
from core.config import settings

from entities.users.auth.dependencies import get_db, get_current_user
from entities.users.service import user_service, auth_service

from entities.users.schema import UserSchema, UpdateUser, ChangePasswordRequest

router = APIRouter(tags=["Users"])


@router.get("/me", response_model=UserSchema)
async def get_my_profile(current_user: Annotated[User, Depends(get_current_user)]):
    return current_user


@router.patch("/me", response_model=UserSchema)
async def update_my_profile(data: UpdateUser, current_user: Annotated[User, Depends(get_current_user)],
                            session: Annotated[AsyncSession, Depends(get_db)]):
    try:
        return await user_service.update_profile(
            session, current_user, data
        )
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error

    except IntegrityError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username is already taken")


@router.post("/me/change-password")
async def change_my_password(
        data: ChangePasswordRequest,
        response: Response,
        current_user: Annotated[User, Depends(get_current_user)],
        session: Annotated[AsyncSession, Depends(get_db)]
    ):
    try:
        await auth_service.change_password(
            session=session,
            user=current_user,
            current_password=data.current_password,
            new_password=data.new_password
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        ) from error

    response.delete_cookie(
        key="access_token",
        path="/",
        httponly=True,
        secure=settings.jwt.COOKIE_SECURE,
        samesite=settings.jwt.COOKIE_SAMESITE
    )

    response.delete_cookie(
        key="refresh_token",
        path="/auth",
        httponly=True,
        secure=settings.jwt.COOKIE_SECURE,
        samesite=settings.jwt.COOKIE_SAMESITE
    )

    return {"message": "Password successfully changed"}
