from datetime import datetime, timedelta, timezone
from uuid import uuid4

from jose import jwt, JWTError
from pwdlib import PasswordHash

from core.config import settings
from .constants import TokenType

password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hash.verify(plain_password, hashed_password)


def create_token(user_id: str, token_type: TokenType, expires_delta: timedelta) -> tuple[str, str, datetime]:
    now = datetime.now(timezone.utc)
    expires_at = now + expires_delta
    jti = str(uuid4())

    payload = {
        "sub": user_id,
        "type": token_type.value,
        "jti": jti,
        "iat": now,
        "exp": expires_at
    }

    token = jwt.encode(payload, settings.jwt.JWT_SECRET_KEY, algorithm=settings.jwt.JWT_ALGORITHMS)

    return token, jti, expires_at


def create_access_token(user_id: str):
    return create_token(user_id=user_id,
                        token_type=TokenType.ACCESS,
                        expires_delta=timedelta(minutes=settings.jwt.ACCESS_TOKEN_EXPIRE_MINUTES))


def create_refresh_token(user_id: str):
    return create_token(user_id=user_id,
                        token_type=TokenType.REFRESH,
                        expires_delta=timedelta(days=settings.jwt.REFRESH_TOKEN_EXPIRE_DAYS))


def decode_token(token: str, expected_type: TokenType) -> dict:
    try:
        payload = jwt.decode(token, settings.jwt.JWT_SECRET_KEY, algorithms=[settings.jwt.JWT_ALGORITHMS])

        if payload.get("type") != expected_type.value:
            raise ValueError("Invalid token type")

        if not payload.get("sub") or not payload.get("jti"):
            raise ValueError("Invalid token payload")

        return payload

    except JWTError as error:
        raise ValueError("Invalid or expired token") from error