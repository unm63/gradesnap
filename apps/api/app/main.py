from fastapi import FastAPI
from fastapi.exceptions import HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pathlib import Path

from .config import settings
from .db import Base, engine
from .errors import http_exception_handler
from .routers import assignments, auth, classes, jobs

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name, version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",") if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_exception_handler(HTTPException, http_exception_handler)

prefix = settings.api_prefix
app.include_router(auth.router, prefix=prefix)
app.include_router(classes.router, prefix=prefix)
app.include_router(assignments.router, prefix=prefix)
app.include_router(jobs.router, prefix=prefix)


@app.get("/health")
def health():
    return {
        "ok": True,
        "service": "gradesnap-api",
        "openai_configured": bool(settings.openai_api_key),
    }


@app.get(f"{prefix}/files/{{job_id}}/{{filename}}")
def get_file(job_id: str, filename: str):
    path = settings.storage_dir / job_id / "pages" / filename
    if not path.exists():
        # search nested
        matches = list((settings.storage_dir / job_id).rglob(filename))
        if not matches:
            from .errors import ApiError

            raise ApiError(404, "NOT_FOUND", "File not found.")
        path = matches[0]
    return FileResponse(path)
