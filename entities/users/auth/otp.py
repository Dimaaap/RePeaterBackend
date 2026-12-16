import hashlib
import hmac
import secrets

from redis.exceptions import RedisError

from core.config import settings
from core.redis_config import redis_client


class OtpService:

    @staticmethod
    def _get_otp_key(email: str, purpose: str) -> str:
        normalized_email = email.strip().lower()
        return f"otp:{purpose}:{normalized_email}"

    @staticmethod
    def _get_cooldown_key(email: str, purpose: str) -> str:
        normalized_email = email.strip().lower()
        return f"otp:cooldown:{purpose}:{normalized_email}"

    @staticmethod
    def _hash_otp(otp: str, email: str, purpose: str) -> str:
        message = f"{purpose}:{email.strip().lower()}:{otp}"

        return hmac.new(settings.otp.OTP_SECRET.encode(),
                        message.encode(),
                        hashlib.sha256).hexdigest()

    @classmethod
    async def generate_otp(cls, email: str, purpose: str = "email_verification") -> str:
        normalized_email = email.strip().lower()
        otp = f"{secrets.randbelow(1_000_000):06d}"

        otp_key = cls._get_otp_key(normalized_email, purpose)
        cooldown_key = cls._get_cooldown_key(normalized_email, purpose)

        cooldown_created = await redis_client.set(
            cooldown_key,
            "1",
            ex=settings.otp.OTP_RESEND_COOLDOWN,
            nx=True
        )

        if not cooldown_created:
            raise ValueError("Please wait before requesting another OTP")

        otp_hash = cls._hash_otp(otp, normalized_email, purpose)

        try:
            await redis_client.hset(
                otp_key,
                mapping={
                    "code_hash": otp_hash,
                    "attempts": 0
                }
            )

            await redis_client.expire(
                otp_key,
                settings.otp.OTP_EXPIRE_SECONDS
            )

        except RedisError:
            await redis_client.delete(cooldown_key)
            raise
        return otp

    @classmethod
    async def verify_otp(cls, email: str, otp: str, purpose: str = "email_verification") -> bool:
        normalized_email = email.strip().lower()

        otp_key = cls._get_otp_key(normalized_email, purpose)
        otp_hash = cls._hash_otp(otp, normalized_email, purpose)

        script = """
        local key = KEYS[1]
        local submitted_hash = ARGV[1]
        local max_attempts = tonumber(ARGV[2])

        local stored_hash = redis.call('HGET', key, 'code_hash')

        if not stored_hash then
            return -1
        end

        if stored_hash == submitted_hash then
            redis.call('DEL', key)
            return 1
        end

        local attempts = redis.call('HINCRBY', key, 'attempts', 1)

        if attempts >= max_attempts then
            redis.call('DEL', key)
            return -2
        end

        return 0
        """

        result = await redis_client.eval(script, 1, otp_key, otp_hash, settings.otp.OTP_MAX_ATTEMPTS)

        if result == 1:
            return True
        if result == -1:
            raise ValueError("Otp has expired or does not exists")
        if result == -2:
            raise ValueError("Maximum OTP attempts exceeded")

        return False


otp_service = OtpService()