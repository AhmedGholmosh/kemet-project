import redis
from django.conf import settings

# Single shared Redis connection pool
_redis_client = None


from rest_framework.exceptions import APIException
from rest_framework import status

class RedisOfflineError(APIException):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    default_detail = "Redis server is offline"
    default_code = 'service_unavailable'

def get_redis_client() -> redis.Redis:
    """Return a shared Redis client instance."""
    global _redis_client
    if _redis_client is None:
        try:
            # First attempt with configured host
            client = redis.Redis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                db=settings.REDIS_DB,
                decode_responses=True,      # always return str, not bytes
                socket_connect_timeout=1,   # fast fail
            )
            client.ping()
            _redis_client = client
        except (redis.exceptions.ConnectionError, redis.exceptions.TimeoutError):
            # Fallback to localhost if the configured host (e.g. 'redis') fails
            if settings.REDIS_HOST not in ('127.0.0.1', 'localhost'):
                try:
                    client = redis.Redis(
                        host='127.0.0.1',
                        port=settings.REDIS_PORT,
                        db=settings.REDIS_DB,
                        decode_responses=True,
                        socket_connect_timeout=1,
                    )
                    client.ping()
                    _redis_client = client
                except (redis.exceptions.ConnectionError, redis.exceptions.TimeoutError):
                    raise RedisOfflineError("Redis server is offline")
            else:
                raise RedisOfflineError("Redis server is offline")
    return _redis_client


# ---------- OTP helpers ----------

def store_otp(email: str, otp: str, expiry_seconds: int = None) -> None:
    """
    Save the OTP for an email with an expiry TTL.
    Key pattern: otp:<email>
    """
    if expiry_seconds is None:
        expiry_seconds = settings.OTP_EXPIRY_SECONDS

    client = get_redis_client()
    client.setex(f"otp:{email}", expiry_seconds, otp)


def get_otp(email: str) -> str | None:
    """Retrieve the stored OTP for an email, or None if expired/missing."""
    client = get_redis_client()
    return client.get(f"otp:{email}")


def delete_otp(email: str) -> None:
    """Remove the OTP after successful verification."""
    client = get_redis_client()
    client.delete(f"otp:{email}")


# ---------- Pending-user helpers ----------
# After signup form submission we temporarily store the user's data in Redis
# (keyed by email) until OTP is verified, so we never write unverified users to DB.

def store_pending_user(email: str, user_data: dict, expiry_seconds: int = None) -> None:
    """Cache raw signup data while waiting for OTP confirmation."""
    import json
    if expiry_seconds is None:
        expiry_seconds = settings.OTP_EXPIRY_SECONDS

    client = get_redis_client()
    client.setex(f"pending:{email}", expiry_seconds, json.dumps(user_data))


def get_pending_user(email: str) -> dict | None:
    """Retrieve cached signup data, or None if expired/missing."""
    import json
    client = get_redis_client()
    raw = client.get(f"pending:{email}")
    return json.loads(raw) if raw else None


def delete_pending_user(email: str) -> None:
    """Remove cached signup data after the user is saved to DB."""
    client = get_redis_client()
    client.delete(f"pending:{email}")


# ---------- Password-reset OTP helpers ----------
# Separate key namespace from signup OTPs so they never collide.

def store_reset_otp(email: str, otp: str, expiry_seconds: int = None) -> None:
    """Save a password-reset OTP for an email with an expiry TTL.
    Key pattern: reset_otp:<email>
    """
    if expiry_seconds is None:
        expiry_seconds = settings.OTP_EXPIRY_SECONDS
    client = get_redis_client()
    client.setex(f"reset_otp:{email}", expiry_seconds, otp)


def get_reset_otp(email: str) -> str | None:
    """Retrieve the stored reset OTP for an email, or None if expired/missing."""
    client = get_redis_client()
    return client.get(f"reset_otp:{email}")


def delete_reset_otp(email: str) -> None:
    """Remove the reset OTP after successful verification."""
    client = get_redis_client()
    client.delete(f"reset_otp:{email}")


# ---------- Reset token helpers ----------
# After OTP is verified, we issue a short-lived reset token (UUID).
# The frontend sends this token with the new password instead of the OTP.
# Key pattern: reset_token:<token> → email

def store_reset_token(token: str, email: str, expiry_seconds: int = 900) -> None:
    """Store a reset token mapped to the user's email. Default expiry: 15 minutes."""
    client = get_redis_client()
    client.setex(f"reset_token:{token}", expiry_seconds, email)


def get_reset_token(token: str) -> str | None:
    """Retrieve the email linked to a reset token, or None if expired/missing."""
    client = get_redis_client()
    return client.get(f"reset_token:{token}")


def delete_reset_token(token: str) -> None:
    """Remove the reset token after the password is successfully changed."""
    client = get_redis_client()
    client.delete(f"reset_token:{token}")
