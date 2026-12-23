from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import settings
from core.models import User

from entities.users.auth.dependencies import get_db, get_current_user
from entities.users.auth.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
)
from entities.users.auth.sessions import (
    create_refresh_session,
    consume_refresh_session,
    revoke_refresh_session,
    revoke_all_refresh_sessions,
)
from entities.users.auth.constants import TokenType
from entities.users.service import auth_service

from entities.users.schema import (
    SignupRequest,
    VerifyOTPRequest,
    ResendOTPRequest,
    LoginSchema,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    UserSchema,
)


router = APIRouter(
    tags=["Authentication"],
)

ACCESS_COOKIE_NAME = "access_token"
REFRESH_COOKIE_NAME = "refresh_token"


def set_auth_cookies(
    response: Response,
    access_token: str,
    refresh_token: str,
) -> None:
    response.set_cookie(
        key=ACCESS_COOKIE_NAME,
        value=access_token,
        httponly=True,
        secure=settings.jwt.COOKIE_SECURE,
        samesite=settings.jwt.COOKIE_SAMESITE,
        max_age=settings.jwt.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        path="/",
    )

    response.set_cookie(
        key=REFRESH_COOKIE_NAME,
        value=refresh_token,
        httponly=True,
        secure=settings.jwt.COOKIE_SECURE,
        samesite=settings.jwt.COOKIE_SAMESITE,
        max_age=settings.jwt.REFRESH_TOKEN_EXPIRE_DAYS * 86400,
        path="/api/v1/auth",
    )


def clear_auth_cookies(response: Response) -> None:
    response.delete_cookie(
        key=ACCESS_COOKIE_NAME,
        path="/",
        httponly=True,
        secure=settings.jwt.COOKIE_SECURE,
        samesite=settings.jwt.COOKIE_SAMESITE,
    )

    response.delete_cookie(
        key=REFRESH_COOKIE_NAME,
        path="/api/v1/auth",
        httponly=True,
        secure=settings.jwt.COOKIE_SECURE,
        samesite=settings.jwt.COOKIE_SAMESITE,
    )


async def issue_tokens(
    response: Response,
    user: User,
) -> None:
    access_token, _, _ = create_access_token(user.id)

    refresh_token, refresh_jti, refresh_expires_at = (
        create_refresh_token(user.id)
    )

    await create_refresh_session(
        user_id=user.id,
        jti=refresh_jti,
        expires_at=refresh_expires_at,
    )

    set_auth_cookies(
        response=response,
        access_token=access_token,
        refresh_token=refresh_token,
    )


@router.post(
    "/register",
    status_code=status.HTTP_202_ACCEPTED,
)
async def register(
    data: SignupRequest,
    background_tasks: BackgroundTasks,
    session: Annotated[AsyncSession, Depends(get_db)],
):
    try:
        user = await auth_service.register(session, data)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error

    background_tasks.add_task(
        auth_service.send_verification_email,
        user
    )

    return {
        "message": "Registration successful. Check your email."
    }


@router.post("/verify-email")
async def verify_email(
    data: VerifyOTPRequest,
    session: Annotated[AsyncSession, Depends(get_db)],
):
    try:
        await auth_service.verify_email(
            session=session,
            email=str(data.email),
            otp=data.otp,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error

    return {"message": "Email successfully verified"}


@router.post("/resend-verification")
async def resend_verification(
    data: ResendOTPRequest,
    session: Annotated[AsyncSession, Depends(get_db)],
):
    await auth_service.resend_verification_otp(
        session=session,
        email=str(data.email),
    )

    return {
        "message": (
            "If the account requires verification, "
            "a verification email will be sent."
        )
    }


@router.post("/login")
async def login(
    data: LoginSchema,
    response: Response,
    session: Annotated[AsyncSession, Depends(get_db)],
):
    try:
        user = await auth_service.authenticate(
            session=session,
            email=str(data.email),
            password=data.password,
        )

    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password, or account is not verified",
        )

    await issue_tokens(response, user)

    return {
        "message": "Successfully logged in",
        "user": UserSchema.model_validate(user),
    }


@router.post("/refresh")
async def refresh_tokens(
    request: Request,
    response: Response,
    session: Annotated[AsyncSession, Depends(get_db)],
):
    old_refresh_token = request.cookies.get(REFRESH_COOKIE_NAME)

    if not old_refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token is missing",
        )

    try:
        payload = decode_token(
            token=old_refresh_token,
            expected_type=TokenType.REFRESH,
        )
    except ValueError:
        clear_auth_cookies(response)

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        )

    user_id = payload["sub"]
    old_jti = payload["jti"]

    consumed = await consume_refresh_session(
        user_id=user_id,
        jti=old_jti,
    )

    if not consumed:
        clear_auth_cookies(response)

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh session is no longer active",
        )

    from entities.users import crud

    user = await crud.get_user_by_id(session, user_id)

    if user is None or not user.is_active or not user.is_verified:
        clear_auth_cookies(response)

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User is not authorized",
        )

    await issue_tokens(response, user)

    return {"message": "Tokens successfully refreshed"}


@router.post("/logout")
async def logout(
    request: Request,
    response: Response,
):
    refresh_token = request.cookies.get(REFRESH_COOKIE_NAME)

    if refresh_token:
        try:
            payload = decode_token(
                token=refresh_token,
                expected_type=TokenType.REFRESH,
            )

            await revoke_refresh_session(
                user_id=payload["sub"],
                jti=payload["jti"],
            )

        except ValueError:
            pass

    clear_auth_cookies(response)

    return {"message": "Successfully logged out"}


@router.post("/logout-all")
async def logout_all(
    response: Response,
    current_user: Annotated[User, Depends(get_current_user)],
):
    await revoke_all_refresh_sessions(current_user.id)

    clear_auth_cookies(response)

    return {"message": "Successfully logged out from all devices"}


@router.post("/forgot-password")
async def forgot_password(
    data: ForgotPasswordRequest,
    session: Annotated[AsyncSession, Depends(get_db)],
):
    await auth_service.forgot_password(
        session=session,
        email=str(data.email),
    )

    return {
        "message": (
            "If an account with this email exists, "
            "password recovery instructions will be sent."
        )
    }


@router.post("/reset-password")
async def reset_password(
    data: ResetPasswordRequest,
    session: Annotated[AsyncSession, Depends(get_db)],
):
    try:
        await auth_service.reset_password(
            session=session,
            email=str(data.email),
            otp=data.otp,
            new_password=data.new_password,
        )

    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired code, or invalid password",
        )

    return {"message": "Password successfully changed"}
