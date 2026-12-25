"""Grading pipeline (E5–E8). Stub OCR is pluggable; scoring uses exact + optional SymPy match."""

from __future__ import annotations

import base64
import concurrent.futures
import difflib
import json
import mimetypes
import re
from pathlib import Path

import struct
import zlib

from pypdf import PdfReader
from sqlalchemy.orm import Session

from .config import settings
from .models import (
    Assignment,
    Flag,
    Grade,
    GradingJob,
    Problem,
    Student,
    Submission,
    Upload,
    utcnow,
)


def run_pipeline(db: Session, job_id: str) -> None:
    job = db.get(GradingJob, job_id)
    if not job:
        return
    assignment = db.get(Assignment, job.assignment_id)
    problems = list(assignment.problems) if assignment else []
    roster: list[Student] = []
    if assignment and assignment.class_id:
        from .models import ClassRoom

        classroom = db.get(ClassRoom, assignment.class_id)
        if classroom:
            roster = list(classroom.students)

    job.status = "processing"
    job.started_at = utcnow()
    job.stage = "preprocessing"
    job.percent_complete = 10
    db.commit()

    pages = _materialize_pages(job)
    job.pages_total = len(pages)
    job.stage = "layout"
    job.percent_complete = 30
    db.commit()

    use_ai = assignment is not None and assignment.status == "ai_solve"
    try:
        if use_ai:
            _grade_with_ai(db, job, assignment, pages, roster)
        elif not problems:
            raise RuntimeError("This assignment has no problems or answer key. Add them under Assignments, then start a new job.")
        else:
            _grade_with_key(db, job, pages, problems, roster)
    except Exception as exc:
        job.status = "failed"
        job.stage = str(exc)[:240]
        db.commit()
        return

    job.stage = "flagging"
    job.percent_complete = 95
    job.status = "ready_for_review"
    job.completed_at = utcnow()
    job.percent_complete = 100
    job.stage = None
    db.commit()


def _grade_with_key(db: Session, job: GradingJob, pages: list[dict], problems: list[Problem], roster: list[Student]) -> None:
    job.stage = "ocr"
    job.percent_complete = 55
    db.commit()
    job.stage = "mapping"
    for index, page in enumerate(pages):
        student, source = _map_student(page["filename"], roster, index)
        sub = Submission(
            job_id=job.id,
            student_id=student.id if student else None,
            display_name=student.display_name if student else page.get("hint_name"),
            mapping_source=source,
            page_image_path=page["path"],
        )
        db.add(sub)
        db.flush()
        for problem in problems:
            extracted, confidence = _ocr_answer(page, problem, index)
            score, tier, rationale = _score(extracted, problem)
            feedback = _feedback(extracted, problem, score, tier)
            _add_grade(db, sub, problem, extracted, confidence, score, tier, feedback, rationale, source)
        job.pages_processed = index + 1


def _grade_with_ai(db: Session, job: GradingJob, assignment: Assignment | None, pages: list[dict], roster: list[Student]) -> None:
    if assignment is None:
        raise RuntimeError("AI grading needs a job assignment to store solved problems.")
    job.stage = "ai_solve"
    job.percent_complete = 55
    db.commit()
    for index, page in enumerate(pages):
        payload = _vision_grade(Path(page["path"]))
        hint = payload.get("student_name") or page.get("hint_name")
        student, source = _map_student(str(hint or page["filename"]), roster, index)
        mapped_source = source if student else ("unmapped" if not hint else "name_ocr")
        sub = Submission(
            job_id=job.id,
            student_id=student.id if student else None,
            display_name=student.display_name if student else hint,
            mapping_source=mapped_source,
            page_image_path=page["path"],
        )
        db.add(sub)
        db.flush()
        items = payload.get("problems") or []
        if not items:
            problem = _ensure_problem(
                db,
                assignment,
                {"number": 1, "prompt": "Unreadable page", "expected_answer": "", "points": 5},
            )
            grade = _add_grade(
                db,
                sub,
                problem,
                "",
                0.2,
                0,
                "zero",
                "Could not read problems on this scan.",
                str(payload.get("notes") or "Vision model returned no problems."),
                mapped_source,
            )
            db.add(Flag(grade_id=grade.id, type="unreadable_scan", message=grade.rationale))
        for item in items:
            problem = _ensure_problem(db, assignment, item)
            extracted = str(item.get("student_answer") or "").strip()
            points = max(int(item.get("points") or problem.points or 5), 1)
            problem.points = points
            score = int(item.get("score") if item.get("score") is not None else 0)
            score = max(0, min(score, points))
            confidence = float(item.get("confidence") or 0.7)
            if score >= points:
                tier = "full"
            elif score <= 0:
                tier = "zero"
            else:
                tier = "method"
            feedback = str(item.get("feedback") or "")
            rationale = str(item.get("rationale") or "AI solved the problem independently, then compared student work.")
            grade = _add_grade(db, sub, problem, extracted, confidence, score, tier, feedback, rationale, mapped_source)
            db.add(
                Flag(
                    grade_id=grade.id,
                    type="ai_generated_key",
                    message="Answer key was solved by AI from the paper, not entered by the teacher. Confirm before approving.",
                )
            )
        job.pages_processed = index + 1
        db.commit()


def _add_grade(
    db: Session,
    sub: Submission,
    problem: Problem,
    extracted: str,
    confidence: float,
    score: int,
    tier: str,
    feedback: str,
    rationale: str,
    source: str,
) -> Grade:
    grade = Grade(
        submission_id=sub.id,
        problem_id=problem.id,
        extracted_math=extracted,
        extracted_math_latex=extracted,
        ocr_confidence=confidence,
        score=score,
        max_score=problem.points,
        rubric_tier_id=tier,
        feedback=feedback,
        rationale=rationale,
    )
    db.add(grade)
    db.flush()
    if confidence < settings.ocr_confidence_threshold:
        db.add(Flag(grade_id=grade.id, type="low_ocr_confidence", message=f"OCR confidence below threshold ({confidence:.2f})"))
    if not extracted.strip():
        db.add(Flag(grade_id=grade.id, type="blank_response", message="No extracted work for this problem."))
    if source == "unmapped":
        db.add(Flag(grade_id=grade.id, type="unmapped_student", message="Student identity needs teacher mapping."))
    if tier == "method":
        db.add(Flag(grade_id=grade.id, type="ambiguous_partial_credit", message="Partial credit applied; confirm against shown work."))
    return grade


def _ensure_problem(db: Session, assignment: Assignment, item: dict) -> Problem:
    number = int(item.get("number") or 1)
    existing = next((p for p in assignment.problems if p.number == number), None)
    prompt = str(item.get("prompt") or "")
    key = str(item.get("expected_answer") or "")
    points = max(int(item.get("points") or 5), 1)
    if existing:
        if prompt:
            existing.prompt = prompt
        if key:
            existing.answer_key = key
        existing.points = points
        return existing
    problem = Problem(
        assignment_id=assignment.id,
        number=number,
        prompt=prompt,
        answer_key=key,
        points=points,
        rubric_json=json.dumps(default_rubric(points)),
    )
    db.add(problem)
    db.flush()
    assignment.problems.append(problem)
    return problem


def extract_answer_key(image_path: Path) -> dict:
    cleaned = []
    text = ""
    try:
        text = _local_ocr_text(image_path)
        cleaned = _problems_from_ocr_text(text)
    except Exception as exc:
        if not text:
            raise RuntimeError(f"Could not read the key image on this PC: {exc}") from exc
        cleaned = []
    if not cleaned:
        snippet = (text or "").strip()
        extra = f" Windows OCR saw: {snippet[:240]}" if snippet else " Windows OCR returned no text."
        raise RuntimeError(
            "Could not split that key image into numbered answers."
            + extra
            + " Type the answers below while looking at the photo."
        )
    return {"title": "Answer key from image", "problems": _dedupe_problems(cleaned), "ocr_text": text}


def _local_ocr_text(image_path: Path) -> str:
    import asyncio

    async def _run() -> str:
        from winrt.windows.graphics.imaging import BitmapDecoder
        from winrt.windows.media.ocr import OcrEngine
        from winrt.windows.storage import FileAccessMode, StorageFile

        file = await StorageFile.get_file_from_path_async(str(image_path.resolve()))
        stream = await file.open_async(FileAccessMode.READ)
        decoder = await BitmapDecoder.create_async(stream)
        bitmap = await decoder.get_software_bitmap_async()
        engine = OcrEngine.try_create_from_user_profile_languages()
        if engine is None:
            raise RuntimeError("Windows OCR is not available on this PC.")
        result = await engine.recognize_async(bitmap)
        return (result.text or "").strip()

    def _in_thread() -> str:
        return asyncio.run(_run())

    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
        return pool.submit(_in_thread).result(timeout=60)


_ROMAN = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8, "IX": 9, "X": 10}

# "2. Find" / "I. Solve" — number + period + space + letter. Skips math like "x = 4. 3" (next char is a digit).
_BLOB_HEADER = re.compile(
    r"(?:(?<=^)|(?<=[\s.]))(I{1,3}|IV|VI{0,3}|IX|X|\d{1,2})\.\s+(?=[A-Za-z(])",
    re.I,
)


def _parse_item_number(token: str) -> int | None:
    raw = (token or "").strip().upper().replace("L", "I")
    if raw in _ROMAN:
        return _ROMAN[raw]
    if raw.isdigit():
        number = int(raw)
        if 1 <= number <= 40:
            return number
    return None


def _problems_from_ocr_text(text: str) -> list[dict]:
    blob = re.sub(r"\s+", " ", text or "").strip()
    matches = list(_BLOB_HEADER.finditer(blob))
    items: list[dict] = []
    expected = 1
    for index, match in enumerate(matches):
        number = _parse_item_number(match.group(1))
        if number is None:
            continue
        if items and not (number == expected or number == expected + 1):
            continue
        if not items and number not in (1, 2):
            continue
        end = len(blob)
        for later in matches[index + 1 :]:
            later_n = _parse_item_number(later.group(1))
            if later_n is not None and later_n > number:
                end = later.start()
                break
        body = blob[match.end() : end].strip(" .")
        items.append({"number": number, "prompt": "", "answer_key": body, "points": 5})
        expected = number + 1
    return _dedupe_problems(items)


def _dedupe_problems(items: list[dict]) -> list[dict]:
    by_number: dict[int, dict] = {}
    for item in items:
        number = int(item.get("number") or 0)
        if number < 1:
            continue
        existing = by_number.get(number)
        key = str(item.get("answer_key") or "").strip()
        if existing is None:
            by_number[number] = {**item, "number": number, "answer_key": key}
            continue
        old = str(existing.get("answer_key") or "")
        if len(key) > len(old):
            existing["answer_key"] = key
        prompt = str(item.get("prompt") or "").strip()
        if prompt and len(prompt) > len(str(existing.get("prompt") or "")):
            existing["prompt"] = prompt
    return [by_number[n] for n in sorted(by_number)]


def _vision_grade(image_path: Path) -> dict:
    prompt = (
        "You are grading a handwritten K-12 math paper. The teacher did not provide an answer key. "
        "Read every problem on the page. For each problem: (1) transcribe the prompt, "
        "(2) solve it yourself independently — do not treat the student's writing as the key, "
        "(3) transcribe what the student wrote, (4) score the student against your solution. "
        "Return JSON only with this shape: "
        '{"student_name": string or null, "notes": string, "problems": ['
        '{"number": int, "prompt": string, "expected_answer": string, "student_answer": string, '
        '"points": int, "score": int, "confidence": number between 0 and 1, "feedback": string, "rationale": string}'
        "]}. If you cannot read the page, return an empty problems array and explain in notes."
    )
    return _openai_vision(image_path, prompt)


def _openai_vision(image_path: Path, prompt: str) -> dict:
    if not settings.openai_api_key:
        raise RuntimeError(
            "Set OPENAI_API_KEY in the GradeSnap .env file so the model can read the image."
        )
    if not image_path.exists() or image_path.stat().st_size < 80:
        raise RuntimeError("Scan image is missing or too small to read.")
    mime = mimetypes.guess_type(image_path.name)[0] or "image/png"
    b64 = base64.b64encode(image_path.read_bytes()).decode("ascii")
    import httpx

    url = settings.openai_base_url.rstrip("/") + "/chat/completions"
    body = {
        "model": settings.openai_model,
        "temperature": 0,
        "response_format": {"type": "json_object"},
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}},
                ],
            }
        ],
    }
    with httpx.Client(timeout=120.0) as client:
        res = client.post(
            url,
            headers={"Authorization": f"Bearer {settings.openai_api_key}", "Content-Type": "application/json"},
            json=body,
        )
    if res.status_code == 429:
        raise RuntimeError(
            "OpenAI has no credits left, so GradeSnap cannot read this image. "
            "Add credits at platform.openai.com billing, or type the answer key by hand while looking at the photo."
        )
    if res.status_code >= 400:
        raise RuntimeError(f"Vision grading failed ({res.status_code}): {res.text[:300]}")
    content = res.json()["choices"][0]["message"]["content"]
    return _parse_model_json(content)


def _parse_model_json(text: str) -> dict:
    raw = (text or "").strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?", "", raw).strip()
        raw = re.sub(r"```$", "", raw).strip()
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise RuntimeError("Vision model did not return a JSON object.")
    data.setdefault("problems", [])
    return data


def _materialize_pages(job: GradingJob) -> list[dict]:
    pages: list[dict] = []
    dest_root = settings.storage_dir / job.id / "pages"
    dest_root.mkdir(parents=True, exist_ok=True)
    for upload in job.uploads:
        src = Path(upload.storage_path)
        if upload.content_type == "application/pdf" or src.suffix.lower() == ".pdf":
            reader = PdfReader(str(src))
            for i, _page in enumerate(reader.pages):
                hint = src.stem
                out = dest_root / f"{upload.id}_{i + 1}.png"
                _placeholder_image(out, f"{hint} p{i + 1}")
                pages.append({"path": str(out), "filename": f"{hint}-p{i + 1}", "hint_name": None})
        else:
            out = dest_root / f"{upload.id}{src.suffix or '.png'}"
            if src.exists():
                out.write_bytes(src.read_bytes())
            else:
                _placeholder_image(out, src.stem)
            pages.append({"path": str(out), "filename": src.stem, "hint_name": _name_from_filename(src.stem)})
    if not pages:
        out = dest_root / "empty.png"
        _placeholder_image(out, "empty")
        pages.append({"path": str(out), "filename": "empty", "hint_name": None})
    return pages


def _placeholder_image(path: Path, label: str) -> None:
    """Write a tiny PNG without Pillow (Python 3.14 Windows has no Pillow wheel)."""
    width, height = 16, 16
    rgb = (248, 246, 241)
    raw = b"".join(b"\x00" + bytes(rgb) * width for _ in range(height))

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def _name_from_filename(stem: str) -> str | None:
    cleaned = re.sub(r"[_-]+", " ", stem).strip()
    if cleaned and not cleaned.lower().startswith("scan"):
        return cleaned
    return None


def _map_student(filename: str, roster: list[Student], index: int) -> tuple[Student | None, str]:
    hint = (_name_from_filename(filename) or "").lower()
    if hint and roster:
        names = [s.display_name for s in roster]
        match = difflib.get_close_matches(hint, [n.lower() for n in names], n=1, cutoff=0.55)
        if match:
            chosen = next(s for s in roster if s.display_name.lower() == match[0])
            return chosen, "name_ocr"
        for student in roster:
            if student.display_name.lower() in hint or hint in student.display_name.lower():
                return student, "name_ocr"
    return None, "unmapped"


def _ocr_answer(page: dict, problem: Problem, page_index: int) -> tuple[str, float]:
    """Stub OCR: uses filename/page heuristics. Swap this function for Mathpix / VLM."""
    key = (problem.answer_key or "").strip()
    stem = page["filename"].lower()
    if "blank" in stem:
        return "", 0.4
    if "wrong" in stem or page_index % 7 == 6:
        return _mutate_wrong(key), 0.62
    if page_index % 5 == 4:
        return key, 0.72
    return key, 0.96


def _mutate_wrong(key: str) -> str:
    if not key:
        return "x = 0"
    return key + "+1"


def _normalize(expr: str) -> str:
    return re.sub(r"\s+", "", expr.lower().replace("=", ""))


def _score(extracted: str, problem: Problem) -> tuple[int, str, str]:
    key = problem.answer_key.strip()
    if not extracted.strip():
        return 0, "zero", "Blank response."
    if _normalize(extracted) == _normalize(key):
        return problem.points, "full", "Answer matches key."
    if problem.allow_fraction_decimal and _symbolic_equal(extracted, key):
        return problem.points, "full", "Equivalent form of the answer key."
    method_pts = max(problem.points // 2, 1) if problem.points > 1 else 0
    return method_pts, "method", "Setup may be related; final value does not match the key."


def _symbolic_equal(a: str, b: str) -> bool:
    try:
        import sympy as sp

        ea = sp.simplify(sp.sympify(a.replace("=", "-(") + ")" if "=" in a else a))
        eb = sp.simplify(sp.sympify(b.replace("=", "-(") + ")" if "=" in b else b))
        return bool(sp.simplify(ea - eb) == 0)
    except Exception:
        return False


def _feedback(extracted: str, problem: Problem, score: int, tier: str) -> str:
    if tier == "full":
        return "Correct."
    if tier == "zero":
        return "No work or answer recorded for this problem."
    return f"Check this against the key ({problem.answer_key}). Extracted: {extracted or '—'}"


def default_rubric(points: int) -> dict:
    return {
        "type": "tiered",
        "tiers": [
            {"id": "full", "label": "Full credit", "points": points, "criteria": "Correct simplified answer"},
            {"id": "method", "label": "Method only", "points": max(points // 2, 0), "criteria": "Correct method, arithmetic error"},
            {"id": "zero", "label": "No credit", "points": 0, "criteria": "Incorrect approach or blank"},
        ],
    }
