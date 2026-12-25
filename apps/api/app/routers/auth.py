from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..db import get_db
from ..deps import get_current_teacher
from ..errors import ApiError
from ..models import Teacher
from ..schemas import LoginIn, RefreshIn, RegisterIn
from ..security import create_access_token, create_refresh_token, decode_token, hash_password, verify_password
from ..serialize import auth_out, iso, teacher_out

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=201)
def register(body: RegisterIn, db: Session = Depends(get_db)):
    if db.query(Teacher).filter(Teacher.email == body.email.lower()).first():
        raise ApiError(409, "CONFLICT", "Email already registered.")
    teacher = Teacher(
        email=body.email.lower(),
        display_name=body.display_name.strip(),
        password_hash=hash_password(body.password),
    )
    db.add(teacher)
    db.commit()
    db.refresh(teacher)
    return auth_out(teacher, create_access_token(teacher.id), create_refresh_token(teacher.id))


@router.post("/login")
def login(body: LoginIn, db: Session = Depends(get_db)):
    teacher = db.query(Teacher).filter(Teacher.email == body.email.lower()).first()
    if not teacher or not verify_password(body.password, teacher.password_hash):
        raise ApiError(401, "UNAUTHORIZED", "Invalid credentials.")
    return auth_out(teacher, create_access_token(teacher.id), create_refresh_token(teacher.id))


@router.post("/refresh")
def refresh(body: RefreshIn):
    try:
        payload = decode_token(body.refresh_token, "refresh")
    except Exception:
        raise ApiError(401, "UNAUTHORIZED", "Invalid or expired refresh token.")
    return {"access_token": create_access_token(payload["sub"]), "expires_in": 3600}


@router.get("/me")
def me(teacher: Teacher = Depends(get_current_teacher)):
    data = teacher_out(teacher, include_created=True)
    data["created_at"] = iso(teacher.created_at)
    return data
