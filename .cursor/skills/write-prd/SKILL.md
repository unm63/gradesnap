---
name: write-prd
description: >-
  Draft, revise, or extend Product Requirements Documents (PRD.md). Use when
  the user asks to write, create, update, or review a PRD, product requirements,
  functional requirements, MVP scope, user journeys, or success metrics for a
  new or existing product.
---

# Write PRD

Guides creation and revision of product requirements documents. Output goes in `docs/PRD.md` unless the user specifies another path.

## Before Writing

Gather or infer these inputs. Ask only for gaps that block drafting:

| Input | Why it matters |
|-------|----------------|
| Product name & one-line pitch | Executive summary |
| Primary user & scope boundaries | Users, non-goals, out-of-scope |
| Core problem & current pain | Problem statement |
| North-star outcome | Measurable primary goal |
| MVP vs. post-MVP features | Requirements tables |
| Compliance context (e.g., FERPA, HIPAA) | NFRs, risks |
| Known open decisions | Open Questions section |

**Existing PRD in repo:** Read it first. Preserve structure, IDs, and document history when updating.

**Reference example:** See [template.md](template.md) for the full section skeleton. See `docs/PRD.md` in this project for a completed example.

---

## Workflow

### New PRD

```
Task Progress:
- [ ] 1. Confirm scope, users, and MVP boundary
- [ ] 2. Draft sections 1–7 (problem → user journey)
- [ ] 3. Draft section 8 (FR/OOS with IDs) and section 9 (NFRs)
- [ ] 4. Draft sections 10–15 (MVP focus, tech notes, risks, roadmap, open Qs)
- [ ] 5. Add appendix (glossary, references, document history)
- [ ] 6. Run quality checklist (below)
- [ ] 7. Write file; cross-link ARCHITECTURE.md if architecture doc exists
```

### Update Existing PRD

1. Read current `PRD.md` and note version in document history.
2. Apply changes surgically — do not reorder sections or renumber IDs unless necessary.
3. Bump document version (patch for clarifications, minor for scope changes).
4. Add document history row with date and summary of changes.
5. If requirements affect system boundaries, note that `ARCHITECTURE.md` may need updating.

### Partial Requests

When the user asks for only one section (e.g., "add functional requirements"):

- Match tone and terminology of existing sections.
- Assign the next available ID in sequence (FR-XX, NFR-XX, OOS-XX).
- Do not duplicate content already covered elsewhere.

---

## Writing Principles

1. **Lead with outcomes, not features.** Every feature ties to teacher/user time saved, accuracy, or trust.
2. **Quantify success.** Prefer concrete targets (time, %, agreement rates) over "fast" or "accurate."
3. **Scope aggressively.** Explicit non-goals and out-of-scope tables prevent creep.
4. **Human-in-the-loop by default** for high-stakes AI (grading, medical, legal) — state who approves and who is liable.
5. **ID everything testable.** Functional and non-functional requirements get stable IDs for traceability to architecture and tickets.
6. **Separate MVP from v2+.** Never bury post-MVP items in MVP tables.
7. **Flag ambiguity.** Unresolved product decisions go in §15 Open Questions — not hidden assumptions in requirements.
8. **Plain language.** Write for a smart non-engineer stakeholder; put deep technical design in ARCHITECTURE.md, not the PRD.

---

## Section Guidance

| § | Section | Must include |
|---|---------|--------------|
| 1 | Executive Summary | Problem, solution, **north-star outcome** (one sentence) |
| 2 | Problem Statement | Pain bullets, current vs. target table, **core insight** |
| 3 | Why It Matters | 3–5 bullets on impact (users, scale, business) |
| 4 | Goals & Metrics | Primary goal, metrics table, **non-goals** |
| 5 | Users & Stakeholders | Primary, secondary, stakeholder table (benefit + concerns) |
| 6 | Proposed Solution | Workflow diagram (text), design principle, value prop quote |
| 7 | User Journey | Step / actor / action table |
| 8 | Functional Requirements | MVP (P0), post-MVP (P1–P3), out-of-scope (OOS-XX) |
| 9 | Non-Functional Requirements | NFR-XX: privacy, security, usability, auditability |
| 10 | MVP Scope & Focus | Assignment types, topic boundaries, explicit MVP exclusions |
| 11 | Technical Considerations | Building blocks table, known hard problems; link ARCHITECTURE.md |
| 12 | Risks & Mitigations | Impact-rated table |
| 13 | Differentiation | What competitors do vs. what this product does differently |
| 14 | Roadmap | Phased goals (validate → prototype → pilot → product) |
| 15 | Open Questions | Numbered unresolved decisions |
| 16 | Appendix | Glossary, references, document history |

---

## ID Conventions

| Prefix | Use | Priority / notes |
|--------|-----|------------------|
| `FR-XX` | Functional requirement | P0 = MVP, P1–P3 = post-MVP |
| `NFR-XX` | Non-functional requirement | No priority column — all apply |
| `OOS-XX` | Explicitly out of scope | Include rationale or target phase |

Number sequentially. Never reuse IDs for different requirements.

---

## Header Metadata Block

Every PRD starts with:

```markdown
| Field | Value |
|-------|-------|
| **Document version** | X.Y |
| **Status** | Draft / Review / Approved |
| **Last updated** | [date] |
| **Author** | [team or name] |
| **Scope** | [one-line scope boundary] |
```

---

## Quality Checklist

Before delivering, verify:

- [ ] North-star outcome is one clear, measurable sentence
- [ ] Every MVP FR is testable and scoped to P0
- [ ] Non-goals and OOS items exist and don't contradict MVP
- [ ] Success metrics have numeric targets or clear measurement method
- [ ] User journey covers end-to-end flow including failure/review paths
- [ ] Open Questions lists unresolved decisions (not already decided in body)
- [ ] Glossary defines domain terms used in the doc
- [ ] Document history updated with version bump
- [ ] No implementation details (APIs, frameworks, DB schemas) — defer to ARCHITECTURE.md
- [ ] Terminology consistent throughout (pick one term per concept)

---

## Output

- **Default path:** `docs/PRD.md`
- **On create:** Also suggest updating `docs/README.md` if a docs index exists
- **After substantive scope changes:** Remind user to review or update `docs/ARCHITECTURE.md`

---

## Additional Resources

- Full section template: [template.md](template.md)
