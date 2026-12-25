# GradeSnap — Backlog, Epics, User Stories & Engineering Tasks

This document contains the complete product hierarchy for GradeSnap, broken down into Epics, User Stories, and Technical Execution Tasks (UI, API, Pipeline, DB) for sprint planning.

The runnable project lives in `apps/web` (UI), `apps/api` (API + DB), and `apps/worker` (pipeline).

---

## Hierarchy Legend

- **Epic (E):** Broad feature domain or user journey phase.
- **User Story (US):** Specific deliverable feature (`As a... I want... so that...`).
- **Tasks (T):** Engineering & design implementation items required to complete the story.

**Status:** ✅ in the MVP codebase · 🔌 pluggable / stub · ⏭ post-MVP polish

---

## Epic Overview Map

| Epic ID | Name | Teacher Journey Step | MVP Priority |
|---------|------|----------------------|--------------|
| E1 | Account & Security | Before everything | P0 (Must-have) |
| E2 | Class Roster | Setup (Optional) | P1 (Should-have) |
| E3 | Assignment Setup | Step 1 — Setup | P0 (Must-have) |
| E4 | Upload & Grading Jobs | Step 2 — Ingest | P0 (Must-have) |
| E5 | Page & Problem Layout | Step 3 — Process (System) | P0 (Must-have) |
| E6 | Read Handwritten Math | Step 3 — Process (Vision AI) | P0 (Must-have) |
| E7 | Student Mapping | Step 3 — Process (System) | P0 (Must-have) |
| E8 | Score & Feedback | Step 4 — Grade (Evaluation AI) | P0 (Must-have) |
| E9 | Review & Approve | Step 5 — Review (Human-in-the-Loop) | P0 (Must-have) |
| E10 | Export Results | Step 6 — Publish | P0 (Must-have) |
| E11 | Privacy, Audit & Ops | Cross-cutting Foundation | P0 (Must-have) |

---

## Detailed Breakdown: Epics, Stories & Technical Tasks

### Epic 1: Account & Security

**Outcome:** Secure login and complete tenant data isolation for teachers.

**US-1.1 [P0]: Account Registration**

> As a math teacher, I want to create an account with email and password, so that my assignments and scans are saved to me only.

- ✅ Task 1.1a (UI): Sign Up form with email, password, and password strength validator.
- ✅ Task 1.1b (API): `POST /api/v1/auth/register` with bcrypt password hashing.
- ✅ Task 1.1c (DB): `teachers` table with unique constraint on email.

**US-1.2 [P0]: Authentication & Session Persistence**

> As a math teacher, I want to log in and remain signed in while I grade, so that I don’t lose work mid-session.

- ✅ Task 1.2a (UI): Login view and JWT refresh handler.
- ✅ Task 1.2b (API): `POST /api/v1/auth/login` and `POST /api/v1/auth/refresh`.

**US-1.3 [P0]: FERPA-Compliant Data Isolation**

> As a math teacher, I want my class scans and grades hidden from other users, so that I meet student privacy expectations.

- ✅ Task 1.3a (Backend): Scope all queries by `teacher_id` (cross-tenant → 404).

---

### Epic 2: Class Roster

**Outcome:** Pre-populate student names to speed up test matching.

**US-2.1 [P1]: Create & Manage Class Roster**

> As a math teacher, I want to create a class with a list of student names, so that I don’t re-type names every assignment.

- ✅ Task 2.1a (UI): Roster management (bulk paste student names or single add).
- ✅ Task 2.1b (API): `POST /api/v1/classes` and `POST /api/v1/classes/{id}/students`.

---

### Epic 3: Assignment Setup

**Outcome:** Define assignment key, rubrics, and point distributions.

**US-3.1 [P0]: Create Assignment Structure**

> As a math teacher, I want to create an assignment with a title and numbered problems, so that the system knows what it is grading.

- ✅ Task 3.1a (UI): Dynamic Assignment Builder (add/remove problems).
- ✅ Task 3.1b (DB): `assignments` and `problems` (1-to-many).

**US-3.2 [P0]: Answer Key Definition**

> As a math teacher, I want to enter the correct answer for each problem, so that student work can be checked automatically.

- ✅ Task 3.2a (UI): Math/plain answer field per problem.
- ✅ Task 3.2b (API): Save canonical answers (plain/LaTeX strings).

**US-3.3 [P0]: Partial Credit Tiers**

> As a math teacher, I want to set partial-credit tiers per problem, so that grades match how I actually award points.

- ✅ Task 3.3a (UI): Default full / method / zero tiers from point value.

---

### Epic 4: Upload & Grading Jobs

**Outcome:** Batch upload physical papers and track processing state.

**US-4.1 [P0]: Batch PDF/Image Upload**

> As a math teacher, I want to upload a PDF or a batch of images for one grading job, so that I don’t scan pages one-by-one.

- ✅ Task 4.1a (UI): Drag-and-drop uploader for multi-page PDF and JPG/PNG.
- ✅ Task 4.1b (API): Multipart upload to local object store (`data/storage`).

**US-4.2 [P0]: Upload validation**

> As a math teacher, I want clear errors if file type or size is invalid.

- ✅ Task 4.2a (UI/API): Client checks + API 413/415.

**US-4.3 [P0]: Job Status Tracker**

> As a math teacher, I want to see if my job is queued, processing, or ready for review, so that I know when to come back.

- ✅ Task 4.3a (UI): Dashboard job cards with state badges.
- ✅ Task 4.3b (Backend): Polling `GET /api/v1/grading-jobs/{id}` and SSE `GET .../events`.

---

### Epic 5: Page & Problem Layout (Pipeline)

**Outcome:** Process multi-page PDFs into problem-level crops.

**US-5.1 [P0]: Page Splitting & Deskewing**

> As the system, I want to split PDFs into pages and normalize orientation, so downstream steps get consistent images.

- ✅ Task 5.1a (Pipeline): PDF page split via pypdf; images copied as pages.

**US-5.2 [P0]: Problem Bounding Box Crop**

> As the system, I want to segment each page by problem number, so that grades attach to the right question.

- 🔌 Task 5.2a (Pipeline): Logical problem attachment (one page → N problems). Real layout-model crops can replace the stub.

---

### Epic 6: Read Handwritten Math (Vision AI)

**Outcome:** Convert handwritten strokes to LaTeX math text with confidence flags.

**US-6.1 [P0]: Handwriting Recognition (OCR)**

> As the system, I want to read handwritten numerals, operators, fractions, and exponents, so answers can be compared to the key.

- 🔌 Task 6.1a (Pipeline): Pluggable OCR (`_ocr_answer` in `pipeline.py`). Default **stub** for demos; swap Mathpix / GPT-4 Vision / TrOCR.

**US-6.2 [P0]: Low-Confidence Flagging**

> As a math teacher, I want items flagged when handwriting recognition is low-confidence, so I review them instead of getting silent wrong grades.

- ✅ Task 6.2a (Pipeline): Threshold (`OCR_CONFIDENCE_THRESHOLD`, default 0.85) sets `low_ocr_confidence` flags.

---

### Epic 7: Student Mapping

**Outcome:** Assign physical pages to student roster records.

**US-7.1 [P1]: Auto-Suggest Student Name**

> As the system, I want to suggest a student from a name written on the paper, so that most papers auto-map without effort.

- ✅ Task 7.1a (Pipeline): Filename/header hint + fuzzy match against class roster.

**US-7.2 [P0]: Manual Name Mapping**

> As a math teacher, I want to manually assign an unmapped submission to a student, so that unclear names still get graded.

- ✅ Task 7.2a (UI): Roster dropdown + free-text name on unlinked submissions.

---

### Epic 8: Score & Feedback (Evaluation Engine)

**Outcome:** Automated scoring against key/rubric and AI feedback generation.

**US-8.1 [P0]: Symbolic Answer Equivalence**

> As the system, I want to compare extracted answers to my key, so that equivalent mathematical forms are recognized.

- ✅ Task 8.1a (Pipeline): String normalize + optional SymPy (`½` ≡ `0.5`).

**US-8.2 [P0]: Partial credit**

> As the system, I want to apply rubric tiers when the final answer is wrong.

- ✅ Task 8.2a (Pipeline): Full / method / zero scoring.

**US-8.3 [P0]: Automated Student Feedback**

> As a math teacher, I want brief, problem-specific feedback per student, so I can return useful comments without writing each from scratch.

- 🔌 Task 8.3a (Pipeline): Template feedback from key, OCR, and error type. LLM worker can replace this.

---

### Epic 9: Review & Approve (Human-in-the-Loop)

**Outcome:** Teacher split-screen review, score overrides, and final job sign-off.

**US-9.1 [P0]: Filter Flagged Items**

> As a math teacher, I want to filter submissions that need attention (flagged), so that I review ~5 papers not ~30.

- ✅ Task 9.1a (UI): `Show All` vs `Needs Attention Only`.

**US-9.2 [P0]: Side-by-Side Review Workspace**

> As a math teacher, I want a side-by-side view of the scan, extracted math, score, and rubric, so that overrides take seconds.

- ✅ Task 9.2a (UI): Scan left; extracted math, score, feedback right.

**US-9.3 [P0]: Manual Score Override**

> As a math teacher, I want to change a score or feedback and leave a note, so that final grades reflect my judgment.

- ✅ Task 9.3a (API): `PATCH .../grades/{id}` with `teacher_override` + audit.

**US-9.5 [P0]: Job Approval Lock**

> As a math teacher, I want to approve the grading job when satisfied, so that exports are officially my grades.

- ✅ Task 9.5a (UI/API): Approve & lock → status `approved`.

---

### Epic 10: Export Results

**Outcome:** Export verified grades to CSV or printable feedback handouts.

**US-10.1 [P0]: CSV Gradebook Export**

> As a math teacher, I want to export scores as CSV with per-problem breakdown, so that I can use my gradebook workflow.

- ✅ Task 10.1a (Backend): CSV of student, totals, per-problem scores and feedback.

**US-10.3 [P0]: Block Unapproved Exports**

> As a math teacher, I want export blocked until I approve, so that draft AI grades never leak as final.

- ✅ Task 10.3a (UI/API): Export disabled + `403 Forbidden` unless approved.

---

### Epic 11: Privacy, Audit & Ops

**Outcome:** Data encryption, override audit trail, and performance tracking.

**US-11.1 [P0]: At-Rest & In-Transit Encryption**

> As a school stakeholder, I want data encrypted in transit and at rest, so that student work is protected.

- ⏭ Task 11.1a (Ops): TLS + KMS/S3 SSE in production. Local MVP uses HTTPS-ready API and isolated storage dir.

**US-11.2 [P0]: Score Override Audit Logging**

> As a math teacher, I want a record of my overrides and approval, so that I can defend grades if questioned.

- ✅ Task 11.2a (DB): `audit_events` for `grade_overridden` and `job_approved`.

---

## Sprint Execution Recommendation

```
Sprint 1: Auth, Class & Assignment Setup (E1, E2, E3)
US-1.1, US-1.2, US-1.3, US-2.1, US-3.1, US-3.2, US-3.3

Sprint 2: Job Ingestion & Layout Pipeline (E4, E5)
US-4.1, US-4.2, US-4.3, US-5.1, US-5.2

Sprint 3: OCR, Symbolic Math Engine & Mapping (E6, E7, E8)
US-6.1, US-6.2, US-7.1, US-7.2, US-8.1, US-8.2, US-8.3

Sprint 4: Review Workspace, Exports & Security (E9, E10, E11)
US-9.1, US-9.2, US-9.3, US-9.5, US-10.1, US-10.3, US-11.1, US-11.2
```

The codebase implements a **vertical slice across all four sprints** so the teacher journey can be demoed end-to-end. Vision OCR is pluggable (stub by default).
