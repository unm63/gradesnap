import json
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile
from sqlalchemy.orm import Session

from ..config import settings
from ..db import get_db
from ..deps import get_current_teacher
from ..errors import ApiError
from ..models import Assignment, ClassRoom, Problem, Teacher, uid
from ..pipeline import default_rubric, extract_answer_key
from ..schemas import AssignmentCreateIn, EquivalenceRules, ProblemIn
from ..serialize import assignment_out

router = APIRouter(prefix="/assignments", tags=["assignments"])


def _owned(db: Session, teacher: Teacher, assignment_id: str) -> Assignment:
    row = db.query(Assignment).filter(Assignment.id == assignment_id, Assignment.teacher_id == teacher.id).first()
    if not row:
        raise ApiError(404, "NOT_FOUND", "Assignment not found.")
    return row


@router.get("")
def list_assignments(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: str | None = None,
    teacher: Teacher = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    q = db.query(Assignment).filter(Assignment.teacher_id == teacher.id)
    if status:
        q = q.filter(Assignment.status == status)
    total = q.count()
    rows = q.order_by(Assignment.updated_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return {
        "data": [assignment_out(a, include_problems=False) for a in rows],
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total_items": total,
            "total_pages": max((total + page_size - 1) // page_size, 1),
        },
    }


def _add_problems(db: Session, assignment: Assignment, problems):
    numbers = [p.number for p in problems]
    if len(numbers) != len(set(numbers)):
        raise ApiError(400, "VALIDATION_ERROR", "Duplicate problem numbers.")
    for p in problems:
        if p.points <= 0:
            raise ApiError(400, "VALIDATION_ERROR", "Points must be greater than 0.", [{"field": "points", "message": "Must be greater than 0"}])
        rubric = p.rubric.model_dump() if p.rubric else default_rubric(p.points)
        if p.rubric:
            for tier in p.rubric.tiers:
                if tier.points > p.points:
                    raise ApiError(422, "UNPROCESSABLE_ENTITY", "Rubric tier points exceed problem points.")
        db.add(
            Problem(
                assignment_id=assignment.id,
                number=p.number,
                prompt=p.prompt,
                answer_key=p.answer_key,
                points=p.points,
                rubric_json=json.dumps(rubric),
                allow_fraction_decimal=p.equivalence_rules.allow_fraction_decimal,
                allow_symbolic=p.equivalence_rules.allow_symbolic,
            )
        )


@router.post("", status_code=201)
def create_assignment(body: AssignmentCreateIn, teacher: Teacher = Depends(get_current_teacher), db: Session = Depends(get_db)):
    if body.class_id:
        classroom = db.query(ClassRoom).filter(ClassRoom.id == body.class_id, ClassRoom.teacher_id == teacher.id).first()
        if not classroom:
            raise ApiError(404, "NOT_FOUND", "Class not found.")
    if not body.problems:
        raise ApiError(400, "VALIDATION_ERROR", "At least one problem is required.")
    assignment = Assignment(teacher_id=teacher.id, class_id=body.class_id, title=body.title.strip())
    db.add(assignment)
    db.flush()
    _add_problems(db, assignment, body.problems)
    db.commit()
    db.refresh(assignment)
    return assignment_out(assignment)


@router.post("/extract-key")
async def extract_key_image(
    file: UploadFile = File(...),
    teacher: Teacher = Depends(get_current_teacher),
):
    raw = await file.read()
    if not raw:
        raise ApiError(400, "VALIDATION_ERROR", "Empty file.")
    dest = settings.storage_dir / "keys"
    dest.mkdir(parents=True, exist_ok=True)
    suffix = Path(file.filename or "key.jpg").suffix or ".jpg"
    path = dest / f"{uid()}{suffix}"
    path.write_bytes(raw)
    try:
        extracted = extract_answer_key(path)
    except Exception as exc:
        raise ApiError(422, "UNPROCESSABLE_ENTITY", str(exc)) from exc
    return extracted


@router.post("/from-image", status_code=201)
async def assignment_from_image(
    file: UploadFile = File(...),
    title: str = Form(""),
    teacher: Teacher = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    raw = await file.read()
    if not raw:
        raise ApiError(400, "VALIDATION_ERROR", "Empty file.")
    dest = settings.storage_dir / "keys"
    dest.mkdir(parents=True, exist_ok=True)
    suffix = Path(file.filename or "key.jpg").suffix or ".jpg"
    path = dest / f"{uid()}{suffix}"
    path.write_bytes(raw)
    try:
        extracted = extract_answer_key(path)
    except Exception as exc:
        raise ApiError(422, "UNPROCESSABLE_ENTITY", str(exc)) from exc
    problems = [
        ProblemIn(
            number=p["number"],
            prompt=p.get("prompt") or "",
            answer_key=p["answer_key"],
            points=p.get("points") or 5,
            equivalence_rules=EquivalenceRules(),
        )
        for p in extracted["problems"]
    ]
    assignment = Assignment(
        teacher_id=teacher.id,
        title=(title or extracted.get("title") or "Answer key from image").strip(),
        status="active",
    )
    db.add(assignment)
    db.flush()
    _add_problems(db, assignment, problems)
    db.commit()
    db.refresh(assignment)
    return assignment_out(assignment)


@router.get("/{assignment_id}")
def get_assignment(assignment_id: str, teacher: Teacher = Depends(get_current_teacher), db: Session = Depends(get_db)):
    return assignment_out(_owned(db, teacher, assignment_id))


@router.patch("/{assignment_id}")
def update_assignment(assignment_id: str, body: dict, teacher: Teacher = Depends(get_current_teacher), db: Session = Depends(get_db)):
    assignment = _owned(db, teacher, assignment_id)
    if assignment.jobs and any(j.status not in ("created",) for j in assignment.jobs) and "problems" in body:
        raise ApiError(409, "CONFLICT", "Assignment linked to in-progress grading job; problem structure locked.")
    if "title" in body:
        assignment.title = body["title"]
    if "status" in body:
        assignment.status = body["status"]
    db.commit()
    db.refresh(assignment)
    return assignment_out(assignment)


@router.delete("/{assignment_id}", status_code=204)
def delete_assignment(assignment_id: str, teacher: Teacher = Depends(get_current_teacher), db: Session = Depends(get_db)):
    assignment = _owned(db, teacher, assignment_id)
    if any(j.status not in ("exported", "failed", "created") for j in assignment.jobs):
        raise ApiError(409, "CONFLICT", "Assignment has grading jobs in non-terminal state.")
    db.delete(assignment)
    db.commit()
    return None
