import json
from pathlib import Path

from .config import settings
from .models import Assignment, ClassRoom, Export, Flag, Grade, GradingJob, Problem, Submission, Teacher, Upload
from .pipeline import default_rubric


def iso(dt):
    return dt.isoformat() if dt else None


def teacher_out(t: Teacher, include_created=False):
    data = {"id": t.id, "email": t.email, "display_name": t.display_name}
    if include_created:
        data["created_at"] = iso(t.created_at)
    return data


def auth_out(t: Teacher, access: str, refresh: str):
    return {
        "user": teacher_out(t),
        "access_token": access,
        "refresh_token": refresh,
        "expires_in": 3600,
    }


def class_summary(c: ClassRoom):
    return {
        "id": c.id,
        "name": c.name,
        "student_count": len(c.students),
        "created_at": iso(c.created_at),
    }


def class_detail(c: ClassRoom):
    return {
        "id": c.id,
        "name": c.name,
        "students": [{"id": s.id, "display_name": s.display_name} for s in c.students],
        "created_at": iso(c.created_at),
    }


def problem_out(p: Problem):
    try:
        rubric = json.loads(p.rubric_json) if p.rubric_json else default_rubric(p.points)
    except json.JSONDecodeError:
        rubric = default_rubric(p.points)
    return {
        "id": p.id,
        "number": p.number,
        "prompt": p.prompt,
        "answer_key": p.answer_key,
        "points": p.points,
        "rubric": rubric,
        "equivalence_rules": {
            "allow_fraction_decimal": p.allow_fraction_decimal,
            "allow_symbolic": p.allow_symbolic,
        },
    }


def assignment_out(a: Assignment, include_problems=True):
    data = {
        "id": a.id,
        "title": a.title,
        "status": a.status,
        "class_id": a.class_id,
        "problem_count": len(a.problems),
        "total_points": sum(p.points for p in a.problems),
        "created_at": iso(a.created_at),
        "updated_at": iso(a.updated_at),
    }
    if include_problems:
        data["problems"] = [problem_out(p) for p in a.problems]
    return data


def job_out(j: GradingJob, detailed=False):
    flagged = 0
    for sub in j.submissions:
        if any(not f.resolved for g in sub.grades for f in g.flags):
            flagged += 1
    data = {
        "id": j.id,
        "assignment_id": j.assignment_id,
        "label": j.label,
        "status": j.status,
        "submission_count": len(j.submissions),
        "flagged_count": flagged,
        "progress": {
            "percent_complete": j.percent_complete,
            "stage": j.stage,
            "pages_processed": j.pages_processed,
            "pages_total": j.pages_total,
        },
        "created_at": iso(j.created_at),
        "started_at": iso(j.started_at),
        "completed_at": iso(j.completed_at),
        "approved_at": iso(j.approved_at),
        "approved_by": j.approved_by,
    }
    if detailed:
        data["upload"] = {
            "max_files": 50,
            "max_file_size_bytes": 20 * 1024 * 1024,
            "allowed_types": ["application/pdf", "image/jpeg", "image/png"],
        }
        data["upload_summary"] = {
            "file_count": len(j.uploads),
            "total_pages": j.pages_total or sum(u.page_count for u in j.uploads),
        }
        assignment = j.assignment
        data["class_id"] = assignment.class_id if assignment else None
        roster = []
        if assignment and assignment.class_id:
            classroom = next((c for c in j.teacher.classes if c.id == assignment.class_id), None)
            if classroom:
                roster = [{"id": s.id, "display_name": s.display_name} for s in classroom.students]
        data["roster"] = roster
    return data


def upload_out(u: Upload):
    return {
        "id": u.id,
        "filename": u.filename,
        "content_type": u.content_type,
        "size_bytes": u.size_bytes,
        "page_count": u.page_count,
        "uploaded_at": iso(u.uploaded_at),
    }


def submission_summary(s: Submission):
    total = sum(g.score for g in s.grades)
    max_score = sum(g.max_score for g in s.grades)
    flag_count = sum(1 for g in s.grades for f in g.flags if not f.resolved)
    return {
        "id": s.id,
        "student": {
            "id": s.student_id,
            "display_name": s.display_name,
            "mapping_source": s.mapping_source,
        },
        "page_refs": [s.page_image_path] if s.page_image_path else [],
        "total_score": total,
        "max_score": max_score,
        "flagged": flag_count > 0,
        "flag_count": flag_count,
        "review_status": s.review_status,
    }


def flag_out(f: Flag):
    return {
        "id": f.id,
        "type": f.type,
        "message": f.message,
        "resolved": f.resolved,
        "resolution": f.resolution,
        "resolved_at": iso(f.resolved_at),
        "resolved_by": f.resolved_by,
    }


def grade_out(g: Grade, problem: Problem | None):
    override = json.loads(g.teacher_override_json) if g.teacher_override_json else None
    return {
        "id": g.id,
        "problem_id": g.problem_id,
        "problem_number": problem.number if problem else None,
        "prompt": problem.prompt if problem else "",
        "answer_key": problem.answer_key if problem else "",
        "extracted_math": g.extracted_math,
        "extracted_math_latex": g.extracted_math_latex,
        "ocr_confidence": g.ocr_confidence,
        "score": g.score,
        "max_score": g.max_score,
        "rubric_tier_id": g.rubric_tier_id,
        "feedback": g.feedback,
        "rationale": g.rationale,
        "flags": [flag_out(f) for f in g.flags],
        "teacher_override": override,
    }


def submission_detail(s: Submission, problems: dict[str, Problem], request_base: str):
    pages = []
    if s.page_image_path:
        pages.append(
            {
                "id": Path(s.page_image_path).stem,
                "image_url": f"{request_base}/files/{s.job_id}/{Path(s.page_image_path).name}",
                "path": s.page_image_path,
            }
        )
    return {
        **submission_summary(s),
        "page_refs": pages,
        "grades": [grade_out(g, problems.get(g.problem_id)) for g in s.grades],
    }


def export_out(e: Export, download_url: str | None = None):
    data = {
        "id": e.id,
        "job_id": e.job_id,
        "format": e.format,
        "status": e.status,
        "size_bytes": e.size_bytes,
        "created_at": iso(e.created_at),
        "completed_at": iso(e.completed_at),
    }
    if download_url:
        data["download_url"] = download_url
    return data
