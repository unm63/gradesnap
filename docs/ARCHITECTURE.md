# System Architecture

## AI Physical Math Paper Grading Assistant

| Field | Value |
|-------|-------|
| **Document version** | 1.0 |
| **Status** | Draft |
| **Last updated** | August 29, 2026 |
| **Derived from** | [PRD.md](./PRD.md) v1.1 |

---

## 1. Purpose

This document describes the high-level system architecture for the MVP: core components, responsibilities, communication patterns, and deployment boundaries. It is derived from the PRD workflow (§6.1, §7) and functional requirements (§8.1).

---

## 2. Architecture Overview

The system follows a **human-in-the-loop pipeline**: teachers configure assignments and upload scans; backend services digitize and grade work asynchronously; teachers review flagged items and publish results. Processing is **batch-oriented** (a class set of ~25–35 papers per job), not real-time per page.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           TEACHER-FACING TIER                               │
│  ┌──────────────────┐    ┌──────────────────┐    ┌──────────────────────┐  │
│  │  Web Application │    │  Review Console  │    │  Export Service      │  │
│  │  (Setup + Upload)│    │  (Override UI)   │    │  (CSV / PDF)         │  │
│  └────────┬─────────┘    └────────┬─────────┘    └──────────┬───────────┘  │
└───────────┼───────────────────────┼───────────────────────────┼──────────────┘
            │ REST / WebSocket      │                           │
┌───────────▼───────────────────────▼───────────────────────────▼──────────────┐
│                           APPLICATION / API LAYER                            │
│  ┌─────────────┐  ┌──────────────┐  ┌─────────────┐  ┌─────────────────────┐ │
│  │ Assignment  │  │ Ingestion    │  │ Grading Job │  │ Audit & Approval    │ │
│  │ Service     │  │ Orchestrator │  │ Manager     │  │ Service             │ │
│  └─────────────┘  └──────────────┘  └─────────────┘  └─────────────────────┘ │
└───────────┬──────────────────────────────┬───────────────────────────────────┘
            │                              │ async jobs / events
┌───────────▼──────────────────────────────▼───────────────────────────────────┐
│                           PROCESSING PIPELINE                                │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────────────────┐  │
│  │ Document   │→ │ Layout &   │→ │ Math OCR / │→ │ Answer Match +         │  │
│  │ Preprocess │  │ Segmentation│  │ HTR        │  │ Partial-Credit Engine  │  │
│  └────────────┘  └────────────┘  └────────────┘  └──────────┬─────────────┘  │
│                                                                ↓              │
│  ┌────────────────────┐  ┌─────────────────┐  ┌─────────────────────────┐  │
│  │ Student Mapping    │  │ Feedback        │  │ Confidence & Flagging     │  │
│  │ Service            │  │ Generator       │  │ Service                   │  │
│  └────────────────────┘  └─────────────────┘  └─────────────────────────┘  │
└──────────────────────────────────────────────────────────────────────────────┘
            │
┌───────────▼──────────────────────────────────────────────────────────────────┐
│                           DATA & INFRASTRUCTURE                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │ Object Store │  │ Relational   │  │ Job Queue    │  │ Secrets / KMS    │  │
│  │ (scans, PDFs)│  │ DB (metadata)│  │ (async work) │  │                  │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────────┘  │
└──────────────────────────────────────────────────────────────────────────────┘
```

### 2.1 Mermaid Diagram (Logical View)

```mermaid
flowchart TB
    subgraph Client["Teacher Client (Browser)"]
        WA[Web App — Setup & Upload]
        RC[Review Console]
    end

    subgraph API["Application Layer"]
        AS[Assignment Service]
        IO[Ingestion Orchestrator]
        GJ[Grading Job Manager]
        AU[Audit & Approval Service]
        EX[Export Service]
    end

    subgraph Pipeline["Async Processing Pipeline"]
        DP[Document Preprocessor]
        LS[Layout & Segmentation]
        OCR[Math OCR / HTR]
        SM[Student Mapping]
        AM[Answer Matcher]
        PC[Partial-Credit Engine]
        FG[Feedback Generator]
        CF[Confidence & Flagging]
    end

    subgraph Data["Data Stores"]
        OS[(Object Storage)]
        DB[(Relational DB)]
        Q[[Job Queue]]
    end

    WA -->|HTTPS REST| AS
    WA -->|HTTPS multipart upload| IO
    RC -->|HTTPS REST / WS| AU
    RC --> EX

    IO --> OS
    IO --> GJ
    GJ --> Q

    Q --> DP --> LS --> OCR
    LS --> SM
    OCR --> AM --> PC --> FG --> CF
    AS --> AM
    AS --> PC

    DP --> OS
    CF --> DB
    SM --> DB
    AU --> DB
    EX --> OS
    EX --> DB
```

---

## 3. Core Components

### 3.1 Teacher-Facing Tier

| Component | Responsibility | Key PRD refs |
|-----------|----------------|--------------|
| **Web Application** | Auth (future), assignment CRUD (problems, answer key, points, rubric), batch upload UI, job status | FR-01, FR-02, FR-03, FR-04 |
| **Review Console** | Side-by-side view: original scan, extracted math, score, rubric breakdown; override scores; resolve flags | FR-09, FR-10, NFR-03, NFR-06 |
| **Export Service** | Generate CSV grade export and/or printable PDF feedback sheets after teacher approval | FR-12 |

**Communication:** HTTPS to the API layer. Review Console may use WebSocket or polling for grading-job progress (not specified in PRD).

---

### 3.2 Application / API Layer

| Component | Responsibility | Key PRD refs |
|-----------|----------------|--------------|
| **Assignment Service** | Persist assignment definition: problem list, answer key, point values, partial-credit rules, equivalent-form config | FR-02, FR-03, NFR-07 |
| **Ingestion Orchestrator** | Accept PDF/image batches, validate format, store raw assets, enqueue grading jobs | FR-01 |
| **Grading Job Manager** | Track job lifecycle (queued → processing → ready for review → approved → exported); enforce ≤60 min SLA target | §4.1, NFR-05 |
| **Audit & Approval Service** | Record teacher overrides, approval timestamps, revision history; gate export on approval | NFR-06, §6.2 |

**Communication:** Synchronous REST/JSON with clients; publishes work to job queue; reads/writes relational DB and object storage. See [API.md](./API.md) for endpoint contracts.

---

### 3.3 Processing Pipeline (Async Workers)

These run as **background workers** triggered by the job queue. Each stage emits structured artifacts to object storage and metadata to the DB.

| Component | Responsibility | Key PRD refs |
|-----------|----------------|--------------|
| **Document Preprocessor** | Normalize images (deskew, denoise, page split), extract pages from PDF | §11.1 Capture |
| **Layout & Segmentation** | Detect problem numbers, segment work regions per problem, multi-line step boundaries | FR-05, §11.1 Layout |
| **Math OCR / HTR** | Convert handwritten regions to structured math (numerals, operators, fractions, exponents) with per-token confidence | FR-04, §11.2 |
| **Student Mapping Service** | Associate pages/regions with students via name OCR or manual teacher mapping | FR-11 |
| **Answer Matcher** | Compare extracted answers to key; support exact and configured equivalent forms | FR-06, NFR-07 |
| **Partial-Credit Engine** | Apply teacher rubric (method vs. answer tiers; step-level where defined) | FR-07, §11.1 |
| **Feedback Generator** | Produce brief, problem-specific student feedback from grading rationale | FR-08 |
| **Confidence & Flagging Service** | Flag low OCR confidence, blank problems, ambiguous partial credit for review queue | FR-09, NFR-05 |

**Communication:** Pull jobs from queue; read assignment config from DB; read/write intermediate artifacts in object storage; write final draft grades and flags to DB.

---

### 3.4 Data & Infrastructure

| Component | Responsibility | Key PRD refs |
|-----------|----------------|--------------|
| **Object Storage** | Raw scans, preprocessed images, export artifacts (PDF/CSV) | FR-01, FR-12 |
| **Relational DB** | Teachers, assignments, jobs, student mappings, draft/final grades, audit trail | NFR-06 |
| **Job Queue** | Decouple upload from long-running OCR/grading; enable horizontal worker scaling | §4.1 (throughput) |
| **Secrets / KMS** | Encryption keys, third-party API credentials | NFR-02 |

**Communication:** Accessed only by application and worker tiers; encryption at rest (NFR-02).

---

### 3.5 External Systems (MVP vs. Future)

| System | MVP role | Notes |
|--------|----------|-------|
| **Teacher browser** | Primary client | Web upload only; no mobile-native app (OOS-05) |
| **School scanner / copier** | Out of band | Teacher exports PDF; no direct integration in MVP |
| **LMS (Google Classroom, Canvas)** | Not integrated | FR-14 deferred to v2; CSV/PDF export is MVP boundary |
| **Identity / SSO** | Undefined for MVP | OOS-04 (district SSO) deferred to v3 |

---

## 4. End-to-End Communication Flow

### 4.1 Happy Path (MVP)

1. **Setup** — Teacher creates assignment via Web App → **Assignment Service** persists config to **DB**.
2. **Ingest** — Teacher uploads PDF/images → **Ingestion Orchestrator** stores files in **Object Storage**, creates job → **Grading Job Manager** enqueues to **Job Queue**.
3. **Process** — Workers run pipeline stages sequentially (with internal parallelism per page where safe):
   - Preprocess → Layout → OCR → Student Mapping → Answer Match → Partial Credit → Feedback → Flagging.
4. **Notify** — Job status becomes `ready_for_review`; teacher notified via UI polling/WebSocket.
5. **Review** — Teacher uses **Review Console** → **Audit & Approval Service** saves overrides and flags resolved.
6. **Publish** — Teacher approves → **Export Service** generates CSV/PDF from **DB** + **Object Storage**.

### 4.2 Sync vs. Async Boundaries

| Interaction | Pattern | Rationale |
|-------------|---------|-----------|
| Assignment CRUD | Sync (REST) | Small payloads; immediate validation |
| Batch upload | Sync initiate + async process | Large files; ≤60 min processing budget |
| Grading pipeline | Async (queue + workers) | CPU/GPU intensive OCR and LLM steps |
| Review overrides | Sync (REST) | Teacher expects immediate UI feedback |
| Export | Sync or short async | PDF generation may be async for large classes |

### 4.3 Data Passed Between Stages

| From → To | Payload (conceptual) |
|-----------|----------------------|
| Ingestion → Preprocessor | Raw file URIs, assignment ID |
| Preprocessor → Layout | Normalized page images |
| Layout → OCR | Cropped problem/work regions + problem IDs |
| OCR → Answer Matcher | Structured math AST/LaTeX + confidence scores |
| Assignment Service → Matchers | Answer key, equivalence rules, rubric tiers |
| Partial-Credit → Feedback | Score breakdown, error step index, rationale |
| Flagging → Review UI | Per-problem flags, confidence, draft grade |

---

## 5. Cross-Cutting Concerns

| Concern | Approach |
|---------|----------|
| **Privacy (FERPA)** | Tenant isolation, minimal retention policy, no training on student data without consent (NFR-01, NFR-02) |
| **Security** | TLS in transit; encrypted object storage and DB at rest |
| **Auditability** | Immutable approval events; versioned grade revisions before export |
| **Observability** | Job-level tracing across pipeline stages; OCR confidence metrics for §4.2 success targets |
| **Graceful degradation** | Never emit silent grades; low-confidence → flag, not guess (NFR-05) |

---

## 6. PRD Ambiguities — System Boundaries

The following areas are **underspecified in the PRD** ([§15 Open Questions](./PRD.md#15-open-questions)) and affect architecture decisions. Each should be resolved before detailed design — update both the PRD and this document when resolved.

### 6.1 Build vs. Buy: Math OCR / HTR

**Ambiguity:** §11.1 lists "Math OCR / HTR" as a building block but does not state whether this is a third-party API, open-source model, or in-house model.

**Boundary impact:** Affects latency, cost, data residency (student scans leaving the tenant), and whether OCR runs in a separate "AI provider" trust zone.

**Recommendation to clarify:** Vendor selection, on-prem vs. cloud inference, and whether raw scans are sent to external APIs.

---

### 6.2 Partial-Credit Engine: Rules Engine vs. LLM

**Ambiguity:** FR-03 describes rubric tiers ("full credit, method only, answer only"); §15 Q4 asks whether rubrics are simple tiers or step-by-step. §11.1 lists a "partial-credit engine" without specifying deterministic rules vs. generative reasoning.

**Boundary impact:** Determines if **Partial-Credit Engine** and **Feedback Generator** are one monolithic LLM call or separate rule engine + templated feedback service.

---

### 6.3 Student Identification Scope

**Ambiguity:** FR-11 says "name on paper or manual mapping" but does not define whether name OCR is in MVP, whether a class roster is required, or how multi-page out-of-order stacks are handled (§11.2 item 5).

**Boundary impact:** **Student Mapping Service** may need roster integration, QR (FR-13 is P1, not MVP), or a dedicated manual UI workflow — unclear which is MVP-critical.

---

### 6.4 Capture Integration Boundary

**Ambiguity:** §15 Q2 contrasts phone batch upload vs. school copier/scanner integration. MVP allows web upload (OOS-05) but does not define max file size, page count, or copier API scope.

**Boundary impact:** **Ingestion Orchestrator** boundary — pure file upload vs. future scanner webhook/API is undefined.

---

### 6.5 Export and Gradebook Boundary

**Ambiguity:** FR-12 requires "CSV and/or PDF" but §15 Q3 asks standalone export vs. Google Classroom day one. LMS is P1 (FR-14), yet "Export to gradebook" appears in the user journey (§7 step 6).

**Boundary impact:** MVP **Export Service** ends at file download, or must support a specific gradebook CSV schema (PowerSchool, Infinite Campus, etc.) — not specified.

---

### 6.6 Authentication and Multi-Tenancy

**Ambiguity:** No FR covers teacher login, school/district tenancy, or admin roles. OOS-04 defers district SSO to v3.

**Boundary impact:** Unclear whether MVP is single-teacher/local auth, shared school account, or open beta without auth — affects **Web Application** and **DB** schema.

---

### 6.7 Alternate Valid Solution Paths

**Ambiguity:** §4.3 and §11.2 state the system must not replace teacher judgment on alternate valid paths, but FR-06 mentions "equivalent forms" without defining symbolic algebra equivalence depth.

**Boundary impact:** **Answer Matcher** scope — numeric equivalence only vs. computer algebra — affects dependency on a CAS and false-positive partial credit.

---

### 6.8 Real-Time Expectations vs. Batch SLA

**Ambiguity:** §4.1 targets ≤60 minutes end-to-end for ~30 papers, but the PRD does not specify progress granularity (per page, per student, or job-level only).

**Boundary impact:** **Grading Job Manager** and Review Console need either coarse job status or streaming partial results — affects WebSocket design.

---

### 6.9 Data Retention and Deletion

**Ambiguity:** NFR-01 requires "minimal data retention" but no concrete TTL, deletion workflow, or whether scans are purged after export.

**Boundary impact:** **Object Storage** lifecycle policies and compliance architecture cannot be finalized.

---

### 6.10 Feedback Delivery to Students

**Ambiguity:** Students are secondary users (§5.2) who consume feedback, but MVP export is teacher-initiated (PDF/CSV). No FR defines student portal, email, or LMS push.

**Boundary impact:** System boundary ends at teacher export, or includes a student-facing channel — undefined.

---

## 7. Suggested MVP Deployment Topology

For Phase 1 (Prototype) per §14, a minimal deployment suffices:

```
[Browser] → [Monolithic API + Web UI] → [PostgreSQL]
                    ↓
              [Redis/SQS Queue]
                    ↓
         [Worker Pool: Preprocess → OCR → Grade]
                    ↓
              [S3-compatible Object Storage]
```

Workers may start as a **single pipeline worker** for prototype simplicity; split into stage-specific workers when scaling for the ≤60 minute SLA.

---

## 8. Document History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-08-29 | Initial architecture derived from PRD v1.1 |
