import hashlib
import hmac
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from .config import settings


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, stored: str) -> bool:
    if stored.startswith("$2"):
        return bcrypt.checkpw(password.encode("utf-8"), stored.encode("utf-8"))
    # Legacy PBKDF2 hashes from earlier local builds
    salt_hex, digest_hex = stored.split(":")
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), 200_000)
    return hmac.compare_digest(digest.hex(), digest_hex)


def _encode(payload: dict, minutes: int | None = None, days: int | None = None) -> str:
    exp = datetime.now(timezone.utc)
    if minutes is not None:
        exp += timedelta(minutes=minutes)
    if days is not None:
        exp += timedelta(days=days)
    payload = {**payload, "exp": exp}
    return jwt.encode(payload, settings.secret_key, algorithm="HS256")


def create_access_token(teacher_id: str) -> str:
    return _encode({"sub": teacher_id, "typ": "access"}, minutes=settings.access_token_minutes)


def create_refresh_token(teacher_id: str) -> str:
    return _encode({"sub": teacher_id, "typ": "refresh"}, days=settings.refresh_token_days)


def decode_token(token: str, expected_typ: str) -> dict:
    data = jwt.decode(token, settings.secret_key, algorithms=["HS256"])
    if data.get("typ") != expected_typ:
        raise jwt.InvalidTokenError("wrong token type")
    return data
