# GradeSnap

Turn stacks of handwritten math papers into **draft grades and feedback**. Teachers upload scans, define an answer key and partial-credit rubric, review AI-generated scores, and export CSV after approval.

**Scope:** K–12 math teachers (MVP). The teacher remains the official grader.

This repository now includes both **product docs** and a **runnable MVP codebase**.

---

## What’s in the repo

| Path | Role |
|------|------|
| `apps/web` | Teacher web app (React + Vite) |
| `apps/api` | REST API + SQLite + pipeline runner (FastAPI) |
| `apps/worker` | Optional standalone pipeline runner |
| `docs/` | PRD, architecture, API contracts, epics, engineering backlog |
| `docs/ENGINEERING-BACKLOG.md` | Epics → stories → UI/API/pipeline/DB tasks |

---

## Teacher journey (implemented)

1. Sign up / log in (tenant-isolated by teacher)
2. Optional class roster
3. Create assignment (problems, answer key, partial-credit tiers)
4. Start a grading job and upload PDF/images
5. Pipeline: split pages → stub OCR → map students → score vs key → flag low confidence
6. Review workspace: flagged filter, side-by-side scan, override, map name, approve
7. CSV export **only after approve**

Handwriting OCR is **pluggable**. Default mode is a **stub** so you can demo the full product without a vision vendor. Swap `_ocr_answer` in `apps/api/app/pipeline.py` for Mathpix / GPT-4 Vision / TrOCR.

---

## Run locally

You need **Python 3.11+** and **Node 20+**.

### 1. API

```bash
cd apps/api
python -m venv .venv
# Windows:
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Health check: http://127.0.0.1:8000/health  
OpenAPI: http://127.0.0.1:8000/docs

### 2. Web app

```bash
cd apps/web
npm install
npm run dev
```

Open http://localhost:5173 — Vite proxies `/api` to the API.

### Demo path

1. Sign up as a teacher
2. Create a class (optional) and an assignment with answer keys
3. New job → upload PNG/JPG pages (or a PDF)
4. Wait a few seconds for `ready for review`
5. Override flagged items → **Approve & lock** → **Export CSV**

---

## Documentation map

| Start here | Document |
|------------|----------|
| Architecture in plain language | [docs/ARCHITECTURE-GUIDE.md](./docs/ARCHITECTURE-GUIDE.md) |
| Product requirements | [docs/PRD.md](./docs/PRD.md) |
| System architecture | [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md) |
| API contracts | [docs/API.md](./docs/API.md) |
| Epics & user stories | [docs/EPICS-AND-STORIES.md](./docs/EPICS-AND-STORIES.md) |
| Engineering tasks / sprints | [docs/ENGINEERING-BACKLOG.md](./docs/ENGINEERING-BACKLOG.md) |
| Dependencies & priority | [docs/DEPENDENCY-MAP.md](./docs/DEPENDENCY-MAP.md), [docs/PRIORITY.md](./docs/PRIORITY.md) |

---

## Stack (MVP)

- **UI:** React, Vite
- **API:** FastAPI, JWT, SQLAlchemy, SQLite (swap `DATABASE_URL` for Postgres later)
- **Pipeline:** in-process worker (page split via pypdf, scoring via string + optional SymPy)
- **Storage:** local `data/storage` (S3-compatible later)
