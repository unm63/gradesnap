from fastapi import Depends, Header
from sqlalchemy.orm import Session

from .db import get_db
from .errors import ApiError
from .models import Teacher
from .security import decode_token


def get_current_teacher(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> Teacher:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise ApiError(401, "UNAUTHORIZED", "Missing or invalid token.")
    token = authorization.split(" ", 1)[1]
    try:
        payload = decode_token(token, "access")
    except Exception:
        raise ApiError(401, "UNAUTHORIZED", "Missing, expired, or invalid token.")
    teacher = db.get(Teacher, payload.get("sub"))
    if not teacher:
        raise ApiError(401, "UNAUTHORIZED", "Missing, expired, or invalid token.")
    return teacher
