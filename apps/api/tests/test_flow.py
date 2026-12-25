"""Vertical slice: register → assignment → job → pipeline → approve → export."""

from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app
from app.pipeline import run_pipeline
from app.db import SessionLocal


client = TestClient(app)


def test_teacher_journey(tmp_path, monkeypatch):
    from app import config

    monkeypatch.setattr(config.settings, "storage_dir", tmp_path)

    r = client.post(
        "/api/v1/auth/register",
        json={"email": "t@school.edu", "password": "securePass1", "display_name": "Taylor"},
    )
    assert r.status_code == 201, r.text
    token = r.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    cls = client.post(
        "/api/v1/classes",
        headers=headers,
        json={"name": "Algebra 1", "students": [{"display_name": "Alex Johnson"}]},
    )
    assert cls.status_code == 201
    class_id = cls.json()["id"]

    asg = client.post(
        "/api/v1/assignments",
        headers=headers,
        json={
            "title": "Quiz 1",
            "class_id": class_id,
            "problems": [{"number": 1, "prompt": "2+2", "answer_key": "4", "points": 5}],
        },
    )
    assert asg.status_code == 201, asg.text
    assignment_id = asg.json()["id"]

    job = client.post(
        "/api/v1/grading-jobs",
        headers=headers,
        json={"assignment_id": assignment_id, "label": "Period 3"},
    )
    assert job.status_code == 201
    job_id = job.json()["id"]

    scan = tmp_path / "Alex Johnson.png"
    scan.write_bytes(b"\x89PNG\r\n\x1a\n" + b"0" * 20)
    with scan.open("rb") as fh:
        up = client.post(
            f"/api/v1/grading-jobs/{job_id}/uploads",
            headers=headers,
            files={"files": ("Alex Johnson.png", fh, "image/png")},
            data={"finalize": "false"},
        )
    assert up.status_code == 202, up.text

    db = SessionLocal()
    try:
        run_pipeline(db, job_id)
    finally:
        db.close()

    ready = client.get(f"/api/v1/grading-jobs/{job_id}", headers=headers)
    assert ready.json()["status"] == "ready_for_review"

    subs = client.get(f"/api/v1/grading-jobs/{job_id}/submissions", headers=headers)
    assert subs.json()["data"]

    blocked = client.post(
        f"/api/v1/grading-jobs/{job_id}/exports",
        headers=headers,
        json={"format": "csv"},
    )
    assert blocked.status_code == 403

    approved = client.post(
        f"/api/v1/grading-jobs/{job_id}/approve",
        headers=headers,
        json={"confirm": True, "note": "ok"},
    )
    assert approved.status_code == 200, approved.text

    exported = client.post(
        f"/api/v1/grading-jobs/{job_id}/exports",
        headers=headers,
        json={"format": "csv"},
    )
    assert exported.status_code == 202
