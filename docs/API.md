# GradeSnap API Contracts

## AI Physical Math Paper Grading Assistant

| Field | Value |
|-------|-------|
| **Document version** | 1.0 |
| **Status** | Draft |
| **Last updated** | August 29, 2026 |
| **Base URL** | `https://api.gradesnap.app/api/v1` |
| **Derived from** | [ARCHITECTURE.md](./ARCHITECTURE.md), [PRD.md](./PRD.md) v1.1 |

---

## 1. Overview

REST JSON API for the GradeSnap MVP. Maps to architecture services:

| Service | API surface |
|---------|-------------|
| Assignment Service | `/assignments`, `/assignments/{id}/problems` |
| Ingestion Orchestrator | `/grading-jobs/{id}/uploads` |
| Grading Job Manager | `/grading-jobs` |
| Student Mapping Service | `/classes`, `/grading-jobs/{id}/submissions`, `/grading-jobs/{id}/student-mappings` |
| Audit & Approval Service | `/grading-jobs/{id}/submissions/{submissionId}/grades`, `/grading-jobs/{id}/approve` |
| Export Service | `/grading-jobs/{id}/exports` |

Async pipeline stages (OCR, grading) are **not** exposed directly; clients poll job status or subscribe via SSE.

---

## 2. Conventions

### 2.1 Authentication

All endpoints except `POST /auth/login` and `POST /auth/register` require authentication.

**Header:**

```
Authorization: Bearer <access_token>
```

**MVP model:** Single-teacher accounts with email/password. District SSO deferred (PRD OOS-04). Tokens are short-lived JWTs; refresh via `POST /auth/refresh`.

**Tenant isolation:** Every resource is scoped to the authenticated teacher's account. Cross-tenant access returns `404` (not `403`) to avoid leaking resource existence.

### 2.2 Common Headers

| Header | Required | Description |
|--------|----------|-------------|
| `Authorization` | Yes (except auth routes) | Bearer access token |
| `Content-Type` | Yes (JSON bodies) | `application/json` |
| `X-Request-Id` | Optional | Client correlation ID; echoed in responses |

### 2.3 Standard Error Shape

All non-2xx responses use:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Human-readable summary.",
    "details": [
      { "field": "problems[0].points", "message": "Must be greater than 0" }
    ],
    "request_id": "req_abc123"
  }
}
```

### 2.4 Standard Error Codes

| HTTP | `error.code` | When |
|------|--------------|------|
| 400 | `VALIDATION_ERROR` | Invalid request body or query params |
| 401 | `UNAUTHORIZED` | Missing, expired, or invalid token |
| 403 | `FORBIDDEN` | Valid token but action not allowed (e.g., export before approval) |
| 404 | `NOT_FOUND` | Resource does not exist or not owned by caller |
| 409 | `CONFLICT` | Invalid state transition (e.g., upload to approved job) |
| 413 | `PAYLOAD_TOO_LARGE` | Upload exceeds size limit |
| 415 | `UNSUPPORTED_MEDIA_TYPE` | File type not allowed |
| 422 | `UNPROCESSABLE_ENTITY` | Semantically invalid (e.g., empty rubric) |
| 429 | `RATE_LIMITED` | Too many requests |
| 500 | `INTERNAL_ERROR` | Unexpected server failure |
| 503 | `SERVICE_UNAVAILABLE` | Queue or storage temporarily unavailable |

### 2.5 Pagination

List endpoints accept:

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `page` | integer | `1` | 1-based page number |
| `page_size` | integer | `20` | Max `100` |

Paginated response wrapper:

```json
{
  "data": [],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total_items": 45,
    "total_pages": 3
  }
}
```

### 2.6 IDs and Timestamps

- IDs: UUID strings (e.g., `"a1b2c3d4-e5f6-7890-abcd-ef1234567890"`)
- Timestamps: ISO 8601 UTC (e.g., `"2026-08-29T15:30:00Z"`)

---

## 3. Authentication

### 3.1 Register

Create a teacher account (MVP).

| | |
|---|---|
| **Path** | `/auth/register` |
| **Method** | `POST` |
| **Auth** | None |

**Request body:**

```json
{
  "email": "teacher@school.edu",
  "password": "securePassword123",
  "display_name": "Jane Smith"
}
```

**Response `201 Created`:**

```json
{
  "user": {
    "id": "usr_001",
    "email": "teacher@school.edu",
    "display_name": "Jane Smith"
  },
  "access_token": "eyJhbG...",
  "refresh_token": "rt_abc...",
  "expires_in": 3600
}
```

**Errors:**

| Status | Code | Condition |
|--------|------|-----------|
| 400 | `VALIDATION_ERROR` | Invalid email format, password too weak |
| 409 | `CONFLICT` | Email already registered |

---

### 3.2 Login

| | |
|---|---|
| **Path** | `/auth/login` |
| **Method** | `POST` |
| **Auth** | None |

**Request body:**

```json
{
  "email": "teacher@school.edu",
  "password": "securePassword123"
}
```

**Response `200 OK`:** Same shape as register response.

**Errors:**

| Status | Code | Condition |
|--------|------|-----------|
| 401 | `UNAUTHORIZED` | Invalid credentials |
| 429 | `RATE_LIMITED` | Too many failed attempts |

---

### 3.3 Refresh Token

| | |
|---|---|
| **Path** | `/auth/refresh` |
| **Method** | `POST` |
| **Auth** | None |

**Request body:**

```json
{
  "refresh_token": "rt_abc..."
}
```

**Response `200 OK`:**

```json
{
  "access_token": "eyJhbG...",
  "expires_in": 3600
}
```

**Errors:**

| Status | Code | Condition |
|--------|------|-----------|
| 401 | `UNAUTHORIZED` | Invalid or expired refresh token |

---

### 3.4 Get Current User

| | |
|---|---|
| **Path** | `/auth/me` |
| **Method** | `GET` |
| **Auth** | Bearer required |

**Response `200 OK`:**

```json
{
  "id": "usr_001",
  "email": "teacher@school.edu",
  "display_name": "Jane Smith",
  "created_at": "2026-08-01T10:00:00Z"
}
```

---

## 4. Classes & Roster

Supports student identification (FR-11). Optional for MVP if teacher maps manually at review time.

### 4.1 List Classes

| | |
|---|---|
| **Path** | `/classes` |
| **Method** | `GET` |
| **Auth** | Bearer required |

**Query params:** `page`, `page_size`

**Response `200 OK`:**

```json
{
  "data": [
    {
      "id": "cls_001",
      "name": "Algebra 1 — Period 3",
      "student_count": 28,
      "created_at": "2026-08-15T09:00:00Z"
    }
  ],
  "pagination": { "page": 1, "page_size": 20, "total_items": 1, "total_pages": 1 }
}
```

---

### 4.2 Create Class

| | |
|---|---|
| **Path** | `/classes` |
| **Method** | `POST` |
| **Auth** | Bearer required |

**Request body:**

```json
{
  "name": "Algebra 1 — Period 3",
  "students": [
    { "display_name": "Alex Johnson" },
    { "display_name": "Sam Rivera" }
  ]
}
```

**Response `201 Created`:**

```json
{
  "id": "cls_001",
  "name": "Algebra 1 — Period 3",
  "students": [
    { "id": "stu_001", "display_name": "Alex Johnson" },
    { "id": "stu_002", "display_name": "Sam Rivera" }
  ],
  "created_at": "2026-08-29T10:00:00Z"
}
```

**Errors:**

| Status | Code | Condition |
|--------|------|-----------|
| 400 | `VALIDATION_ERROR` | Empty name or duplicate student names in class |

---

### 4.3 Get Class

| | |
|---|---|
| **Path** | `/classes/{classId}` |
| **Method** | `GET` |
| **Auth** | Bearer required |

**Response `200 OK`:** Class object with full student list.

**Errors:**

| Status | Code | Condition |
|--------|------|-----------|
| 404 | `NOT_FOUND` | Class not found |

---

## 5. Assignments

Assignment Service — FR-02, FR-03, NFR-07.

### 5.1 List Assignments

| | |
|---|---|
| **Path** | `/assignments` |
| **Method** | `GET` |
| **Auth** | Bearer required |

**Query params:** `page`, `page_size`, `status` (`draft` | `active` | `archived`)

**Response `200 OK`:**

```json
{
  "data": [
    {
      "id": "asg_001",
      "title": "Chapter 4 Problem Set",
      "status": "active",
      "problem_count": 10,
      "total_points": 50,
      "created_at": "2026-08-20T14:00:00Z",
      "updated_at": "2026-08-20T14:30:00Z"
    }
  ],
  "pagination": { "page": 1, "page_size": 20, "total_items": 3, "total_pages": 1 }
}
```

---

### 5.2 Create Assignment

| | |
|---|---|
| **Path** | `/assignments` |
| **Method** | `POST` |
| **Auth** | Bearer required |

**Request body:**

```json
{
  "title": "Chapter 4 Problem Set",
  "class_id": "cls_001",
  "problems": [
    {
      "number": 1,
      "prompt": "Simplify: 3x + 2x",
      "answer_key": "5x",
      "points": 5,
      "rubric": {
        "type": "tiered",
        "tiers": [
          { "id": "full", "label": "Full credit", "points": 5, "criteria": "Correct simplified expression" },
          { "id": "method", "label": "Method only", "points": 3, "criteria": "Correct combining of like terms, arithmetic error" },
          { "id": "zero", "label": "No credit", "points": 0, "criteria": "Incorrect approach" }
        ]
      },
      "equivalence_rules": {
        "allow_fraction_decimal": true,
        "allow_symbolic": false
      }
    }
  ]
}
```

**Response `201 Created`:** Full assignment object (see Get Assignment).

**Errors:**

| Status | Code | Condition |
|--------|------|-----------|
| 400 | `VALIDATION_ERROR` | Missing problems, invalid points, duplicate problem numbers |
| 404 | `NOT_FOUND` | `class_id` not found |
| 422 | `UNPROCESSABLE_ENTITY` | Rubric tier points exceed problem points |

---

### 5.3 Get Assignment

| | |
|---|---|
| **Path** | `/assignments/{assignmentId}` |
| **Method** | `GET` |
| **Auth** | Bearer required |

**Response `200 OK`:**

```json
{
  "id": "asg_001",
  "title": "Chapter 4 Problem Set",
  "status": "active",
  "class_id": "cls_001",
  "problems": [
    {
      "id": "prb_001",
      "number": 1,
      "prompt": "Simplify: 3x + 2x",
      "answer_key": "5x",
      "points": 5,
      "rubric": {
        "type": "tiered",
        "tiers": [
          { "id": "full", "label": "Full credit", "points": 5, "criteria": "Correct simplified expression" },
          { "id": "method", "label": "Method only", "points": 3, "criteria": "Correct combining of like terms, arithmetic error" },
          { "id": "zero", "label": "No credit", "points": 0, "criteria": "Incorrect approach" }
        ]
      },
      "equivalence_rules": {
        "allow_fraction_decimal": true,
        "allow_symbolic": false
      }
    }
  ],
  "total_points": 50,
  "created_at": "2026-08-20T14:00:00Z",
  "updated_at": "2026-08-20T14:30:00Z"
}
```

---

### 5.4 Update Assignment

| | |
|---|---|
| **Path** | `/assignments/{assignmentId}` |
| **Method** | `PATCH` |
| **Auth** | Bearer required |

**Request body:** Partial update — any of `title`, `status`, `problems` (replaces full problem list if provided).

**Response `200 OK`:** Updated assignment object.

**Errors:**

| Status | Code | Condition |
|--------|------|-----------|
| 404 | `NOT_FOUND` | Assignment not found |
| 409 | `CONFLICT` | Assignment linked to in-progress grading job; problem structure locked |

---

### 5.5 Delete Assignment

| | |
|---|---|
| **Path** | `/assignments/{assignmentId}` |
| **Method** | `DELETE` |
| **Auth** | Bearer required |

**Response `204 No Content`**

**Errors:**

| Status | Code | Condition |
|--------|------|-----------|
| 404 | `NOT_FOUND` | Assignment not found |
| 409 | `CONFLICT` | Assignment has grading jobs in non-terminal state |

---

## 6. Grading Jobs

Grading Job Manager + Ingestion Orchestrator — FR-01, §4.1 SLA.

### 6.1 Job Status Values

| Status | Description |
|--------|-------------|
| `created` | Job created; awaiting uploads |
| `uploading` | Files being received |
| `queued` | Upload complete; waiting for worker |
| `processing` | Pipeline running (preprocess → OCR → grade) |
| `ready_for_review` | Draft grades available |
| `approved` | Teacher signed off |
| `exported` | At least one export generated |
| `failed` | Unrecoverable pipeline error |

**Pipeline stage** (when `processing`): `preprocessing` | `layout` | `ocr` | `mapping` | `grading` | `flagging`

---

### 6.2 Create Grading Job

| | |
|---|---|
| **Path** | `/grading-jobs` |
| **Method** | `POST` |
| **Auth** | Bearer required |

**Request body:**

```json
{
  "assignment_id": "asg_001",
  "label": "Period 3 — Aug 28 stack"
}
```

**Response `201 Created`:**

```json
{
  "id": "job_001",
  "assignment_id": "asg_001",
  "label": "Period 3 — Aug 28 stack",
  "status": "created",
  "upload": {
    "max_files": 50,
    "max_file_size_bytes": 20971520,
    "allowed_types": ["application/pdf", "image/jpeg", "image/png"]
  },
  "submission_count": 0,
  "flagged_count": 0,
  "created_at": "2026-08-29T10:00:00Z"
}
```

**Errors:**

| Status | Code | Condition |
|--------|------|-----------|
| 404 | `NOT_FOUND` | Assignment not found |

---

### 6.3 List Grading Jobs

| | |
|---|---|
| **Path** | `/grading-jobs` |
| **Method** | `GET` |
| **Auth** | Bearer required |

**Query params:** `page`, `page_size`, `assignment_id`, `status`

**Response `200 OK`:**

```json
{
  "data": [
    {
      "id": "job_001",
      "assignment_id": "asg_001",
      "label": "Period 3 — Aug 28 stack",
      "status": "ready_for_review",
      "submission_count": 30,
      "flagged_count": 4,
      "progress": {
        "percent_complete": 100,
        "stage": null
      },
      "created_at": "2026-08-29T10:00:00Z",
      "completed_at": "2026-08-29T10:52:00Z"
    }
  ],
  "pagination": { "page": 1, "page_size": 20, "total_items": 5, "total_pages": 1 }
}
```

---

### 6.4 Get Grading Job

| | |
|---|---|
| **Path** | `/grading-jobs/{jobId}` |
| **Method** | `GET` |
| **Auth** | Bearer required |

**Response `200 OK`:**

```json
{
  "id": "job_001",
  "assignment_id": "asg_001",
  "label": "Period 3 — Aug 28 stack",
  "status": "processing",
  "submission_count": 30,
  "flagged_count": 0,
  "progress": {
    "percent_complete": 45,
    "stage": "ocr",
    "pages_processed": 54,
    "pages_total": 120
  },
  "upload_summary": {
    "file_count": 2,
    "total_pages": 120
  },
  "approved_at": null,
  "approved_by": null,
  "created_at": "2026-08-29T10:00:00Z",
  "started_at": "2026-08-29T10:05:00Z",
  "completed_at": null
}
```

**Errors:**

| Status | Code | Condition |
|--------|------|-----------|
| 404 | `NOT_FOUND` | Job not found |

---

### 6.5 Subscribe to Job Events (SSE)

| | |
|---|---|
| **Path** | `/grading-jobs/{jobId}/events` |
| **Method** | `GET` |
| **Auth** | Bearer required |
| **Accept** | `text/event-stream` |

**Query params:** None

**Response:** Server-Sent Events stream.

**Event types:**

```
event: status
data: {"status":"processing","progress":{"percent_complete":45,"stage":"ocr"}}

event: ready
data: {"status":"ready_for_review","submission_count":30,"flagged_count":4}

event: error
data: {"status":"failed","error":{"code":"PIPELINE_ERROR","message":"OCR service unavailable"}}
```

**Errors:**

| Status | Code | Condition |
|--------|------|-----------|
| 404 | `NOT_FOUND` | Job not found |

---

## 7. Uploads (Ingestion)

Ingestion Orchestrator — FR-01.

### 7.1 Upload Files

| | |
|---|---|
| **Path** | `/grading-jobs/{jobId}/uploads` |
| **Method** | `POST` |
| **Auth** | Bearer required |
| **Content-Type** | `multipart/form-data` |

**Form fields:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `files` | file[] | Yes | One or more PDF/JPEG/PNG files |
| `finalize` | boolean | No | Default `false`. Set `true` on last batch to start processing |

**Limits (MVP):**

- Max 50 files per job
- Max 20 MB per file
- Max 500 pages total per job

**Response `202 Accepted`:**

```json
{
  "job_id": "job_001",
  "status": "queued",
  "uploaded_files": [
    {
      "id": "upl_001",
      "filename": "period3-stack.pdf",
      "content_type": "application/pdf",
      "size_bytes": 8450000,
      "page_count": 60
    }
  ],
  "total_pages": 60,
  "finalize": true
}
```

When `finalize` is `false`, status remains `uploading`.

**Errors:**

| Status | Code | Condition |
|--------|------|-----------|
| 404 | `NOT_FOUND` | Job not found |
| 409 | `CONFLICT` | Job not in `created` or `uploading` state |
| 413 | `PAYLOAD_TOO_LARGE` | File or total job size exceeded |
| 415 | `UNSUPPORTED_MEDIA_TYPE` | Invalid file type |

---

### 7.2 List Uploads

| | |
|---|---|
| **Path** | `/grading-jobs/{jobId}/uploads` |
| **Method** | `GET` |
| **Auth** | Bearer required |

**Response `200 OK`:**

```json
{
  "data": [
    {
      "id": "upl_001",
      "filename": "period3-stack.pdf",
      "content_type": "application/pdf",
      "size_bytes": 8450000,
      "page_count": 60,
      "uploaded_at": "2026-08-29T10:02:00Z"
    }
  ]
}
```

---

## 8. Submissions & Student Mapping

Student Mapping Service — FR-11.

A **submission** is one student's graded work (one or more pages) within a job.

### 8.1 List Submissions

| | |
|---|---|
| **Path** | `/grading-jobs/{jobId}/submissions` |
| **Method** | `GET` |
| **Auth** | Bearer required |

**Query params:** `page`, `page_size`, `flagged` (boolean), `student_id`

**Response `200 OK`:**

```json
{
  "data": [
    {
      "id": "sub_001",
      "student": {
        "id": "stu_001",
        "display_name": "Alex Johnson",
        "mapping_source": "name_ocr"
      },
      "page_refs": ["page_003", "page_004"],
      "total_score": 42,
      "max_score": 50,
      "flagged": true,
      "flag_count": 2,
      "review_status": "pending"
    }
  ],
  "pagination": { "page": 1, "page_size": 20, "total_items": 30, "total_pages": 2 }
}
```

`mapping_source`: `name_ocr` | `manual` | `unmapped`

---

### 8.2 Get Submission (Review Console)

Side-by-side review data — FR-10, FR-09.

| | |
|---|---|
| **Path** | `/grading-jobs/{jobId}/submissions/{submissionId}` |
| **Method** | `GET` |
| **Auth** | Bearer required |

**Response `200 OK`:**

```json
{
  "id": "sub_001",
  "student": {
    "id": "stu_001",
    "display_name": "Alex Johnson",
    "mapping_source": "name_ocr"
  },
  "page_refs": [
    {
      "id": "page_003",
      "image_url": "https://storage.gradesnap.app/.../page_003.jpg?token=...",
      "expires_at": "2026-08-29T12:00:00Z"
    }
  ],
  "total_score": 42,
  "max_score": 50,
  "flagged": true,
  "review_status": "pending",
  "grades": [
    {
      "id": "grd_001",
      "problem_id": "prb_001",
      "problem_number": 1,
      "extracted_math": "5x",
      "extracted_math_latex": "5x",
      "ocr_confidence": 0.97,
      "score": 5,
      "max_score": 5,
      "rubric_tier_id": "full",
      "feedback": "Correct.",
      "rationale": "Answer matches key.",
      "flags": [],
      "teacher_override": null
    },
    {
      "id": "grd_002",
      "problem_id": "prb_002",
      "problem_number": 2,
      "extracted_math": "x = 4",
      "extracted_math_latex": "x = 4",
      "ocr_confidence": 0.62,
      "score": 3,
      "max_score": 5,
      "rubric_tier_id": "method",
      "feedback": "Correct method; check arithmetic in step 2.",
      "rationale": "Setup correct; final value off by 1.",
      "flags": [
        {
          "id": "flg_001",
          "type": "low_ocr_confidence",
          "message": "OCR confidence below threshold (0.62)",
          "resolved": false
        }
      ],
      "teacher_override": null
    }
  ]
}
```

**Flag types:** `low_ocr_confidence` | `ambiguous_partial_credit` | `blank_response` | `unreadable` | `unmapped_student`

**Errors:**

| Status | Code | Condition |
|--------|------|-----------|
| 404 | `NOT_FOUND` | Job or submission not found |
| 409 | `CONFLICT` | Job not yet `ready_for_review` |

---

### 8.3 Map Submission to Student

Manual student mapping — FR-11.

| | |
|---|---|
| **Path** | `/grading-jobs/{jobId}/submissions/{submissionId}/student-mapping` |
| **Method** | `PUT` |
| **Auth** | Bearer required |

**Request body (option A — link to roster):**

```json
{
  "student_id": "stu_001"
}
```

**Request body (option B — ad hoc name):**

```json
{
  "display_name": "Alex Johnson"
}
```

**Response `200 OK`:**

```json
{
  "submission_id": "sub_001",
  "student": {
    "id": "stu_001",
    "display_name": "Alex Johnson",
    "mapping_source": "manual"
  }
}
```

**Errors:**

| Status | Code | Condition |
|--------|------|-----------|
| 404 | `NOT_FOUND` | Submission or student not found |
| 409 | `CONFLICT` | Job is `approved` or `exported` |

---

## 9. Grades, Overrides & Flags

Audit & Approval Service — FR-07, FR-09, FR-10, NFR-03, NFR-06.

### 9.1 Override Grade

| | |
|---|---|
| **Path** | `/grading-jobs/{jobId}/submissions/{submissionId}/grades/{gradeId}` |
| **Method** | `PATCH` |
| **Auth** | Bearer required |

**Request body:**

```json
{
  "score": 4,
  "rubric_tier_id": "method",
  "feedback": "Partial credit for correct factoring.",
  "note": "Verified against scan — OCR misread exponent"
}
```

**Response `200 OK`:**

```json
{
  "id": "grd_002",
  "problem_id": "prb_002",
  "problem_number": 2,
  "score": 4,
  "max_score": 5,
  "rubric_tier_id": "method",
  "feedback": "Partial credit for correct factoring.",
  "teacher_override": {
    "score": 4,
    "rubric_tier_id": "method",
    "feedback": "Partial credit for correct factoring.",
    "note": "Verified against scan — OCR misread exponent",
    "overridden_at": "2026-08-29T11:15:00Z",
    "overridden_by": "usr_001"
  }
}
```

**Errors:**

| Status | Code | Condition |
|--------|------|-----------|
| 400 | `VALIDATION_ERROR` | Score > max_score or negative |
| 404 | `NOT_FOUND` | Job, submission, or grade not found |
| 409 | `CONFLICT` | Job is `approved` (must reopen first — post-MVP) |

---

### 9.2 Resolve Flag

| | |
|---|---|
| **Path** | `/grading-jobs/{jobId}/submissions/{submissionId}/flags/{flagId}/resolve` |
| **Method** | `POST` |
| **Auth** | Bearer required |

**Request body:**

```json
{
  "resolution": "reviewed_accepted",
  "note": "OCR correct upon manual inspection"
}
```

`resolution`: `reviewed_accepted` | `reviewed_overridden` | `dismissed`

**Response `200 OK`:**

```json
{
  "id": "flg_001",
  "type": "low_ocr_confidence",
  "resolved": true,
  "resolution": "reviewed_accepted",
  "resolved_at": "2026-08-29T11:16:00Z",
  "resolved_by": "usr_001"
}
```

---

### 9.3 Mark Submission Reviewed

| | |
|---|---|
| **Path** | `/grading-jobs/{jobId}/submissions/{submissionId}/review` |
| **Method** | `POST` |
| **Auth** | Bearer required |

**Request body:**

```json
{
  "review_status": "reviewed"
}
```

**Response `200 OK`:**

```json
{
  "id": "sub_001",
  "review_status": "reviewed",
  "reviewed_at": "2026-08-29T11:20:00Z"
}
```

**Errors:**

| Status | Code | Condition |
|--------|------|-----------|
| 409 | `CONFLICT` | Unresolved flags remain (optional strict mode) |

---

## 10. Approval

Audit & Approval Service — §6.2 human-in-the-loop, NFR-06.

### 10.1 Approve Grading Job

| | |
|---|---|
| **Path** | `/grading-jobs/{jobId}/approve` |
| **Method** | `POST` |
| **Auth** | Bearer required |

**Request body:**

```json
{
  "confirm": true,
  "note": "Reviewed all flagged submissions"
}
```

**Response `200 OK`:**

```json
{
  "id": "job_001",
  "status": "approved",
  "approved_at": "2026-08-29T11:30:00Z",
  "approved_by": "usr_001",
  "audit_event_id": "aud_001"
}
```

**Errors:**

| Status | Code | Condition |
|--------|------|-----------|
| 404 | `NOT_FOUND` | Job not found |
| 409 | `CONFLICT` | Job not in `ready_for_review` |
| 422 | `UNPROCESSABLE_ENTITY` | Unmapped submissions or unresolved flags (configurable) |

---

### 10.2 Get Audit Trail

| | |
|---|---|
| **Path** | `/grading-jobs/{jobId}/audit-trail` |
| **Method** | `GET` |
| **Auth** | Bearer required |

**Response `200 OK`:**

```json
{
  "data": [
    {
      "id": "aud_001",
      "event_type": "job_approved",
      "actor_id": "usr_001",
      "timestamp": "2026-08-29T11:30:00Z",
      "metadata": { "note": "Reviewed all flagged submissions" }
    },
    {
      "id": "aud_002",
      "event_type": "grade_overridden",
      "actor_id": "usr_001",
      "timestamp": "2026-08-29T11:15:00Z",
      "metadata": {
        "submission_id": "sub_001",
        "grade_id": "grd_002",
        "previous_score": 3,
        "new_score": 4
      }
    }
  ]
}
```

---

## 11. Exports

Export Service — FR-12. Requires job status `approved`.

### 11.1 Create Export

| | |
|---|---|
| **Path** | `/grading-jobs/{jobId}/exports` |
| **Method** | `POST` |
| **Auth** | Bearer required |

**Request body:**

```json
{
  "format": "csv",
  "options": {
    "include_problem_breakdown": true,
    "include_feedback": false
  }
}
```

`format`: `csv` | `pdf`

**PDF options:**

```json
{
  "format": "pdf",
  "options": {
    "layout": "feedback_sheet",
    "include_scan_thumbnail": false
  }
}
```

**Response `202 Accepted`:**

```json
{
  "id": "exp_001",
  "job_id": "job_001",
  "format": "csv",
  "status": "generating",
  "created_at": "2026-08-29T11:35:00Z"
}
```

**Errors:**

| Status | Code | Condition |
|--------|------|-----------|
| 403 | `FORBIDDEN` | Job not approved |
| 404 | `NOT_FOUND` | Job not found |

---

### 11.2 Get Export

| | |
|---|---|
| **Path** | `/grading-jobs/{jobId}/exports/{exportId}` |
| **Method** | `GET` |
| **Auth** | Bearer required |

**Response `200 OK` (ready):**

```json
{
  "id": "exp_001",
  "job_id": "job_001",
  "format": "csv",
  "status": "ready",
  "download_url": "https://storage.gradesnap.app/.../export.csv?token=...",
  "expires_at": "2026-08-29T17:35:00Z",
  "size_bytes": 12400,
  "created_at": "2026-08-29T11:35:00Z",
  "completed_at": "2026-08-29T11:35:04Z"
}
```

**Response `200 OK` (generating):**

```json
{
  "id": "exp_001",
  "status": "generating"
}
```

**Errors:**

| Status | Code | Condition |
|--------|------|-----------|
| 404 | `NOT_FOUND` | Export not found |

---

### 11.3 List Exports

| | |
|---|---|
| **Path** | `/grading-jobs/{jobId}/exports` |
| **Method** | `GET` |
| **Auth** | Bearer required |

**Response `200 OK`:** Array of export summary objects.

---

## 12. Endpoint Summary

| Method | Path | Auth | Service |
|--------|------|------|---------|
| POST | `/auth/register` | No | Auth |
| POST | `/auth/login` | No | Auth |
| POST | `/auth/refresh` | No | Auth |
| GET | `/auth/me` | Yes | Auth |
| GET | `/classes` | Yes | Student Mapping |
| POST | `/classes` | Yes | Student Mapping |
| GET | `/classes/{classId}` | Yes | Student Mapping |
| GET | `/assignments` | Yes | Assignment |
| POST | `/assignments` | Yes | Assignment |
| GET | `/assignments/{assignmentId}` | Yes | Assignment |
| PATCH | `/assignments/{assignmentId}` | Yes | Assignment |
| DELETE | `/assignments/{assignmentId}` | Yes | Assignment |
| POST | `/grading-jobs` | Yes | Job Manager |
| GET | `/grading-jobs` | Yes | Job Manager |
| GET | `/grading-jobs/{jobId}` | Yes | Job Manager |
| GET | `/grading-jobs/{jobId}/events` | Yes | Job Manager (SSE) |
| POST | `/grading-jobs/{jobId}/uploads` | Yes | Ingestion |
| GET | `/grading-jobs/{jobId}/uploads` | Yes | Ingestion |
| GET | `/grading-jobs/{jobId}/submissions` | Yes | Student Mapping |
| GET | `/grading-jobs/{jobId}/submissions/{submissionId}` | Yes | Review |
| PUT | `/grading-jobs/{jobId}/submissions/{submissionId}/student-mapping` | Yes | Student Mapping |
| PATCH | `/grading-jobs/{jobId}/submissions/{submissionId}/grades/{gradeId}` | Yes | Audit |
| POST | `/grading-jobs/{jobId}/submissions/{submissionId}/flags/{flagId}/resolve` | Yes | Audit |
| POST | `/grading-jobs/{jobId}/submissions/{submissionId}/review` | Yes | Audit |
| POST | `/grading-jobs/{jobId}/approve` | Yes | Audit |
| GET | `/grading-jobs/{jobId}/audit-trail` | Yes | Audit |
| POST | `/grading-jobs/{jobId}/exports` | Yes | Export |
| GET | `/grading-jobs/{jobId}/exports` | Yes | Export |
| GET | `/grading-jobs/{jobId}/exports/{exportId}` | Yes | Export |

---

## 13. MVP Workflow (API Sequence)

```
1. POST /auth/login
2. POST /classes                          (optional roster)
3. POST /assignments                      (problems + rubric)
4. POST /grading-jobs                     (link to assignment)
5. POST /grading-jobs/{id}/uploads        (multipart; finalize=true)
6. GET  /grading-jobs/{id}/events         (SSE until ready_for_review)
7. GET  /grading-jobs/{id}/submissions?flagged=true
8. GET  /grading-jobs/{id}/submissions/{subId}
9. PATCH .../grades/{gradeId}             (overrides as needed)
10. POST .../flags/{flagId}/resolve
11. PUT  .../student-mapping              (if unmapped)
12. POST /grading-jobs/{id}/approve
13. POST /grading-jobs/{id}/exports       (format=csv|pdf)
14. GET  /grading-jobs/{id}/exports/{exportId}
```

---

## 14. Open API Design Decisions

Decisions made here where PRD/architecture is ambiguous (see ARCHITECTURE §6):

| Topic | Decision in this doc | Rationale |
|-------|---------------------|-----------|
| Auth (§6.6) | Email/password + JWT for MVP | Minimal viable; SSO deferred |
| Progress (§6.8) | Job-level progress + SSE | Balances UX and complexity |
| Student ID (§6.3) | Optional class roster + manual mapping API | Covers FR-11 without QR |
| Export (§6.5) | Generic CSV/PDF download URLs | LMS schemas deferred to FR-14 |
| Upload limits (§6.4) | 20 MB/file, 500 pages/job | Placeholder; tune from pilot |

---

## 15. Document History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-08-29 | Initial API contracts for GradeSnap MVP |
