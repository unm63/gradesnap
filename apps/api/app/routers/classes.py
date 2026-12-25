from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..db import get_db
from ..deps import get_current_teacher
from ..errors import ApiError
from ..models import ClassRoom, Student, Teacher
from ..schemas import ClassCreateIn, StudentsAddIn
from ..serialize import class_detail, class_summary

router = APIRouter(prefix="/classes", tags=["classes"])


@router.get("")
def list_classes(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    teacher: Teacher = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    q = db.query(ClassRoom).filter(ClassRoom.teacher_id == teacher.id)
    total = q.count()
    rows = q.order_by(ClassRoom.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return {
        "data": [class_summary(c) for c in rows],
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total_items": total,
            "total_pages": max((total + page_size - 1) // page_size, 1),
        },
    }


@router.post("", status_code=201)
def create_class(body: ClassCreateIn, teacher: Teacher = Depends(get_current_teacher), db: Session = Depends(get_db)):
    names = [s.display_name.strip() for s in body.students]
    if len(names) != len(set(n.lower() for n in names)):
        raise ApiError(400, "VALIDATION_ERROR", "Duplicate student names in class.")
    classroom = ClassRoom(teacher_id=teacher.id, name=body.name.strip())
    db.add(classroom)
    db.flush()
    for name in names:
        db.add(Student(class_id=classroom.id, display_name=name))
    db.commit()
    db.refresh(classroom)
    return class_detail(classroom)


def _owned_class(db: Session, teacher: Teacher, class_id: str) -> ClassRoom:
    classroom = db.query(ClassRoom).filter(ClassRoom.id == class_id, ClassRoom.teacher_id == teacher.id).first()
    if not classroom:
        raise ApiError(404, "NOT_FOUND", "Class not found.")
    return classroom


@router.get("/{class_id}")
def get_class(class_id: str, teacher: Teacher = Depends(get_current_teacher), db: Session = Depends(get_db)):
    return class_detail(_owned_class(db, teacher, class_id))


@router.post("/{class_id}/students", status_code=201)
def add_students(
    class_id: str,
    body: StudentsAddIn,
    teacher: Teacher = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    classroom = _owned_class(db, teacher, class_id)
    existing = {s.display_name.lower() for s in classroom.students}
    added = []
    for row in body.students:
        name = row.display_name.strip()
        if not name:
            continue
        if name.lower() in existing:
            raise ApiError(400, "VALIDATION_ERROR", f"Duplicate student name: {name}")
        student = Student(class_id=classroom.id, display_name=name)
        db.add(student)
        existing.add(name.lower())
        added.append(student)
    db.commit()
    db.refresh(classroom)
    return class_detail(classroom)
