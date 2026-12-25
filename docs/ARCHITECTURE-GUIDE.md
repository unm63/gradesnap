# GradeSnap Architecture — Reader's Guide

Plain-language companion to [ARCHITECTURE.md](./ARCHITECTURE.md) and [API.md](./API.md). Read this first if the full architecture doc feels dense.

---

## 1. One-sentence summary

**GradeSnap** is a batch pipeline: a teacher defines an assignment and uploads a stack of scans; the system reads handwriting and drafts grades in the background; the teacher reviews flagged work and exports final results.

The teacher is always the official grader. The AI only does the first pass.

---

## 2. Mental model: four layers

Think top-to-bottom. Each layer only talks to the layer below it (mostly).

| Layer | What it is | You can ignore… |
|-------|------------|-----------------|
| **1. Browser (teacher UI)** | Web app for setup, upload, review, export | Implementation details of React vs. other |
| **2. API (application services)** | HTTP endpoints that save data and start jobs | How many microservices vs. one monolith in prototype |
| **3. Pipeline (workers)** | Long-running OCR and grading steps | Individual ML models until you build that epic |
| **4. Data (storage)** | Database, file storage, job queue | Vendor names (Postgres, S3, Redis) |

**Key idea:** Layers 1–2 are **interactive** (teacher waits seconds). Layer 3 is **async** (teacher waits up to ~60 minutes for a class set).

---

## 3. The happy path in six steps

Match this to ARCHITECTURE §4.1:

```
1. SETUP     Teacher creates assignment (problems, answer key, rubric)
2. INGEST    Teacher uploads PDF/images
3. PROCESS   Workers: preprocess → layout → OCR → map students → grade → flag
4. NOTIFY    Job status becomes "ready for review"
5. REVIEW    Teacher fixes overrides, resolves flags, approves
6. PUBLISH   Teacher exports CSV or PDF
```

If you remember nothing else, remember **setup → upload → wait → review → approve → export**.

---

## 4. Sync vs. async (critical boundary)

| Teacher action | Pattern | Why |
|----------------|---------|-----|
| Create/edit assignment | **Sync** — immediate response | Small JSON, quick validation |
| Upload files | **Sync start** — then async processing | Upload finishes; grading runs in background |
| Wait for grades | **Async** — poll or SSE | OCR/grading is heavy |
| Override a score | **Sync** | Teacher expects instant save |
| Generate PDF export | **Sync or short async** | May take a few seconds for 30 students |

The **API** exposes sync operations. The **pipeline** is never called directly by the browser — only workers consume the queue.

---

## 5. Component cheat sheet

### Teacher-facing (what the product feels like)

| Name in doc | Plain English |
|-------------|---------------|
| Web Application | "Create assignment + upload scans + see job progress" |
| Review Console | "Side-by-side paper and AI grade; fix mistakes" |
| Export Service | "Download CSV/PDF after I approve" |

These are **UI areas**, not necessarily three separate deployables. In prototype, one web app + one API is fine.

### Application layer (API services)

| Service | Plain English |
|---------|---------------|
| Assignment Service | Stores problems, keys, rubrics |
| Ingestion Orchestrator | Accepts uploads, stores files, kicks off job |
| Grading Job Manager | Tracks status: queued → processing → ready → approved |
| Audit & Approval Service | Saves overrides, approval, audit trail |
| Export Service | Builds downloadable files |

### Pipeline (workers — no direct HTTP)

| Stage | Plain English |
|-------|---------------|
| Document Preprocessor | Clean up scan, split PDF into pages |
| Layout & Segmentation | Find "Problem 3" and crop that region |
| Math OCR / HTR | Read handwriting as math |
| Student Mapping | Match pages to student names |
| Answer Matcher | Compare to answer key |
| Partial-Credit Engine | Apply rubric tiers |
| Feedback Generator | Write short comments |
| Confidence & Flagging | Mark uncertain items for teacher |

---

## 6. How API contracts fit in

[API.md](./API.md) is the **contract between browser and application layer (layer 2)**.

It does **not** define internal pipeline APIs (those are implementation choices).

### How to read API.md

1. **§2 Conventions** — Auth (Bearer JWT), error shape, pagination. Read once.
2. **§3 Auth** — Login/register; required for MVP multi-teacher use.
3. **§5 Assignments** — Maps to Assignment Service + FR-02, FR-03.
4. **§6–7 Grading jobs & uploads** — Maps to Ingestion + Job Manager + FR-01.
5. **§8–9 Submissions, grades, flags** — Maps to Review Console + Audit + FR-09, FR-10.
6. **§10–11 Approve & export** — Human sign-off + FR-12.
7. **§12 Endpoint summary** — Quick lookup table.
8. **§13 MVP workflow** — Ordered API call sequence for one grading run.

### API ↔ architecture mapping

| API section | Architecture component |
|-------------|------------------------|
| `/assignments` | Assignment Service |
| `/grading-jobs`, `/uploads` | Ingestion Orchestrator + Grading Job Manager |
| `/grading-jobs/{id}/events` | Grading Job Manager (SSE progress) |
| `/classes`, `/submissions`, student-mapping | Student Mapping Service |
| `/grades`, `/flags`, `/approve`, audit | Audit & Approval Service |
| `/exports` | Export Service |

Pipeline stages have **no public endpoints** — progress appears via job status and submission payloads after processing.

---

## 7. What §6 "ambiguities" means

ARCHITECTURE §6 is not extra features — it lists **decisions not yet locked in the PRD**. Until product answers them, engineering must assume defaults (documented in API §14).

Examples:

- OCR: buy a vendor vs. self-host?
- Auth: simple email login vs. district SSO?
- Export: generic CSV vs. PowerSchool format?

When you prioritize work, **resolve ambiguities that block an epic** before building that epic.

---

## 8. Suggested reading order

| Order | Document | Goal |
|-------|----------|------|
| 1 | This guide | Big picture |
| 2 | PRD §6–7, §8.1 | What MVP must do |
| 3 | ARCHITECTURE §2–4 | Components and flow |
| 4 | [PRODUCT-BACKLOG.md](./PRODUCT-BACKLOG.md) | Epics, features, stories |
| 5 | [DEPENDENCY-MAP.md](./DEPENDENCY-MAP.md) | Build order |
| 6 | [PRIORITY.md](./PRIORITY.md) | What to do first |
| 7 | API §12–13 | Concrete endpoints when implementing UI/API |

---

## 9. Document history

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-09-21 | Initial reader's guide |
