"""Optional standalone worker entry. Local MVP runs the pipeline in the API process."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "apps" / "api"))

from app.db import SessionLocal  # noqa: E402
from app.pipeline import run_pipeline  # noqa: E402


if __name__ == "__main__":
    job_id = sys.argv[1] if len(sys.argv) > 1 else None
    if not job_id:
        print("Usage: python run_worker.py <job_id>")
        raise SystemExit(1)
    db = SessionLocal()
    try:
        run_pipeline(db, job_id)
        print(f"Finished job {job_id}")
    finally:
        db.close()
