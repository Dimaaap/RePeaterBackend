from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import settings
from core.models import User

from entities.users import crud
from entities.users.schema import CreateUser, SignupRequest, UpdateUser

from entities.users.auth.security import hash_password, verify_password
from entities.users.auth.otp import otp_service
from entities.users.auth.email import EmailService
from entities.users.auth.sessions import revoke_all_refresh_sessions


class UserService:

    @staticmethod
    async def get_by_id(
        session: AsyncSession,
        user_id: str,
    ) -> User | None:
        return await crud.get_user_by_id(session, user_id)

    @staticmethod
    async def get_by_email(
        session: AsyncSession,
        email: str,
    ) -> User | None:
        return await crud.get_user_by_email(session, email)

    @staticmethod
    async def get_by_username(
        session: AsyncSession,
        username: str,
    ) -> User | None:
        return await crud.get_user_by_username(session, username)

    @staticmethod
    async def update_profile(
        session: AsyncSession,
        user: User,
        user_data: UpdateUser,
    ) -> User:
        update_data = user_data.model_dump(exclude_unset=True)

        if "username" in update_data and update_data["username"] is not None:
            existing_user = await crud.get_user_by_username(
                session,
                update_data["username"],
            )

            if existing_user and existing_user.id != user.id:
                raise ValueError("Username is already taken")

        return await crud.update_user(
            session=session,
            user=user,
            user_update=user_data,
        )


class AuthService:

    @staticmethod
    async def register(
            session: AsyncSession,
            user_data: SignupRequest,
    ) -> User:
        existing_user = await crud.get_user_by_email(
            session,
            str(user_data.email),
        )

        if existing_user:
            raise ValueError("User with this email already exists")

        existing_username = await crud.get_user_by_username(
            session,
            user_data.username,
        )

        if existing_username:
            raise ValueError("Username is already taken")

        password_hash = hash_password(user_data.password)

        new_user = CreateUser(
            username=user_data.username,
            email=user_data.email,
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            password_hash=password_hash,
            is_active=False,
            is_verified=False,
        )

        user = await crud.create_user(session, new_user)
        return user

    @staticmethod
    async def send_verification_email(user: User) -> None:
        otp = await otp_service.generate_otp(
            email=str(user.email),
            purpose="email_verification",
        )
        expires_minutes = max(1, settings.otp.OTP_EXPIRE_SECONDS // 60)

        await EmailService.send_template(
            recipient=str(user.email),
            subject="Підтвердження email — RePeater",
            template_name="verify_email.html",
            context={
                "first_name": user.first_name,
                "username": user.username,
                "otp": otp,
                "expires_minutes": expires_minutes,
            },
            text_body=(
                f"Привіт, {user.first_name or user.username}!\n\n"
                f"Твій код підтвердження RePeater: {otp}\n"
                f"Код дійсний протягом "
                f"{max(1, settings.otp.OTP_EXPIRE_SECONDS // 60)} хвилин."
            ),
        )

    @staticmethod
    async def authenticate(
        session: AsyncSession,
        email: str,
        password: str,
    ) -> User:
        user = await crud.get_user_by_email(session, email)

        if not user or not user.password_hash:
            raise ValueError("Invalid email or password")

        if not verify_password(password, str(user.password_hash)):
            raise ValueError("Invalid email or password")

        if not user.is_verified or not user.is_active:
            raise ValueError("Account is not active or verified")

        await crud.update_last_login(session, user)

        return user

    @staticmethod
    async def verify_email(
        session: AsyncSession,
        email: str,
        otp: str,
    ) -> User:
        user = await crud.get_user_by_email(session, email)

        if not user:
            raise ValueError("Invalid verification request")

        if user.is_verified:
            raise ValueError("Email is already verified")

        is_valid = await otp_service.verify_otp(
            email=str(user.email),
            otp=otp,
            purpose="email_verification",
        )

        if not is_valid:
            raise ValueError("Invalid or expired OTP")

        return await crud.verify_and_activate_user(session, user)

    @staticmethod
    async def resend_verification_otp(
        session: AsyncSession,
        email: str,
    ) -> None:
        user = await crud.get_user_by_email(session, email)

        if not user or user.is_verified:
            return

        try:
            await AuthService.send_verification_email(user)
        except ValueError:
            return

    @staticmethod
    async def forgot_password(
        session: AsyncSession,
        email: str,
    ) -> None:
        user = await crud.get_user_by_email(session, email)

        if not user or not user.is_active or not user.is_verified:
            return

        try:
            otp = await otp_service.generate_otp(email=str(user.email), purpose="password_reset")
        except ValueError:
            return

        await EmailService.send_template(
            recipient=str(user.email),
            subject="Відновлення пароля — RePeater",
            template_name="reset_password.html",
            context={
                "first_name": user.first_name,
                "username": user.username,
                "otp": otp,
                "expires_minutes": max(
                    1,
                    settings.otp.OTP_EXPIRE_SECONDS // 60,
                ),
            },
            text_body=(
                f"Привіт, {user.first_name or user.username}!\n\n"
                f"Код для відновлення пароля: {otp}\n"
                f"Код дійсний протягом "
                f"{max(1, settings.otp.OTP_EXPIRE_SECONDS // 60)} хвилин.\n\n"
                "Якщо ти не запитував відновлення пароля, "
                "проігноруй цей лист."
            ),
        )

    @staticmethod
    async def request_email_change(session: AsyncSession, user: User,
                                   new_email: str, current_password: str) -> None:
        if not user.password_hash or not verify_password(current_password, str(user.password_hash)):
            raise ValueError("Current password is incorrect")

        if new_email == user.email:
            raise ValueError("New email must be different")

        if await crud.get_user_by_email(session, new_email):
            raise ValueError("User with this email already exists")

        otp = await otp_service.generate_otp(email=new_email, purpose=f"email_change:{user.id}")
        expires_minutes = max(1, settings.otp.OTP_EXPIRE_SECONDS // 60)

        await EmailService.send_template(
            recipient=new_email,
            subject="Зміна email — RePeater",
            template_name="change_email.html",
            context={
                "first_name": user.first_name,
                "username": user.username,
                "otp": otp,
                "expires_minutes": expires_minutes,
            },
            text_body=(
                f"Привіт, {user.first_name or user.username}!\n\n"
                f"Код для зміни email у RePeater: {otp}\n"
                f"Код дійсний протягом {expires_minutes} хвилин."
            ),
        )

    @staticmethod
    async def confirm_email_change(session: AsyncSession, user: User,
                                   new_email: str, otp: str) -> User:
        is_valid = await otp_service.verify_otp(email=new_email, otp=otp,
                                                purpose=f"email_change:{user.id}")

        if not is_valid:
            raise ValueError("Invalid or expired OTP")

        try:
            return await crud.update_email(session, user, new_email)
        except IntegrityError as error:
            raise ValueError("User with this email already exists") from error

    @staticmethod
    async def reset_password(
        session: AsyncSession,
        email: str,
        otp: str,
        new_password: str,
    ) -> User:
        user = await crud.get_user_by_email(session, email)

        if not user or not user.is_active or not user.is_verified:
            raise ValueError("Invalid password reset request")

        is_valid = await otp_service.verify_otp(
            email=str(user.email),
            otp=otp,
            purpose="password_reset",
        )

        if not is_valid:
            raise ValueError("Invalid or expired OTP")

        if user.password_hash and verify_password(
            new_password,
            str(user.password_hash),
        ):
            raise ValueError("New password must be different")

        new_password_hash = hash_password(new_password)

        updated_user = await crud.update_password(
            session=session,
            user=user,
            password_hash=new_password_hash,
        )

        await revoke_all_refresh_sessions(user.id)

        return updated_user

    @staticmethod
    async def change_password(
        session: AsyncSession,
        user: User,
        current_password: str,
        new_password: str,
    ) -> User:
        if not user.password_hash:
            raise ValueError("Password is not configured")

        if not verify_password(
            current_password,
            str(user.password_hash),
        ):
            raise ValueError("Current password is incorrect")

        if current_password == new_password:
            raise ValueError("New password must be different")

        new_password_hash = hash_password(new_password)

        updated_user = await crud.update_password(
            session=session,
            user=user,
            password_hash=new_password_hash,
        )

        await revoke_all_refresh_sessions(user.id)

        return updated_user


user_service = UserService()
auth_service = AuthService()
