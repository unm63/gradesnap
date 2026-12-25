# GradeSnap — Dependency Map

Build and runtime dependencies between epics ([PRODUCT-BACKLOG.md](./PRODUCT-BACKLOG.md)), architecture components, and API surfaces.

---

## 1. Epic dependency graph (build order)

**Rule:** An epic depends on everything above it that it connects to. Parallel tracks are marked.

```mermaid
flowchart TB
    E11p[E11 Platform — baseline security/infra]
    E1[E1 Identity & auth]
    E3[E3 Assignment config]
    E2[E2 Class roster — optional]
    E4[E4 Ingest & jobs]
    E5[E5 Preprocess & layout]
    E6[E6 Math OCR]
    E7[E7 Student mapping]
    E8[E8 Grading engine]
    E9[E9 Review & approval]
    E10[E10 Export]

    E11p --> E1
    E1 --> E3
    E1 --> E2
    E2 -.-> E7
    E3 --> E4
    E3 --> E8
    E1 --> E4
    E4 --> E5
    E5 --> E6
    E5 --> E7
    E6 --> E8
    E7 --> E8
    E8 --> E9
    E4 --> E9
    E9 --> E10
    E4 --> E10
```

### Legend

- **Solid arrow** — hard dependency (cannot complete B without A).
- **Dotted arrow** — soft dependency (B works without A, but A improves B).

---

## 2. Critical path to first demo

Shortest path to “teacher uploads real stack and sees draft grades in UI”:

```
E11p (minimal) → E1 → E3 → E4 → E5 → E6 → E8 (minimal) → E9 (minimal read-only)
```

**Not on critical path for first demo:** E2 (roster), E10 (export), full E11 (retention automation), flag resolution polish.

---

## 3. Architecture component dependencies (runtime)

```mermaid
flowchart LR
    subgraph Client
        UI[Web + Review UI]
    end

    subgraph API
        AS[Assignment Service]
        IO[Ingestion]
        GJ[Job Manager]
        AU[Audit & Approval]
        EX[Export]
    end

    subgraph Pipeline
        PL[Pipeline worker]
    end

    subgraph Data
        DB[(DB)]
        OS[(Object Storage)]
        Q[[Queue]]
    end

    UI --> AS
    UI --> IO
    UI --> GJ
    UI --> AU
    UI --> EX

    AS --> DB
    IO --> OS
    IO --> GJ
    GJ --> Q
    Q --> PL
    PL --> OS
    PL --> DB
    PL --> AS
    AU --> DB
    EX --> DB
    EX --> OS
    GJ --> DB
```

**Read:**

- Pipeline **reads** assignment config from DB (via Assignment Service data).
- Pipeline **writes** submissions, grades, flags to DB.
- Export **reads** approved grades only (Audit gates).

---

## 4. API dependency order (integration testing)

Use this sequence to integration-test the full MVP API ([API.md](./API.md) §13):

| Step | Depends on | Endpoints |
|------|------------|-----------|
| 1 | — | `POST /auth/register`, `POST /auth/login` |
| 2 | 1 | `POST /classes` (optional) |
| 3 | 1 | `POST /assignments` |
| 4 | 3 | `POST /grading-jobs` |
| 5 | 4 | `POST /grading-jobs/{id}/uploads` |
| 6 | 5 | Pipeline completes; `GET /grading-jobs/{id}` |
| 7 | 6 | `GET .../submissions`, `GET .../submissions/{id}` |
| 8 | 7 | `PATCH .../grades/{id}`, `POST .../flags/.../resolve` |
| 9 | 7 | `PUT .../student-mapping` (if needed) |
| 10 | 8 | `POST /grading-jobs/{id}/approve` |
| 11 | 10 | `POST /grading-jobs/{id}/exports` |

---

## 5. Decision dependencies (product → engineering)

These ARCHITECTURE §6 items **block** downstream design:

| Decision | Blocks epics / work |
|----------|---------------------|
| OCR build vs. buy (§6.1) | E6, latency/cost model, FERPA review |
| Partial credit: rules vs. LLM (§6.2) | E8 implementation, testing strategy |
| Student ID: roster required? (§6.3) | E2 priority vs. manual-only MVP |
| Export format (§6.5) | E10 CSV column schema |
| Auth model (§6.6) | E1 schema, school pilot readiness |
| Equivalence depth (§6.7) | E8 Answer Matcher scope |
| Progress granularity (§6.8) | E4-F4 SSE vs. poll-only |
| Retention TTL (§6.9) | E11-F3 storage lifecycle |

---

## 6. Parallel workstreams (team of 2–3)

| Stream | Epics | Can start after |
|--------|-------|-----------------|
| **A — Product UI** | E1, E3, E4, E9, E10 | E1 + mock API |
| **B — API & data** | E1, E3, E4, E9, E10 | E11p minimal |
| **C — ML pipeline** | E5, E6, E7, E8 | E4 contract for job payload + E3 assignment schema |

Sync points: assignment JSON schema, submission/grade DB schema, job status enum.

---

## 7. External dependencies

| External | Used by | MVP note |
|----------|---------|----------|
| Math OCR / HTR provider or model | E6 | TBD |
| Object storage (S3-compatible) | E4, E5, E10 | Required |
| Job queue (Redis/SQS) | E4 | Required for async |
| PostgreSQL (or similar) | All API epics | Required |
| Email (optional) | E1 | Password reset post-MVP |

---

## Document history

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-09-21 | Initial dependency map |
