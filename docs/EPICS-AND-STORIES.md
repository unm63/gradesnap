# GradeSnap — Epics & User Stories

Split of MVP work into **epics** (big themes) and **user stories** (small, deliverable slices).  
Derived from [PRD.md](./PRD.md). Boundaries and FR traceability: [PRODUCT-BACKLOG.md](./PRODUCT-BACKLOG.md). Build order: [PRIORITY.md](./PRIORITY.md).

**Story format:** *As a … I want … so that …*  
**Priority:** **P0** = MVP must-have · **P1** = MVP should-have · **P2** = post-MVP

---

## Epic map (one glance)

| Epic | Name | Teacher journey step |
|------|------|----------------------|
| **E1** | Account & security | (before everything) |
| **E2** | Class roster | Setup (optional) |
| **E3** | Assignment setup | Step 1 — Setup |
| **E4** | Upload & grading jobs | Step 2 — Ingest |
| **E5** | Page & problem layout | Step 3 — Process (system) |
| **E6** | Read handwritten math | Step 3 — Process (system) |
| **E7** | Know which paper is whose | Step 3 — Process (system) |
| **E8** | Score & feedback | Step 4 — Grade (system) |
| **E9** | Review & approve | Step 5 — Review |
| **E10** | Export results | Step 6 — Publish |
| **E11** | Privacy, audit & ops | Cross-cutting |

---

## E1 — Account & security

**Epic outcome:** Teachers have their own login; student work stays private to them.

| ID | Pri | User story |
|----|-----|------------|
| US-1.1 | P0 | **As a** math teacher, **I want** to create an account with email and password, **so that** my assignments and scans are saved to me only. |
| US-1.2 | P0 | **As a** math teacher, **I want** to log in and remain signed in while I grade, **so that** I don’t lose work mid-session. |
| US-1.3 | P0 | **As a** math teacher, **I want** my class scans and grades hidden from other users, **so that** I meet student privacy expectations (FERPA). |

---

## E2 — Class roster

**Epic outcome:** Optional list of student names before grading (speeds matching papers to students).

| ID | Pri | User story |
|----|-----|------------|
| US-2.1 | P1 | **As a** math teacher, **I want** to create a class with a list of student names, **so that** I don’t re-type names every assignment. |
| US-2.2 | P1 | **As a** math teacher, **I want** to link an assignment to a class, **so that** uploaded papers can match roster names. |

*Prototype can skip E2 if US-7.2 (manual mapping) is enough.*

---

## E3 — Assignment setup

**Epic outcome:** Teacher defines the quiz once — problems, key, points, partial credit.

| ID | Pri | User story |
|----|-----|------------|
| US-3.1 | P0 | **As a** math teacher, **I want** to create an assignment with a title and numbered problems, **so that** the system knows what it is grading. |
| US-3.2 | P0 | **As a** math teacher, **I want** to enter the correct answer for each problem, **so that** student work can be checked automatically. |
| US-3.3 | P0 | **As a** math teacher, **I want** to set partial-credit tiers per problem (e.g. full / method only / no credit), **so that** grades match how I actually award points. |
| US-3.4 | P1 | **As a** math teacher, **I want** to allow equivalent answer forms (e.g. ½ and 0.5), **so that** correct work isn’t marked wrong. |
| US-3.5 | P1 | **As a** math teacher, **I want** to edit or archive past assignments, **so that** my list stays manageable. |

---

## E4 — Upload & grading jobs

**Epic outcome:** Teacher uploads a whole class set and sees job status until results are ready.

| ID | Pri | User story |
|----|-----|------------|
| US-4.1 | P0 | **As a** math teacher, **I want** to upload a PDF or a batch of images for one grading job, **so that** I don’t scan pages one-by-one in the app. |
| US-4.2 | P0 | **As a** math teacher, **I want** clear errors when a file is too large or wrong type, **so that** I know how to fix my upload. |
| US-4.3 | P0 | **As a** math teacher, **I want** to see if my job is queued, processing, or ready for review, **so that** I know when to come back. |
| US-4.4 | P1 | **As a** math teacher, **I want** to see processing progress (stage or percent), **so that** I trust a full class set will finish within about an hour. |

---

## E5 — Page & problem layout

**Epic outcome:** System turns uploads into pages and “Problem 3” regions (mostly invisible to teacher unless it fails).

| ID | Pri | User story |
|----|-----|------------|
| US-5.1 | P0 | **As the** system, **I want** to split PDFs into pages and normalize orientation, **so that** downstream steps get consistent images. |
| US-5.2 | P0 | **As the** system, **I want** to segment each page by problem number, **so that** grades attach to the right question. |

*Teacher-facing failure:* surfaced as flags in E6/E9 when layout can’t find a problem.

---

## E6 — Read handwritten math

**Epic outcome:** Ink becomes machine-readable math with honesty about uncertainty.

| ID | Pri | User story |
|----|-----|------------|
| US-6.1 | P0 | **As the** system, **I want** to read handwritten numerals, operators, fractions, and exponents on legible work, **so that** answers can be compared to the key. |
| US-6.2 | P0 | **As a** math teacher, **I want** items flagged when handwriting recognition is low-confidence, **so that** I review them instead of getting silent wrong grades. |

---

## E7 — Student mapping

**Epic outcome:** Each pile of pages belongs to a student (or is clearly “needs your pick”).

| ID | Pri | User story |
|----|-----|------------|
| US-7.1 | P1 | **As the** system, **I want** to suggest a student from a name written on the paper, **so that** most papers auto-map without my effort. |
| US-7.2 | P0 | **As a** math teacher, **I want** to manually assign an unmapped submission to a student, **so that** out-of-order or unclear names still get graded. |
| US-7.3 | P1 | **As a** math teacher, **I want** a warning before I approve if any submission is still unmapped, **so that** I don’t export anonymous grades. |

---

## E8 — Score & feedback

**Epic outcome:** Draft points and short feedback per problem from key + rubric.

| ID | Pri | User story |
|----|-----|------------|
| US-8.1 | P0 | **As the** system, **I want** to compare extracted answers to my key (including configured equivalents), **so that** right/wrong is consistent. |
| US-8.2 | P0 | **As the** system, **I want** to apply my partial-credit tiers, **so that** method-only credit matches my rubric. |
| US-8.3 | P0 | **As a** math teacher, **I want** brief, problem-specific feedback per student, **so that** I can return useful comments without writing every one from scratch. |
| US-8.4 | P0 | **As a** math teacher, **I want** to see why each score was assigned, **so that** I trust or fix the AI quickly. |
| US-8.5 | P0 | **As a** math teacher, **I want** ambiguous partial-credit cases flagged, **so that** I decide edge cases the rubric can’t settle alone. |

---

## E9 — Review & approve

**Epic outcome:** Teacher is the official grader — review, override, sign off.

| ID | Pri | User story |
|----|-----|------------|
| US-9.1 | P0 | **As a** math teacher, **I want** to filter submissions that need attention (flagged), **so that** I review ~5 papers not ~30. |
| US-9.2 | P0 | **As a** math teacher, **I want** a side-by-side view of the scan, extracted math, score, and rubric, **so that** overrides take seconds not minutes. |
| US-9.3 | P0 | **As a** math teacher, **I want** to change a score or feedback and leave a note, **so that** final grades reflect my judgment. |
| US-9.4 | P1 | **As a** math teacher, **I want** to mark a flag as reviewed, **so that** I know what’s left before approve. |
| US-9.5 | P0 | **As a** math teacher, **I want** to approve the grading job when I’m satisfied, **so that** exports are officially my grades. |

---

## E10 — Export

**Epic outcome:** Download results after approval.

| ID | Pri | User story |
|----|-----|------------|
| US-10.1 | P0 | **As a** math teacher, **I want** to export scores as CSV with per-problem breakdown, **so that** I can use my gradebook workflow. |
| US-10.2 | P1 | **As a** math teacher, **I want** to export printable PDF feedback sheets, **so that** I can hand papers back with comments. |
| US-10.3 | P0 | **As a** math teacher, **I want** export blocked until I approve, **so that** draft AI grades never leak as final. |

---

## E11 — Privacy, audit & ops

**Epic outcome:** School-appropriate security and traceability.

| ID | Pri | User story |
|----|-----|------------|
| US-11.1 | P0 | **As a** school stakeholder, **I want** data encrypted in transit and at rest, **so that** student work is protected. |
| US-11.2 | P0 | **As a** math teacher, **I want** a record of my overrides and approval, **so that** I can defend grades if questioned. |
| US-11.3 | P1 | **As a** math teacher, **I want** a clear data retention policy, **so that** I know how long scans are stored. |
| US-11.4 | P2 | **As** operations, **I want** alerts when jobs exceed the 60-minute target, **so that** we can fix capacity issues. |

---

## Post-MVP epics (stories TBD)

| Epic | Theme | PRD |
|------|-------|-----|
| E12a | QR / sticker page matching | FR-13 |
| E12b | LMS (Classroom, Canvas) | FR-14 |
| E12c | Class analytics | FR-17 |
| E12d | Graphs & geometry OCR | FR-16 |
| E12e | District SSO & reporting | FR-18, OOS-04 |

---

## How to use this doc

1. **Plan sprints:** Pull P0 stories in dependency order ([DEPENDENCY-MAP.md](./DEPENDENCY-MAP.md)).
2. **Write tickets:** One story → one or more tasks (UI, API, pipeline).
3. **Demo:** Chain US-3.x → US-4.x → (E5–E8) → US-9.2 → US-9.5 → US-10.1.

**Roles in stories:**

- **Math teacher** — primary user (PRD §5.1).
- **System** — backend/pipeline behavior; still “user stories” for the product, often implemented without UI.

---

## Document history

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-10-11 | Epic + user story split for planning |
