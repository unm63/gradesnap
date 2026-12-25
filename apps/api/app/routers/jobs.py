import asyncio
import csv
import io
import json
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, Query, Request, UploadFile
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy.orm import Session

from ..config import settings
from ..db import SessionLocal, get_db
from ..deps import get_current_teacher
from ..errors import ApiError
from ..models import (
    Assignment,
    AuditEvent,
    Export,
    Flag,
    Grade,
    GradingJob,
    Problem,
    Student,
    Submission,
    Teacher,
    Upload,
    utcnow,
)
from ..pipeline import run_pipeline
from ..schemas import ApproveIn, ExportIn, FlagResolveIn, GradePatchIn, JobCreateIn, MappingIn, ReviewIn
from ..serialize import (
    export_out,
    flag_out,
    grade_out,
    job_out,
    submission_detail,
    submission_summary,
    upload_out,
)

router = APIRouter(prefix="/grading-jobs", tags=["grading-jobs"])


def _job(db: Session, teacher: Teacher, job_id: str) -> GradingJob:
    row = db.query(GradingJob).filter(GradingJob.id == job_id, GradingJob.teacher_id == teacher.id).first()
    if not row:
        raise ApiError(404, "NOT_FOUND", "Job not found.")
    return row


def _run(job_id: str):
    db = SessionLocal()
    try:
        run_pipeline(db, job_id)
    finally:
        db.close()


@router.post("", status_code=201)
def create_job(body: JobCreateIn, teacher: Teacher = Depends(get_current_teacher), db: Session = Depends(get_db)):
    assignment = None
    if body.assignment_id:
        assignment = db.query(Assignment).filter(Assignment.id == body.assignment_id, Assignment.teacher_id == teacher.id).first()
        if not assignment:
            raise ApiError(404, "NOT_FOUND", "Assignment not found.")
    mode = (body.grade_mode or "").strip() or ("answer_key" if assignment else "ai_solve")
    if mode == "ai_solve" and not assignment:
        assignment = Assignment(
            teacher_id=teacher.id,
            title=(body.label or "").strip() or "AI graded paper",
            status="ai_solve",
        )
        db.add(assignment)
        db.flush()
    if not assignment:
        raise ApiError(400, "VALIDATION_ERROR", "Choose an assignment or use AI solve mode.")
    job = GradingJob(teacher_id=teacher.id, assignment_id=assignment.id, label=body.label or assignment.title)
    db.add(job)
    db.commit()
    db.refresh(job)
    return job_out(job, detailed=True)


@router.get("")
def list_jobs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    assignment_id: str | None = None,
    status: str | None = None,
    teacher: Teacher = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    q = db.query(GradingJob).filter(GradingJob.teacher_id == teacher.id)
    if assignment_id:
        q = q.filter(GradingJob.assignment_id == assignment_id)
    if status:
        q = q.filter(GradingJob.status == status)
    total = q.count()
    rows = q.order_by(GradingJob.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return {
        "data": [job_out(j) for j in rows],
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total_items": total,
            "total_pages": max((total + page_size - 1) // page_size, 1),
        },
    }


@router.get("/{job_id}")
def get_job(job_id: str, teacher: Teacher = Depends(get_current_teacher), db: Session = Depends(get_db)):
    return job_out(_job(db, teacher, job_id), detailed=True)


@router.get("/{job_id}/events")
async def job_events(job_id: str, teacher: Teacher = Depends(get_current_teacher)):
    def snapshot():
        db = SessionLocal()
        try:
            row = db.query(GradingJob).filter(GradingJob.id == job_id, GradingJob.teacher_id == teacher.id).first()
            if not row:
                return None
            return job_out(row, detailed=True)
        finally:
            db.close()

    async def stream():
        while True:
            data = snapshot()
            if data is None:
                yield 'event: error\ndata: {"error":{"code":"NOT_FOUND","message":"Job not found."}}\n\n'
                return
            status = data.get("status")
            if status == "failed":
                yield f"event: error\ndata: {json.dumps(data)}\n\n"
                return
            if status in ("ready_for_review", "approved", "exported"):
                yield f"event: ready\ndata: {json.dumps(data)}\n\n"
                return
            yield f"event: status\ndata: {json.dumps(data)}\n\n"
            await asyncio.sleep(1)

    return StreamingResponse(stream(), media_type="text/event-stream")


@router.post("/{job_id}/uploads", status_code=202)
async def upload_files(
    job_id: str,
    background: BackgroundTasks,
    files: list[UploadFile] = File(...),
    finalize: str = Form("false"),
    teacher: Teacher = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    job = _job(db, teacher, job_id)
    if job.status not in ("created", "uploading"):
        raise ApiError(409, "CONFLICT", "Job is not accepting uploads.")
    dest = settings.storage_dir / job.id / "raw"
    dest.mkdir(parents=True, exist_ok=True)
    saved = []
    for f in files:
        data = await f.read()
        if len(data) > 20 * 1024 * 1024:
            raise ApiError(413, "PAYLOAD_TOO_LARGE", "File exceeds 20 MB.")
        ctype = f.content_type or "application/octet-stream"
        if ctype not in ("application/pdf", "image/jpeg", "image/png", "image/jpg") and not (f.filename or "").lower().endswith((".pdf", ".jpg", ".jpeg", ".png")):
            raise ApiError(415, "UNSUPPORTED_MEDIA_TYPE", "Invalid file type.")
        path = dest / (f.filename or "scan.bin")
        path.write_bytes(data)
        page_count = 1
        if ctype == "application/pdf" or path.suffix.lower() == ".pdf":
            try:
                from pypdf import PdfReader

                page_count = max(len(PdfReader(str(path)).pages), 1)
            except Exception:
                page_count = 1
        row = Upload(
            job_id=job.id,
            filename=f.filename or path.name,
            content_type=ctype,
            size_bytes=len(data),
            storage_path=str(path),
            page_count=page_count,
        )
        db.add(row)
        db.flush()
        saved.append(row)
    should_finalize = str(finalize).lower() in ("true", "1", "yes", "on")
    job.status = "queued" if should_finalize else "uploading"
    db.commit()
    if should_finalize:
        background.add_task(_run, job.id)
    return {
        "job_id": job.id,
        "status": job.status,
        "uploaded_files": [upload_out(u) for u in saved],
        "total_pages": sum(u.page_count for u in job.uploads),
        "finalize": should_finalize,
    }


@router.get("/{job_id}/uploads")
def list_uploads(job_id: str, teacher: Teacher = Depends(get_current_teacher), db: Session = Depends(get_db)):
    job = _job(db, teacher, job_id)
    return {"data": [upload_out(u) for u in job.uploads]}


@router.get("/{job_id}/submissions")
def list_submissions(
    job_id: str,
    flagged: bool | None = None,
    teacher: Teacher = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    job = _job(db, teacher, job_id)
    rows = [submission_summary(s) for s in job.submissions]
    if flagged is True:
        rows = [r for r in rows if r["flagged"]]
    return {"data": rows, "pagination": {"page": 1, "page_size": len(rows), "total_items": len(rows), "total_pages": 1}}


@router.get("/{job_id}/submissions/{submission_id}")
def get_submission(
    job_id: str,
    submission_id: str,
    request: Request,
    teacher: Teacher = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    job = _job(db, teacher, job_id)
    if job.status not in ("ready_for_review", "approved", "exported"):
        raise ApiError(409, "CONFLICT", "Job not yet ready_for_review.")
    sub = next((s for s in job.submissions if s.id == submission_id), None)
    if not sub:
        raise ApiError(404, "NOT_FOUND", "Submission not found.")
    problems = {p.id: p for p in job.assignment.problems} if job.assignment else {}
    base = str(request.base_url).rstrip("/") + "/api/v1"
    return submission_detail(sub, problems, base)


@router.put("/{job_id}/submissions/{submission_id}/student-mapping")
def map_student(
    job_id: str,
    submission_id: str,
    body: MappingIn,
    teacher: Teacher = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    job = _job(db, teacher, job_id)
    if job.status in ("approved", "exported"):
        raise ApiError(409, "CONFLICT", "Job is approved or exported.")
    sub = next((s for s in job.submissions if s.id == submission_id), None)
    if not sub:
        raise ApiError(404, "NOT_FOUND", "Submission not found.")
    if body.student_id:
        student = db.get(Student, body.student_id)
        if not student:
            raise ApiError(404, "NOT_FOUND", "Student not found.")
        sub.student_id = student.id
        sub.display_name = student.display_name
    elif body.display_name:
        sub.display_name = body.display_name
        sub.student_id = None
    else:
        raise ApiError(400, "VALIDATION_ERROR", "Provide student_id or display_name.")
    sub.mapping_source = "manual"
    db.commit()
    return {"submission_id": sub.id, "student": {"id": sub.student_id, "display_name": sub.display_name, "mapping_source": "manual"}}


@router.patch("/{job_id}/submissions/{submission_id}/grades/{grade_id}")
def override_grade(
    job_id: str,
    submission_id: str,
    grade_id: str,
    body: GradePatchIn,
    teacher: Teacher = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    job = _job(db, teacher, job_id)
    if job.status == "approved":
        raise ApiError(409, "CONFLICT", "Job is approved.")
    sub = next((s for s in job.submissions if s.id == submission_id), None)
    if not sub:
        raise ApiError(404, "NOT_FOUND", "Submission not found.")
    grade = next((g for g in sub.grades if g.id == grade_id), None)
    if not grade:
        raise ApiError(404, "NOT_FOUND", "Grade not found.")
    if body.score < 0 or body.score > grade.max_score:
        raise ApiError(400, "VALIDATION_ERROR", "Score out of range.")
    previous = grade.score
    grade.score = body.score
    if body.rubric_tier_id:
        grade.rubric_tier_id = body.rubric_tier_id
    if body.feedback is not None:
        grade.feedback = body.feedback
    override = {
        "score": body.score,
        "rubric_tier_id": grade.rubric_tier_id,
        "feedback": grade.feedback,
        "note": body.note,
        "overridden_at": utcnow().isoformat(),
        "overridden_by": teacher.id,
    }
    grade.teacher_override_json = json.dumps(override)
    db.add(
        AuditEvent(
            job_id=job.id,
            event_type="grade_overridden",
            actor_id=teacher.id,
            metadata_json=json.dumps(
                {"submission_id": sub.id, "grade_id": grade.id, "previous_score": previous, "new_score": body.score}
            ),
        )
    )
    db.commit()
    problem = db.get(Problem, grade.problem_id)
    return grade_out(grade, problem)


@router.post("/{job_id}/submissions/{submission_id}/flags/{flag_id}/resolve")
def resolve_flag(
    job_id: str,
    submission_id: str,
    flag_id: str,
    body: FlagResolveIn,
    teacher: Teacher = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    job = _job(db, teacher, job_id)
    flag = db.get(Flag, flag_id)
    if not flag:
        raise ApiError(404, "NOT_FOUND", "Flag not found.")
    flag.resolved = True
    flag.resolution = body.resolution
    flag.resolved_at = utcnow()
    flag.resolved_by = teacher.id
    db.commit()
    return flag_out(flag)


@router.post("/{job_id}/submissions/{submission_id}/review")
def mark_reviewed(
    job_id: str,
    submission_id: str,
    body: ReviewIn,
    teacher: Teacher = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    job = _job(db, teacher, job_id)
    sub = next((s for s in job.submissions if s.id == submission_id), None)
    if not sub:
        raise ApiError(404, "NOT_FOUND", "Submission not found.")
    sub.review_status = body.review_status
    sub.reviewed_at = utcnow()
    db.commit()
    return {"id": sub.id, "review_status": sub.review_status, "reviewed_at": sub.reviewed_at.isoformat()}


@router.post("/{job_id}/approve")
def approve(job_id: str, body: ApproveIn, teacher: Teacher = Depends(get_current_teacher), db: Session = Depends(get_db)):
    job = _job(db, teacher, job_id)
    if job.status != "ready_for_review":
        raise ApiError(409, "CONFLICT", "Job not in ready_for_review.")
    if any(s.mapping_source == "unmapped" and not s.display_name for s in job.submissions):
        raise ApiError(422, "UNPROCESSABLE_ENTITY", "Unmapped submissions remain.")
    job.status = "approved"
    job.approved_at = utcnow()
    job.approved_by = teacher.id
    event = AuditEvent(
        job_id=job.id,
        event_type="job_approved",
        actor_id=teacher.id,
        metadata_json=json.dumps({"note": body.note}),
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return {"id": job.id, "status": job.status, "approved_at": job.approved_at.isoformat(), "approved_by": teacher.id, "audit_event_id": event.id}


@router.get("/{job_id}/audit-trail")
def audit_trail(job_id: str, teacher: Teacher = Depends(get_current_teacher), db: Session = Depends(get_db)):
    job = _job(db, teacher, job_id)
    return {
        "data": [
            {
                "id": e.id,
                "event_type": e.event_type,
                "actor_id": e.actor_id,
                "timestamp": e.timestamp.isoformat(),
                "metadata": json.loads(e.metadata_json or "{}"),
            }
            for e in sorted(job.audit_events, key=lambda x: x.timestamp, reverse=True)
        ]
    }


@router.post("/{job_id}/exports", status_code=202)
def create_export(job_id: str, body: ExportIn, teacher: Teacher = Depends(get_current_teacher), db: Session = Depends(get_db)):
    job = _job(db, teacher, job_id)
    if job.status not in ("approved", "exported"):
        raise ApiError(403, "FORBIDDEN", "Job not approved.")
    problems = sorted(job.assignment.problems, key=lambda p: p.number)
    buf = io.StringIO()
    writer = csv.writer(buf)
    header = ["student", "total", "max"] + [f"p{p.number}" for p in problems] + [f"p{p.number}_feedback" for p in problems]
    writer.writerow(header)
    for sub in job.submissions:
        grades = {g.problem_id: g for g in sub.grades}
        total = sum(g.score for g in sub.grades)
        mx = sum(g.max_score for g in sub.grades)
        row = [sub.display_name or "Unmapped", total, mx]
        row += [grades[p.id].score if p.id in grades else "" for p in problems]
        row += [grades[p.id].feedback if p.id in grades else "" for p in problems]
        writer.writerow(row)
    dest = settings.storage_dir / job.id / "exports"
    dest.mkdir(parents=True, exist_ok=True)
    path = dest / f"grades.{body.format if body.format in ('csv',) else 'csv'}"
    path.write_text(buf.getvalue(), encoding="utf-8")
    export = Export(job_id=job.id, format="csv", status="ready", storage_path=str(path), size_bytes=path.stat().st_size)
    db.add(export)
    job.status = "exported"
    db.commit()
    db.refresh(export)
    return export_out(export)


@router.get("/{job_id}/exports")
def list_exports(job_id: str, teacher: Teacher = Depends(get_current_teacher), db: Session = Depends(get_db)):
    job = _job(db, teacher, job_id)
    return {"data": [export_out(e) for e in job.exports]}


@router.get("/{job_id}/exports/{export_id}")
def get_export(job_id: str, export_id: str, request: Request, teacher: Teacher = Depends(get_current_teacher), db: Session = Depends(get_db)):
    job = _job(db, teacher, job_id)
    export = next((e for e in job.exports if e.id == export_id), None)
    if not export:
        raise ApiError(404, "NOT_FOUND", "Export not found.")
    url = str(request.base_url).rstrip("/") + f"/api/v1/grading-jobs/{job.id}/exports/{export.id}/download"
    return export_out(export, download_url=url)


@router.get("/{job_id}/exports/{export_id}/download")
def download_export(job_id: str, export_id: str, teacher: Teacher = Depends(get_current_teacher), db: Session = Depends(get_db)):
    job = _job(db, teacher, job_id)
    export = next((e for e in job.exports if e.id == export_id), None)
    if not export:
        raise ApiError(404, "NOT_FOUND", "Export not found.")
    return FileResponse(export.storage_path, filename=Path(export.storage_path).name, media_type="text/csv")
