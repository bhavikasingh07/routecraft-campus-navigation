import uuid
from datetime import timedelta

import bcrypt
from jose import JWTError, jwt

from app.core.config import get_settings
from app.core.time import utc_now

settings = get_settings()


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))


def create_access_token(user_id: int, role: str) -> str:
    expire = utc_now() + timedelta(minutes=settings.access_token_expire_minutes)
    payload = {"sub": str(user_id), "role": role, "type": "access", "exp": expire}
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def create_refresh_token(user_id: int) -> tuple[str, str, timedelta]:
    """Returns (token, jti, expires_delta) so the caller can persist the jti for revocation."""
    jti = uuid.uuid4().hex
    expires_delta = timedelta(days=settings.refresh_token_expire_days)
    expire = utc_now() + expires_delta
    payload = {"sub": str(user_id), "jti": jti, "type": "refresh", "exp": expire}
    token = jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
    return token, jti, expires_delta


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
    except JWTError as exc:
        raise ValueError("Invalid or expired token") from exc
