# GradeSnap — Product Backlog & Boundaries

Epics, features, and user stories derived from [PRD.md](./PRD.md), [ARCHITECTURE.md](./ARCHITECTURE.md), and [API.md](./API.md).

**For planning:** use [EPICS-AND-STORIES.md](./EPICS-AND-STORIES.md) (epics + user stories only, P0/P1).

**Hierarchy:**

- **Epic** — Large outcome (weeks–months); may span UI, API, and pipeline.
- **Feature** — Shippable slice within an epic (days–weeks).
- **User story** — Single teacher-visible value (hours–days).

**Boundary rules:**

| In MVP boundary | Out of MVP boundary (see PRD §8.3, §10.3) |
|-----------------|---------------------------------------------|
| K–12 math, handwritten problem sets/quizzes | Other subjects, essays, proofs-heavy geometry |
| Web batch upload (PDF/images) | Mobile-native capture app |
| CSV/PDF download | LMS push (Google Classroom, Canvas) |
| Email/password auth (per API draft) | District SSO |
| Name OCR + manual student mapping | QR/sticker matching (P1) |
| Tiered partial-credit rubric | Step-by-step rubric per problem (TBD) |

---

## Epic E1 — Teacher identity & tenancy

**Outcome:** Each teacher has a secure account; all data is isolated to that teacher.

| ID | Feature | User stories | FR / API |
|----|---------|--------------|----------|
| E1-F1 | Register & login | US-1.1 As a teacher, I can create an account so my assignments are saved. | API §3 |
| E1-F1 | | US-1.2 As a teacher, I can log in and stay signed in during a grading session. | API §3 |
| E1-F2 | Session security | US-1.3 As a teacher, I expect my student scans to be visible only to me. | NFR-01, NFR-02 |

**Out of scope for E1:** District admin, SSO, shared school accounts (OOS-04).

---

## Epic E2 — Class roster (optional accelerator)

**Outcome:** Teacher can pre-load student names to speed mapping after OCR.

| ID | Feature | User stories | FR / API |
|----|---------|--------------|----------|
| E2-F1 | Class CRUD | US-2.1 As a teacher, I can create a class with student names. | FR-11, API §4 |
| E2-F2 | Link assignment to class | US-2.2 As a teacher, I can associate an assignment with a class. | API §5 |

**Boundary:** Roster is **optional for MVP** if manual mapping at review (US-7.2) is sufficient for prototype.

---

## Epic E3 — Assignment configuration

**Outcome:** Teacher defines problems, answer key, points, and partial-credit rules once per assignment.

| ID | Feature | User stories | FR / API |
|----|---------|--------------|----------|
| E3-F1 | Create assignment | US-3.1 As a teacher, I can create an assignment with a title and problem list. | FR-02 |
| E3-F2 | Answer key | US-3.2 As a teacher, I can enter the correct answer per problem. | FR-02, FR-06 |
| E3-F3 | Rubric tiers | US-3.3 As a teacher, I can set partial-credit tiers (full / method / zero). | FR-03 |
| E3-F4 | Equivalence rules | US-3.4 As a teacher, I can allow equivalent forms (e.g., 1/2 vs 0.5). | NFR-07, API §5 |
| E3-F5 | Edit/archive | US-3.5 As a teacher, I can edit draft assignments and archive old ones. | API §5 |

**Out of scope:** Assignment templates by subject layout (FR-15, P2).

---

## Epic E4 — Scan ingest & job orchestration

**Outcome:** Teacher uploads a class set; system accepts files and tracks job lifecycle.

| ID | Feature | User stories | FR / API |
|----|---------|--------------|----------|
| E4-F1 | Batch upload | US-4.1 As a teacher, I can upload a PDF or multiple images in one job. | FR-01, API §7 |
| E4-F2 | Upload validation | US-4.2 As a teacher, I see clear errors if file type or size is invalid. | API §7 errors |
| E4-F3 | Job lifecycle | US-4.3 As a teacher, I can see whether my job is queued, processing, or ready. | §4.1, API §6 |
| E4-F4 | Progress updates | US-4.4 As a teacher, I see progress while processing (stage or percent). | ARCH §6.8, API SSE |

**Out of scope:** Direct copier/scanner integration (out of band for MVP).

---

## Epic E5 — Document & layout pipeline

**Outcome:** Raw uploads become normalized pages and problem regions.

| ID | Feature | User stories | FR / API |
|----|---------|--------------|----------|
| E5-F1 | PDF/page split | US-5.1 System splits PDFs into pages and normalizes orientation. | ARCH pipeline |
| E5-F2 | Problem segmentation | US-5.2 System associates ink regions with problem numbers. | FR-05 |

**Note:** No direct user story — internal; visible via review UI when segmentation fails (flags).

---

## Epic E6 — Math OCR & extraction

**Outcome:** Handwritten math is converted to structured text with confidence scores.

| ID | Feature | User stories | FR / API |
|----|---------|--------------|----------|
| E6-F1 | Symbol recognition | US-6.1 System reads numerals, operators, fractions, exponents on legible work. | FR-04 |
| E6-F2 | Low-confidence handling | US-6.2 As a teacher, I see flags when OCR is uncertain rather than silent wrong grades. | FR-09, NFR-05 |

**Decision needed:** Build vs. buy OCR (ARCH §6.1) — blocks vendor integration work.

---

## Epic E7 — Student mapping

**Outcome:** Each submission is tied to a student (or explicitly unmapped for teacher fix).

| ID | Feature | User stories | FR / API |
|----|---------|--------------|----------|
| E7-F1 | Name OCR | US-7.1 System suggests a student from name written on paper. | FR-11 |
| E7-F2 | Manual mapping | US-7.2 As a teacher, I can assign an unmapped submission to a student. | FR-11, API §8.3 |
| E7-F3 | Unmapped guard | US-7.3 As a teacher, I am warned before approve if submissions are unmapped. | API approve 422 |

**Out of scope:** QR/sticker matching (FR-13, P1).

---

## Epic E8 — Grading engine (match, partial credit, feedback)

**Outcome:** Draft scores and feedback per problem using key + rubric.

| ID | Feature | User stories | FR / API |
|----|---------|--------------|----------|
| E8-F1 | Answer matching | US-8.1 System compares extracted answers to my key (exact + configured equivalents). | FR-06 |
| E8-F2 | Partial credit | US-8.2 System applies my rubric tiers to award method vs. answer credit. | FR-07 |
| E8-F3 | Feedback text | US-8.3 As a teacher, I see brief problem-specific feedback for each student. | FR-08 |
| E8-F4 | Rationale | US-8.4 As a teacher, I see why a score was assigned (transparent rationale). | NFR-03 |
| E8-F5 | Ambiguity flags | US-8.5 As a teacher, partial-credit edge cases are flagged for review. | FR-09 |

**Decision needed:** Rules engine vs. LLM (ARCH §6.2), CAS depth (ARCH §6.7).

---

## Epic E9 — Review & approval (human-in-the-loop)

**Outcome:** Teacher reviews flagged items, overrides grades, and officially approves.

| ID | Feature | User stories | FR / API |
|----|---------|--------------|----------|
| E9-F1 | Review queue | US-9.1 As a teacher, I can filter submissions that need attention (flagged). | FR-09, API §8 |
| E9-F2 | Side-by-side review | US-9.2 As a teacher, I see scan, extracted math, score, and rubric together. | FR-10 |
| E9-F3 | Override grade | US-9.3 As a teacher, I can change score/feedback and add a note. | FR-10, NFR-06, API §9 |
| E9-F4 | Resolve flags | US-9.4 As a teacher, I can mark a flag as reviewed. | API §9.2 |
| E9-F5 | Approve job | US-9.5 As a teacher, I approve the job so exports reflect my sign-off. | §6.2, API §10 |

---

## Epic E10 — Export & publish

**Outcome:** After approval, teacher downloads grades/feedback for gradebook or printing.

| ID | Feature | User stories | FR / API |
|----|---------|--------------|----------|
| E10-F1 | CSV export | US-10.1 As a teacher, I can export per-student and per-problem scores as CSV. | FR-12 |
| E10-F2 | PDF feedback sheets | US-10.2 As a teacher, I can export printable feedback sheets. | FR-12 |
| E10-F3 | Gated export | US-10.3 System prevents export until I have approved the job. | NFR-06, API §11 |

**Out of scope:** LMS API integration (FR-14); specific PowerSchool schema until product decides (ARCH §6.5).

**Out of scope for MVP product boundary:** Student portal / email delivery (ARCH §6.10).

---

## Epic E11 — Platform reliability, privacy & ops

**Outcome:** System meets NFRs for schools: security, audit, observability.

| ID | Feature | User stories | FR / API |
|----|---------|--------------|----------|
| E11-F1 | Encryption | US-11.1 As a school stakeholder, data is encrypted in transit and at rest. | NFR-02 |
| E11-F2 | Audit trail | US-11.2 As a teacher, overrides and approval are recorded. | NFR-06, API audit |
| E11-F3 | Retention policy | US-11.3 As a teacher, I understand how long scans are kept. | NFR-01, ARCH §6.9 |
| E11-F4 | Job SLA monitoring | US-11.4 As ops, we can see jobs exceeding 60-minute target. | §4.1 |

---

## Epic E12 — Post-MVP (backlog only, not MVP boundary)

| Epic | PRD refs | Priority |
|------|----------|----------|
| E12 QR student matching | FR-13 | P1 |
| E12 LMS integration | FR-14 | P1 |
| E12 Analytics | FR-17 | P2 |
| E12 Graphs/geometry OCR | FR-16 | P2 |
| E12 District SSO & reporting | OOS-04, FR-18 | P3 |

---

## Traceability: PRD FR → Epic

| FR | Epic(s) |
|----|---------|
| FR-01 | E4 |
| FR-02, FR-03 | E3 |
| FR-04 | E6 |
| FR-05 | E5 |
| FR-06, FR-07, FR-08 | E8 |
| FR-09 | E6, E8, E9 |
| FR-10 | E9 |
| FR-11 | E2, E7 |
| FR-12 | E10 |

---

## Document history

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-09-21 | Initial backlog and boundaries |
