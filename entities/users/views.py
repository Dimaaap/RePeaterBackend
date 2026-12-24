from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from core.models import User

from entities.users import crud, telegram
from entities.users.auth.dependencies import get_db, get_current_user
from entities.users.auth.views import clear_auth_cookies
from entities.users.service import user_service, auth_service
from entities.users.schema import (
    UserSchema,
    UpdateUser,
    ChangePasswordRequest,
    EmailChangeRequest,
    EmailChangeConfirm,
)
from entities.user_settings.crud import update_user_settings
from entities.user_settings.schema import UpdateUserSettings
from entities.user_notifications.crud import update_notification_preferences
from entities.user_notifications.schema import UpdateNotificationPreferences

router = APIRouter(tags=["Users"])


@router.get("/me", response_model=UserSchema)
async def get_my_profile(current_user: Annotated[User, Depends(get_current_user)]):
    return current_user


@router.patch("/me", response_model=UserSchema)
async def update_my_profile(
        data: UpdateUser,
        current_user: Annotated[User, Depends(get_current_user)],
        session: Annotated[AsyncSession, Depends(get_db)]
):
    try:
        return await user_service.update_profile(session, current_user, data)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error
    except IntegrityError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                            detail="Username is already taken") from error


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
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error

    clear_auth_cookies(response)

    return {"message": "Password successfully changed"}


@router.patch("/me/settings", response_model=UserSchema)
async def update_my_settings(
        data: UpdateUserSettings,
        current_user: Annotated[User, Depends(get_current_user)],
        session: Annotated[AsyncSession, Depends(get_db)]
):
    user_id = current_user.id
    await update_user_settings(session, current_user, data)

    return await crud.reload_user(session, user_id)


@router.patch("/me/notifications", response_model=UserSchema)
async def update_my_notifications(
        data: UpdateNotificationPreferences,
        current_user: Annotated[User, Depends(get_current_user)],
        session: Annotated[AsyncSession, Depends(get_db)]
):
    user_id = current_user.id
    await update_notification_preferences(session, current_user, data)

    return await crud.reload_user(session, user_id)


@router.post("/me/email/request", status_code=status.HTTP_202_ACCEPTED)
async def request_my_email_change(
        data: EmailChangeRequest,
        current_user: Annotated[User, Depends(get_current_user)],
        session: Annotated[AsyncSession, Depends(get_db)]
):
    try:
        await auth_service.request_email_change(
            session=session,
            user=current_user,
            new_email=str(data.new_email),
            current_password=data.current_password
        )
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error

    return {"message": "Verification code sent"}


@router.post("/me/email/confirm", response_model=UserSchema)
async def confirm_my_email_change(
        data: EmailChangeConfirm,
        current_user: Annotated[User, Depends(get_current_user)],
        session: Annotated[AsyncSession, Depends(get_db)]
):
    try:
        return await auth_service.confirm_email_change(
            session=session,
            user=current_user,
            new_email=str(data.new_email),
            otp=data.otp
        )
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error


@router.post("/me/telegram/link")
async def create_telegram_link(current_user: Annotated[User, Depends(get_current_user)]):
    return {"url": await telegram.create_link(current_user.id)}


@router.delete("/me/telegram", response_model=UserSchema)
async def disconnect_telegram(current_user: Annotated[User, Depends(get_current_user)],
                              session: Annotated[AsyncSession, Depends(get_db)]):
    user_id = current_user.id
    await telegram.disconnect(session, current_user)
    return await crud.reload_user(session, user_id)