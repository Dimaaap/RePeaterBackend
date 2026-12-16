from sqlalchemy.ext.asyncio import AsyncSession

from core.models import User
from entities.users import crud
from entities.users.schema import CreateUser, SignupRequest, UpdateUser
from entities.users.auth.security import hash_password, verify_password
from entities.users.auth.otp import otp_service
from entities.users.auth.email import email_service, EmailService


class UserService:

    @staticmethod
    async def get_by_id(session: AsyncSession, user_id: str) -> User | None:
        return await crud.get_user_by_id(session, user_id)

    @staticmethod
    async def get_by_email(session: AsyncSession, email: str) -> User | None:
        return await crud.get_user_by_email(session, email)

    @staticmethod
    async def get_by_username(session: AsyncSession, username: str) -> User | None:
        return await crud.get_user_by_username(session, username)

    @staticmethod
    async def update_profile(session: AsyncSession, user: User, user_data: UpdateUser) -> User:
        update_data = user_data.model_dump(exclude_unset=True)

        if "username" in update_data and update_data["username"] is not None:
            existing_user = await crud.get_user_by_username(session, update_data["username"])

            if existing_user and existing_user.id != user.id:
                raise ValueError("Username is already taken")

        return await crud.update_user(
            session=session,
            user=user,
            user_update=user_data
        )


class AuthService:

    @staticmethod
    async def register(session: AsyncSession, user_data: SignupRequest):
        existing_user = await crud.get_user_by_email(session, str(user_data.email))

        if existing_user:
            raise ValueError("User with this email already exists")

        existing_username = await crud.get_user_by_username(session, user_data.username)

        if existing_username:
            raise ValueError("Username is already taken")

        new_user = CreateUser(
            username=user_data.username,
            email=user_data.email,
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            password_hash=hash_password(user_data.password),
            is_active=False,
            is_verified=False,
        )

        user = await crud.create_user(session, new_user)
        otp = await otp_service.generate_otp(email=str(user.email), purpose="email_verification")
        await EmailService.send_template(
            recipient=user.email,
            subject="Підтвердження email - RePeater",
            template_name="verify_email.html",
            context={
                "first_name": user.first_name,
                "username": user.username,
                "otp": otp,
                "expires_minutes": 5
            },
            text_body=(
                f"Привіт, { user.first_name or user.username }!\n\n"
                f"Твй код підтвердження RePeater: {otp}\n"
                "Код дійсний протягом 5 хвилин"
            )
        )

        return user

    @staticmethod
    async def authenticate(session: AsyncSession, email: str, password: str) -> User:
        user = await crud.get_user_by_email(session, email)

        if not user or not user.password_hash:
            raise ValueError("Invalid email or password")

        if not verify_password(password, str(user.password_hash)):
            raise ValueError("Invalid email or password")

        if not user.is_verified:
            raise ValueError("Email is not verified")

        if not user.is_active:
            raise ValueError("User account is unactive")

        await crud.update_last_login(session, user)

        return user

    @staticmethod
    async def verify_email(session: AsyncSession, email: str, otp: str) -> User:
        user = await crud.get_user_by_email(session, email)

        if not user:
            raise ValueError("Invalid verification request")
        if user.is_verified:
            raise ValueError("Email is already verified")

        is_valid = await otp_service.verify_otp(
            email=email, otp=otp, purpose="email_verification"
        )

        if not is_valid:
            raise ValueError("Invalid OTP")

        user = await crud.verify_user(session, user)
        user = await crud.activate_user(session, user)
        return user

    @staticmethod
    async def resend_verification_otp(session: AsyncSession, email: str) -> None:
        user = await crud.get_user_by_email(session, email)

        if not user or user.is_verified:
            return

        otp = await otp_service.generate_otp(email=str(user.email), purpose="email_verification")

        await email_service.send_verification_otp(recipient=str(user.email), otp=otp)

    @staticmethod
    async def change_password(session: AsyncSession, user: User, current_password: str, new_password: str) -> User:
        if not user.password_hash:
            raise ValueError("Password is not configured")

        if not verify_password(current_password, str(user.password_hash)):
            raise ValueError("Current password is incorrect")

        if current_password == new_password:
            raise ValueError("New password must be different")

        new_password_hash = hash_password(new_password)

        return await crud.update_password(session, user, new_password_hash)

    @staticmethod
    async def reset_password(
            session: AsyncSession,
            user: User,
            new_password: str,
    ) -> User:

        if user.password_hash and verify_password(
                new_password,
                user.password_hash,
        ):
            raise ValueError("New password must be different")

        new_password_hash = hash_password(new_password)

        return await crud.update_password(
            session=session,
            user=user,
            password_hash=new_password_hash,
        )

user_service = UserService()
auth_service = AuthService()