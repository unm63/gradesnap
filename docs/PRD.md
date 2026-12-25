# Product Requirements Document (PRD)

## AI Physical Math Paper Grading Assistant

| Field | Value |
|-------|-------|
| **Document version** | 1.1 |
| **Status** | Draft |
| **Last updated** | August 29, 2026 |
| **Author** | Product Team |
| **Scope** | Math teachers only (K–12); other subjects out of scope |

---

## 1. Executive Summary

Math teachers spend disproportionate time grading physical problem sets—checking final answers, evaluating shown work, and applying partial credit—while digital math tools can often auto-score structured responses more easily. This product turns stacks of handwritten math papers into draft grades and feedback in under an hour. Math teachers upload scans, provide an answer key and scoring rubric once, and review AI-generated scores instead of grading every problem by hand. Students receive timely feedback; teachers reclaim time for instruction and planning.

**North-star outcome:** A full class set of handwritten math papers processed end-to-end in approximately one hour or less, with math teachers trusting the output enough to approve most grades with minimal edits.

---

## 2. Problem Statement

### 2.1 The Problem

Math teachers tend to take **weeks** to grade problem sets, quizzes, and tests that could be processed automatically in **days or less**. Physical (handwritten) math work is especially time-consuming because grading requires:

- Reading handwritten numbers, symbols, fractions, and equations
- Verifying final answers against an answer key
- Evaluating whether work is shown correctly (not just the result)
- Applying partial credit when a student made a procedural error but demonstrated partial understanding
- Writing problem-specific feedback across dozens of papers—often outside school hours

### 2.2 Current State vs. Target State

| Dimension | Current State | Target State |
|-----------|---------------|--------------|
| **Time** | Days to weeks per problem set or quiz | Under 1 hour for a typical class set |
| **Feedback lag** | Students wait until the unit has moved on | Feedback while misconceptions are still fresh |
| **Teacher load** | Grading competes with planning, instruction, and intervention | Grading becomes review-and-approve, not start-from-scratch |
| **Partial credit** | Inconsistent or rushed when time is short | Consistent application of teacher-defined rubric |

### 2.3 Core Insight

The bottleneck is not answer-checking alone—it is **digitizing handwritten math work** (numbers, symbols, steps) and **applying each teacher's partial-credit rules** in a repeatable, reviewable way.

---

## 3. Why It Matters

- **Teacher burnout:** Grading math problem sets is repetitive and time-intensive; it is often done evenings and weekends.
- **Learning impact:** Delayed feedback on math errors reduces corrective practice when students still care about the topic.
- **Intervention:** Faster turnaround helps teachers identify class-wide gaps (e.g., order of operations, fraction rules) sooner.
- **Scale:** One math teacher × 30+ students × multiple assignments per week compounds quickly across a term.

---

## 4. Goals & Success Metrics

### 4.1 Primary Goal

Reduce time from "stack of math papers in hand" to "grades + feedback ready for math teacher approval" for a standard class set (25–35 students) to **one hour or less**.

### 4.2 Success Metrics

| Metric | Target |
|--------|--------|
| End-to-end processing time | ≤ 60 minutes for ~30 papers |
| Teacher review time | ≤ 15 minutes (override only where needed) |
| Grading agreement with teacher | ≥ 90% within 1 point per problem |
| Math OCR / symbol recognition success | ≥ 95% of legible handwritten math captured |
| Partial-credit alignment | ≥ 85% agreement with teacher on multi-step problems |
| Teacher satisfaction | "Would use again" ≥ 80% |

### 4.3 Non-Goals (What Success Is Not)

- Fully removing the math teacher from grading (trust and liability remain with them)
- Perfect accuracy on day one (human-in-the-loop is a feature, not a failure)
- Replacing teacher judgment on ambiguous partial-credit or alternate valid solution paths
- Supporting non-math subjects (science, history, ELA, etc.) in this version

---

## 5. Target Users & Stakeholders

### 5.1 Primary User: Math Teachers (K–12)

- **Benefit:** Hours saved on problem sets, quizzes, and tests; consistent partial credit
- **Needs:** Accurate answer checking, fair partial-credit rules, control over rubrics, trust, privacy
- **Role:** Defines answer key and scoring rubric, approves final grades, accountable for outcomes
- **Typical assignments:** Homework problem sets, chapter quizzes, unit tests, warm-ups with written work

### 5.2 Secondary User: Students

- **Benefit:** Faster, problem-specific math feedback (what went wrong, not just "incorrect")
- **Needs:** Fairness, clear indication of where work broke down
- **Role:** Consumer of feedback (indirect user of the system)

### 5.3 Other Stakeholders

| Stakeholder | Benefit | Key Concerns |
|-------------|---------|--------------|
| **Schools / administrators** | Better math outcomes, happier staff | Compliance (e.g., FERPA), cost, integration |
| **Parents** | Quicker visibility into math performance | Transparency (indirect) |

---

## 6. Proposed Solution

### 6.1 High-Level Workflow

```
Handwritten math papers → Capture/scan → Math OCR + layout → Match to student + assignment
  → Compare to answer key + apply partial-credit rubric → Draft scores + feedback
  → Math teacher review → Export / return
```

### 6.2 Human-in-the-Loop Principle

AI performs the **first pass**; the math teacher performs **final sign-off**. This design earns trust, handles edge cases (messy numerals, alternate solution paths, ambiguous partial credit), and keeps the teacher as the official grader.

### 6.3 Value Proposition

> For K–12 math teachers drowning in stacks of handwritten problem sets, this tool turns physical math papers into draft grades and feedback in under an hour. Teachers upload scans, define an answer key and partial-credit rubric once, and review AI-generated scores instead of checking every problem by hand—so students get timely math feedback and teachers reclaim evenings.

---

## 7. User Journey

| Step | Actor | Action |
|------|-------|--------|
| 1. Setup | Math teacher | Creates assignment: problem list, answer key, point values, partial-credit rules (e.g., correct method, wrong arithmetic) |
| 2. Ingest | Math teacher | Scans papers (school copier, phone batch, or flatbed) |
| 3. Process | System | Reads handwritten math (numbers, symbols, steps), segments by problem, maps pages to students |
| 4. Grade | System | Checks answers, evaluates shown work, applies partial credit, writes problem-specific feedback |
| 5. Review | Math teacher | Reviews flagged items (low confidence, partial-credit disputes, blank problems, unreadable symbols) |
| 6. Publish | Math teacher | Exports to gradebook or prints feedback sheets with per-problem scores |

The "one hour" win occurs when steps 3–5 are mostly automated and step 5 is quick because the AI aligns with the teacher's answer key and partial-credit rubric.

---

## 8. Functional Requirements

### 8.1 MVP (Minimum Viable Product)

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-01 | Batch photo/scan upload (PDF or image set) | P0 |
| FR-02 | Math teacher defines assignment: problems, answer key, points per problem | P0 |
| FR-03 | Partial-credit rubric per problem (e.g., full credit, method only, answer only) | P0 |
| FR-04 | Handwritten math recognition: numerals, operators (+, −, ×, ÷), fractions, exponents, basic symbols | P0 |
| FR-05 | Problem-level segmentation (identify which work belongs to which problem number) | P0 |
| FR-06 | Answer comparison against teacher-provided key (exact and equivalent forms where applicable) | P0 |
| FR-07 | Partial-credit scoring based on rubric (shown work vs. final answer) | P0 |
| FR-08 | Generated feedback per problem (e.g., "Correct method; arithmetic error in step 2") | P0 |
| FR-09 | Confidence flags for teacher review (low OCR confidence, ambiguous partial credit, blank) | P0 |
| FR-10 | Teacher review UI: side-by-side scan, extracted math, score, override | P0 |
| FR-11 | Basic student identification (name on paper or manual mapping) | P0 |
| FR-12 | Export: CSV and/or PDF feedback sheets with per-problem breakdown | P0 |

### 8.2 Post-MVP (v2+)

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-13 | QR/sticker-based student-page matching | P1 |
| FR-14 | LMS integration (Google Classroom, Canvas) | P1 |
| FR-15 | Math assignment templates (e.g., algebra, geometry problem layouts) | P2 |
| FR-16 | Support for graphs, coordinate planes, and geometric figures | P2 |
| FR-17 | Class-wide analytics (most-missed problems, common error types) | P2 |
| FR-18 | District-wide reporting | P3 |

### 8.3 Explicitly Out of Scope

| ID | Item | Notes |
|----|------|-------|
| OOS-01 | Science, history, ELA, or other non-math subjects | Future expansion only |
| OOS-02 | Essay or long-form written response grading | Not applicable to math MVP |
| OOS-03 | Deep LMS integration | v2+ |
| OOS-04 | District procurement / SSO | v3 |
| OOS-05 | Mobile-native capture app | Web upload acceptable for v1 |

---

## 9. Non-Functional Requirements

| ID | Category | Requirement |
|----|----------|-------------|
| NFR-01 | Privacy | Comply with FERPA and applicable student data regulations; minimal data retention |
| NFR-02 | Security | Encryption in transit and at rest; no training on student data without explicit consent |
| NFR-03 | Accuracy | Transparent grading rationale ("2/5: correct setup, error in simplification") |
| NFR-04 | Usability | Math teacher can complete first grading workflow without technical support |
| NFR-05 | Reliability | Graceful degradation when math OCR confidence is low; never silent failure on grades |
| NFR-06 | Auditability | Teacher approval trail; ability to revise and re-export |
| NFR-07 | Math fidelity | Recognize common equivalent forms (e.g., 0.5 vs. 1/2) when configured |

---

## 10. MVP Scope & Focus

### 10.1 Initial Assignment Types (Math Only)

| Assignment Type | MVP Fit | Rationale |
|-----------------|---------|-----------|
| **Problem sets (homework)** | Primary | High volume, repetitive grading, clear answer keys |
| **Short quizzes (5–15 problems)** | Primary | Frequent; fast feedback matters |
| **Unit tests** | Secondary (v1.1) | Longer; more partial-credit complexity |

### 10.2 Recommended Math Topics for MVP

Start with problems that have **structured numeric or algebraic answers** and **clear right/wrong criteria**:

- Arithmetic and order of operations
- Linear equations and simplification
- Basic algebra (solve for x, evaluate expressions)

Defer to post-MVP: proofs, constructions, complex graphs, word problems requiring NLP.

### 10.3 Explicitly Out of Scope for MVP

- Non-math subjects (science, history, ELA, etc.)
- Essay or open-ended written responses
- Advanced graphing, geometric proofs, or diagram-heavy assessments
- Universal "grade anything" across subjects
- Mobile-native capture app (web upload acceptable for v1)

---

## 11. Technical Considerations

> **System architecture:** Component responsibilities, communication patterns, deployment topology, and open boundary questions are documented in [ARCHITECTURE.md](./ARCHITECTURE.md).

### 11.1 Building Blocks

| Layer | Role | Notes |
|-------|------|-------|
| Capture | Paper → images | Phone upload, scanner API, bulk PDF |
| Math OCR / HTR | Handwriting → math content | Numerals, operators, fractions, exponents; specialized math HTR |
| Layout | Problem regions, work areas | Segment by problem number; detect multi-line work |
| Answer matching | Compare to key | Exact match; equivalent forms (fractions/decimals); symbolic where supported |
| Partial-credit engine | Apply rubric | Method vs. answer; step-level errors |
| Feedback | Student-facing comments | Problem-specific, constructive, brief |
| Review UI | Teacher override | Side-by-side: scan + extracted math + score + rubric breakdown |

### 11.2 Known Hard Problems (Plan Early)

1. Handwritten math symbols (fractions, exponents, square roots, negative signs)
2. Distinguishing similar numerals (1 vs. 7, 0 vs. 6) and sloppy arithmetic
3. Partial credit on multi-step problems (where exactly did the work go wrong?)
4. Alternate valid solution paths that differ from the answer key
5. Student/page matching when papers are out of order
6. Privacy and data handling in K–12 environments

---

## 12. Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| Inaccurate grades | High | Human approval required; confidence scores; audit trail |
| Math OCR errors (symbols, fractions) | High | Math-specific HTR; flag low-confidence; teacher review UI |
| Partial-credit disputes | Medium | Teacher-defined rubric; transparent step-level reasoning |
| Privacy violations (FERPA) | High | Minimal retention, encryption, clear data policy |
| Teacher distrust | Medium | Transparent reasoning; teacher always official grader |
| Parent/student pushback | Medium | Position AI as assistant; teacher signs off on all grades |
| Poor scan quality | Medium | Capture guidelines; flag unreadable problems |

---

## 13. Differentiation

Many tools grade **digital** math submissions or multiple-choice scans. Differentiation for **handwritten math papers** depends on:

- **Fast capture** (not one page at a time for an hour)
- **Reliable math handwriting recognition** (symbols, not just text)
- **Partial-credit fidelity** (grades match how *this* math teacher awards points)
- **Review speed** (teacher fixes 5 papers, not 30)
- **Math-specific feedback** (which step failed, not generic "wrong")

---

## 14. Roadmap

| Phase | Goal | Key Deliverables |
|-------|------|------------------|
| **0 — Validate** | Confirm pain with math teachers | 5–10 math teacher interviews; time study of problem-set grading |
| **1 — Prototype** | Prove "under 1 hour" on real math stack | Problem sets; answer key + partial credit; manual upload |
| **2 — Pilot** | Hit accuracy and satisfaction targets | 2–3 math classrooms; iterate on symbol OCR and review UX |
| **3 — Product** | Repeatable school-ready workflow | Onboarding, exports, reliability, support |

---

## 15. Open Questions

1. **Math level:** Middle school algebra first, or high school? (Affects symbol complexity.)
2. **Capture method:** Phone batch upload vs. school copier/scanner integration?
3. **Integration:** Standalone CSV/PDF export first, or Google Classroom from day one?
4. **Partial credit:** Simple tiers (full / partial / zero) vs. step-by-step rubric per problem?
5. **Pricing model:** Per teacher, per school, freemium with page limits?
6. **Geography:** US K–12 first (FERPA); international compliance later?

---

## 16. Appendix

### 16.1 Glossary

| Term | Definition |
|------|------------|
| **HTR** | Handwritten Text Recognition |
| **Math OCR** | Optical recognition of handwritten mathematical notation (numbers, symbols, expressions) |
| **Answer key** | Teacher-provided correct answers per problem |
| **Partial credit** | Points awarded for correct method or intermediate steps when the final answer is wrong |
| **Human-in-the-loop** | AI drafts; math teacher approves before publish |

### 16.2 References

- [ARCHITECTURE.md](./ARCHITECTURE.md) — High-level system architecture (components, diagrams, boundary ambiguities)
- [API.md](./API.md) — REST API contracts (endpoints, auth, request/response shapes)
- FERPA: Family Educational Rights and Privacy Act (US student data)
- Related market: Digital math graders (e.g., DeltaMath, Khan), scan-to-grade tools, LMS auto-grading

### 16.3 Out-of-Scope Subjects (Future Consideration)

Science, history, ELA, and other subjects are intentionally excluded from this PRD. They may be addressed in separate product documents if the math MVP succeeds.

---

## Document History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-08-29 | Initial PRD from project framework |
| 1.1 | 2026-08-29 | Scoped to math teachers only; removed science, history, and general subject references |
