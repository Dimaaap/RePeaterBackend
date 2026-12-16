from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from core.models import User
from entities.users.schema import CreateUser, UpdateUser, UpdateUserPartial


async def get_user_by_email(session: AsyncSession, email: str) -> User | None:
    statement = select(User).where(User.email == email.lower().strip())
    result = await session.execute(statement)

    return result.scalar_one_or_none()


async def get_user_by_username(session: AsyncSession, username: str) -> User | None:
    statement = select(User).where(User.username == username.strip())
    result = await session.execute(statement)

    return result.scalar_one_or_none()


async def get_user_by_id(session: AsyncSession, user_id: str) -> User | None:
    statement = select(User).where(User.id == user_id)
    result = await session.execute(statement)

    return result.scalar_one_or_none()


async def create_user(session: AsyncSession, user_data: CreateUser) -> User:
    user = User(**user_data.model_dump())

    try:
        session.add(user)
        await session.commit()
        await session.refresh(user)
    except IntegrityError:
        await session.rollback()
        raise

    return user


async def update_user(
        session: AsyncSession,
        user: User,
        user_update: UpdateUser | UpdateUserPartial,
        partial: bool = False) -> User:
    update_data = user_update.model_dump(exclude_unset=partial)
    protected_fields = {"id", "email", "password_hash", "is_active", "is_verified", "joined_at", "last_login_at"}

    for key, value in update_data.items():
        if key not in protected_fields:
            setattr(user, key, value)

    try:
        await session.commit()
        await session.refresh(user)

    except IntegrityError:
        await session.rollback()
        raise

    return user


async def verify_user(session: AsyncSession, user: User) -> User:
    user.is_verified = True

    await session.commit()
    await session.refresh(user)

    return user


async def update_password(session: AsyncSession, user: User, password_hash: str) -> User:
    user.password_hash = password_hash

    await session.commit()
    await session.refresh(user)

    return user


async def update_last_login(session: AsyncSession, user: User) -> User:
    user.last_login_at = datetime.now(timezone.utc)

    await session.commit()
    await session.refresh(user)

    return user


async def activate_user(session: AsyncSession, user: User) -> User:
    user.is_active = True

    await session.commit()
    await session.refresh(user)

    return user