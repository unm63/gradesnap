# GradeSnap — Priority & Delivery Plan

Prioritized delivery view aligned with PRD §14 roadmap, MVP FRs (P0), and [DEPENDENCY-MAP.md](./DEPENDENCY-MAP.md).

**Priority levels:**

| Level | Meaning | Target |
|-------|---------|--------|
| **P0** | MVP must-have; blocks pilot | Phase 1–2 |
| **P1** | MVP should-have; pilot quality | Phase 2 |
| **P2** | Post-MVP v2 | Phase 3+ |
| **P3** | Future | Backlog |

**MoSCoW tags:** Must / Should / Could / Won't (for MVP).

---

## 1. Executive priority (what to build first)

### Phase 0 — Validate (PRD §14)

No production code required. Priority is learning.

| Priority | Item | Outcome |
|----------|------|---------|
| P0 | 5–10 teacher interviews | Confirm pain, rubric habits |
| P0 | Time study on manual grading | Baseline for ≤60 min / ≤15 min review targets |
| P0 | Resolve OCR build vs. buy (ARCH §6.1) | Unblocks E6 |
| P0 | Resolve partial-credit model (ARCH §6.2, PRD Q4) | Unblocks E8 |

---

### Phase 1 — Prototype (“one stack end-to-end”)

**Goal:** Prove technical path on real papers with manual upload.

| Order | Epic / feature | MoSCoW | Rationale |
|-------|----------------|--------|-----------|
| 1 | E11p Minimal infra (DB, storage, queue, TLS) | Must | Foundation |
| 2 | E1-F1 Auth (simple) | Must | Multi-session teacher |
| 3 | E3-F1–F3 Assignment + key + tier rubric | Must | FR-02, FR-03 |
| 4 | E4-F1–F3 Upload + job status | Must | FR-01 |
| 5 | E5-F1–F2 Preprocess + layout (baseline) | Must | FR-05 |
| 6 | E6-F1 OCR integration (vendor or v1 model) | Must | FR-04 |
| 7 | E8-F1–F2 Match + partial credit (minimal) | Must | FR-06, FR-07 |
| 8 | E9-F2 Review UI read-only (scan + extract + score) | Must | Prove trust |
| 9 | E7-F2 Manual student mapping only | Must | FR-11 without roster |
| 10 | E6-F2 Flag low confidence | Must | NFR-05 |

**Defer in Phase 1:** E10 export, E2 roster, E9 overrides, E4 SSE (poll OK), E11 audit polish.

**Exit criteria:** One real class set processed; teacher can inspect every score against scans.

---

### Phase 2 — Pilot (accuracy + review UX)

**Goal:** Hit PRD success metrics (agreement, review time, satisfaction).

| Order | Epic / feature | MoSCoW | Rationale |
|-------|----------------|--------|-----------|
| 11 | E8-F3–F5 Feedback + rationale + ambiguity flags | Must | FR-08, FR-09, NFR-03 |
| 12 | E9-F1, F3–F5 Queue, overrides, approve | Must | FR-10, human-in-the-loop |
| 13 | E10-F1–F3 CSV + PDF export after approve | Must | FR-12 |
| 14 | E7-F1 Name OCR suggest | Should | FR-11 quality |
| 15 | E2-F1 Class roster | Should | Faster mapping |
| 16 | E4-F4 SSE progress | Should | UX for 60-min SLA |
| 17 | E3-F4 Equivalence rules UI | Should | NFR-07 |
| 18 | E11-F2 Audit trail | Must | NFR-06 |
| 19 | E11-F3 Retention policy + docs | Must | NFR-01 |

**Exit criteria:** 2–3 classrooms; ≥90% within 1 point; ≤15 min review; ≥80% would use again.

---

### Phase 3 — Product (school-ready)

| Order | Item | Priority |
|-------|------|----------|
| 20 | Onboarding, help, capture guidelines | P1 |
| 21 | Reliability hardening, job SLA alerts (E11-F4) | P1 |
| 22 | Unit tests in MVP scope (quizzes + problem sets) | P1 |
| 23 | FR-13 QR matching | P2 |
| 24 | FR-14 LMS | P2 |
| 25 | FR-17 Analytics | P2 |
| 26 | District SSO (OOS-04) | P3 |

---

## 2. Epic priority matrix

| Epic | Name | Phase | Priority | MoSCoW |
|------|------|-------|----------|--------|
| E11 | Platform / NFR | 1–2 | P0 | Must |
| E1 | Identity | 1 | P0 | Must |
| E3 | Assignment config | 1 | P0 | Must |
| E4 | Ingest & jobs | 1 | P0 | Must |
| E5 | Preprocess & layout | 1 | P0 | Must |
| E6 | Math OCR | 1 | P0 | Must |
| E8 | Grading engine | 1–2 | P0 | Must |
| E9 | Review & approval | 2 | P0 | Must |
| E10 | Export | 2 | P0 | Must |
| E7 | Student mapping | 1–2 | P0 manual; P1 OCR | Must / Should |
| E2 | Class roster | 2 | P1 | Should |
| E12 | Post-MVP | 3+ | P2–P3 | Could / Won't now |

---

## 3. User story priority (top 20 Must-haves)

| Rank | Story ID | Summary |
|------|----------|---------|
| 1 | US-3.1–3.3 | Create assignment, key, rubric |
| 2 | US-4.1 | Batch upload |
| 3 | US-4.3 | Job status |
| 4 | US-6.2 | Low-confidence flags, no silent failure |
| 5 | US-8.1–8.2 | Match + partial credit |
| 6 | US-9.2 | Side-by-side review |
| 7 | US-7.2 | Manual student mapping |
| 8 | US-9.3 | Override grades |
| 9 | US-9.5 | Approve job |
| 10 | US-10.1 | CSV export |
| 11 | US-10.3 | Export gated on approval |
| 12 | US-1.1–1.2 | Account login |
| 13 | US-8.3–8.4 | Feedback + rationale |
| 14 | US-9.1 | Flagged queue |
| 15 | US-9.4 | Resolve flags |
| 16 | US-10.2 | PDF feedback sheets |
| 17 | US-4.2 | Upload validation errors |
| 18 | US-11.2 | Audit trail |
| 19 | US-3.4 | Equivalence rules |
| 20 | US-7.1 | Name OCR suggest |

---

## 4. Won't-do for MVP (explicit)

| Item | PRD ref | Revisit |
|------|---------|---------|
| Non-math subjects | OOS-01 | Separate product |
| Mobile-native app | OOS-05 | v2+ |
| LMS integration | FR-14 | P1 post-MVP |
| District SSO | OOS-04 | v3 |
| QR matching | FR-13 | P1 |
| Student self-serve portal | ARCH §6.10 | TBD |
| Graphs / geometry OCR | FR-16 | P2 |

---

## 5. Risk-adjusted priorities

If schedule slips, cut in this order (last = cut first):

1. ~~PDF export~~ → CSV only temporarily  
2. ~~SSE~~ → polling only  
3. ~~E2 roster~~ → manual mapping only  
4. ~~US-7.1 name OCR~~ → manual only  
5. ~~Equivalence UI~~ → exact match only  
6. **Never cut:** flags on low confidence, teacher approve gate, audit on overrides  

---

## 6. Open decisions → priority impact

Resolve by end of Phase 0 or early Phase 1:

| Decision | If delayed… |
|----------|-------------|
| OCR vendor | E6 slips entire critical path |
| Rules vs. LLM grading | E8 rework risk in pilot |
| CSV schema | E10 rework for schools |
| Retention TTL | Pilot legal review blocked |

---

## 7. Document cross-reference

| Need | Document |
|------|----------|
| Understand architecture | [ARCHITECTURE-GUIDE.md](./ARCHITECTURE-GUIDE.md) |
| Epics & stories | [PRODUCT-BACKLOG.md](./PRODUCT-BACKLOG.md) |
| Build order | [DEPENDENCY-MAP.md](./DEPENDENCY-MAP.md) |
| API implementation | [API.md](./API.md) |

---

## Document history

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-09-21 | Initial priority plan |
