from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from core.models import User, UserSettings, UserNotificationSettings
from core.models.user_notification_settings import NotificationType, NotificationChannel
from entities.users.schema import CreateUser, UpdateUser, UpdateUserPartial


async def get_user_by_email(session: AsyncSession, email: str) -> User | None:
    statement = (
        select(User)
        .options(
            selectinload(User.settings),
            selectinload(User.notification_settings),
        )
        .where(User.email == email.lower().strip())
    )

    result = await session.execute(statement)

    return result.scalar_one_or_none()


async def get_user_by_username(session: AsyncSession, username: str) -> User | None:
    statement = select(User).where(User.username == username.strip())
    result = await session.execute(statement)

    return result.scalar_one_or_none()


async def get_user_by_id(session: AsyncSession, user_id: str) -> User | None:
    statement = (select(User)
                 .options(
                    selectinload(User.settings),
                    selectinload(User.notification_settings)
                 )
                 .where(User.id == user_id)
                 )
    result = await session.execute(statement)

    return result.scalar_one_or_none()


async def verify_and_activate_user(
    session: AsyncSession,
    user: User,
) -> User:
    user.is_verified = True
    user.is_active = True

    await session.commit()
    await session.refresh(user)

    return user


async def create_user(session: AsyncSession, user_data: CreateUser) -> User:
    user = User(**user_data.model_dump())

    user.settings = UserSettings(daily_words_count=20, reminder_time=None)
    user.notification_settings = [
        UserNotificationSettings(
            notification_type=notification_type,
            channel=channel,
            is_enabled=True
        )
        for notification_type in NotificationType
        for channel in NotificationChannel
    ]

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
        user_update: UpdateUser | UpdateUserPartial) -> User:
    update_data = user_update.model_dump(exclude_unset=True)
    allowed_fields = {
        "username",
        "first_name",
        "last_name",
        "avatar",
        "timezone",
        "locale",
    }

    nullable_fields = {"first_name", "last_name", "avatar"}
    user_id = user.id

    for key, value in update_data.items():
        if key in allowed_fields and (value is not None or key in nullable_fields):
            setattr(user, key, value)

            if key == "timezone" and user.settings is not None:
                user.settings.timezone = value

    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise

    return await reload_user(session, user_id)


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

    return await reload_user(session, user.id)


async def activate_user(session: AsyncSession, user: User) -> User:
    user.is_active = True

    await session.commit()
    await session.refresh(user)

    return user


async def reload_user(session: AsyncSession, user_id: str) -> User:
    statement = (select(User)
                 .options(
                    selectinload(User.settings),
                    selectinload(User.notification_settings)
                 )
                 .where(User.id == user_id)
                 .execution_options(populate_existing=True)
                 )
    result = await session.execute(statement)

    return result.scalar_one()


async def update_email(session: AsyncSession, user: User, email: str) -> User:
    user_id = user.id
    user.email = email

    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise

    return await reload_user(session, user_id)