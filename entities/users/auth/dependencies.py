from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from core.models import db_helper
from entities.users import crud
from entities.users.auth.security import decode_token
from entities.users.auth.constants import TokenType

ACCESS_COOKIES_NAME = "access_token"


async def get_db(session: AsyncSession = Depends(db_helper.scoped_session_dependency)):
    yield session


async def get_current_user(
        request: Request,
        session: Annotated[AsyncSession, Depends(get_db)]
):
    token = request.cookies.get(ACCESS_COOKIES_NAME)

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"}
        )

    try:
        payload = decode_token(token=token, expected_type=TokenType.ACCESS)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = payload.get("sub")

    user = await crud.get_user_by_id(session, user_id)

    if user is None or not user.is_active or not user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User is not authorized"
        )

    return user

CurrentUser = Annotated[object, Depends(get_current_user)]
DBSession = Annotated[AsyncSession, Depends(get_db)]