# PRD Template

Copy and adapt. Replace bracketed placeholders. Delete optional sections if not applicable.

---

```markdown
# Product Requirements Document (PRD)

## [Product Name]

| Field | Value |
|-------|-------|
| **Document version** | 1.0 |
| **Status** | Draft |
| **Last updated** | [YYYY-MM-DD] |
| **Author** | [Author / Team] |
| **Scope** | [Primary user + explicit boundary, e.g., "K–12 math teachers only"] |

---

## 1. Executive Summary

[2–4 sentences: who has the problem, what the product does, primary benefit.]

**North-star outcome:** [One measurable sentence — the single outcome that defines success.]

---

## 2. Problem Statement

### 2.1 The Problem

[Primary user] faces [pain]. The work involves:

- [Specific pain point 1]
- [Specific pain point 2]
- [Specific pain point 3]

### 2.2 Current State vs. Target State

| Dimension | Current State | Target State |
|-----------|---------------|--------------|
| **Time** | [today] | [target] |
| **Quality / consistency** | [today] | [target] |
| **User load** | [today] | [target] |

### 2.3 Core Insight

[One sentence: the non-obvious bottleneck or insight that shapes the product.]

---

## 3. Why It Matters

- **[Theme 1]:** [Impact]
- **[Theme 2]:** [Impact]
- **[Theme 3]:** [Impact]

---

## 4. Goals & Success Metrics

### 4.1 Primary Goal

[Single primary goal with measurable outcome and typical scale, e.g., "≤ 60 minutes for ~30 items."]

### 4.2 Success Metrics

| Metric | Target |
|--------|--------|
| [Metric 1] | [Target] |
| [Metric 2] | [Target] |
| [User satisfaction] | [Target] |

### 4.3 Non-Goals (What Success Is Not)

- [What we are explicitly not optimizing for]
- [What human judgment we are not replacing]

---

## 5. Target Users & Stakeholders

### 5.1 Primary User: [Role]

- **Benefit:** [Main value]
- **Needs:** [Top needs]
- **Role in system:** [What they configure, approve, or own]

### 5.2 Secondary User: [Role] (optional)

- **Benefit:** [Value]
- **Role:** [How they interact — often indirect]

### 5.3 Other Stakeholders

| Stakeholder | Benefit | Key Concerns |
|-------------|---------|--------------|
| [Admin / buyer] | [Benefit] | [Compliance, cost, etc.] |

---

## 6. Proposed Solution

### 6.1 High-Level Workflow

```
[Input] → [Step 1] → [Step 2] → [Step 3] → [Human review] → [Output]
```

### 6.2 [Key Design Principle, e.g., Human-in-the-Loop]

[Explain the principle and why it builds trust or handles edge cases.]

### 6.3 Value Proposition

> For [target user] who [pain], this product [solution] so that [outcome].

---

## 7. User Journey

| Step | Actor | Action |
|------|-------|--------|
| 1. [Name] | [User / System] | [Action] |
| 2. [Name] | [User / System] | [Action] |

[Optional: one sentence on where the "win" occurs in the journey.]

---

## 8. Functional Requirements

### 8.1 MVP (Minimum Viable Product)

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-01 | [Requirement] | P0 |

### 8.2 Post-MVP (v2+)

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-XX | [Requirement] | P1 |

### 8.3 Explicitly Out of Scope

| ID | Item | Notes |
|----|------|-------|
| OOS-01 | [Item] | [Why / future phase] |

---

## 9. Non-Functional Requirements

| ID | Category | Requirement |
|----|----------|-------------|
| NFR-01 | Privacy | [Requirement] |
| NFR-02 | Security | [Requirement] |
| NFR-03 | Usability | [Requirement] |
| NFR-04 | Reliability | [Requirement] |
| NFR-05 | Auditability | [Requirement] |

---

## 10. MVP Scope & Focus

### 10.1 Initial Use Cases

| Use Case | MVP Fit | Rationale |
|----------|---------|-----------|
| [Primary use case] | Primary | [Why] |

### 10.2 Recommended Starting Constraints

[What to support first — topics, formats, volumes — and what to defer.]

### 10.3 Explicitly Out of Scope for MVP

- [Item]
- [Item]

---

## 11. Technical Considerations

> **System architecture:** [Link to ARCHITECTURE.md when it exists.]

### 11.1 Building Blocks

| Layer | Role | Notes |
|-------|------|-------|
| [Component] | [Role] | [Notes] |

### 11.2 Known Hard Problems (Plan Early)

1. [Hard problem]
2. [Hard problem]

---

## 12. Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| [Risk] | High / Medium / Low | [Mitigation] |

---

## 13. Differentiation

[What existing tools do vs. what this product does differently — 4–6 bullets.]

---

## 14. Roadmap

| Phase | Goal | Key Deliverables |
|-------|------|------------------|
| **0 — Validate** | [Goal] | [Deliverables] |
| **1 — Prototype** | [Goal] | [Deliverables] |
| **2 — Pilot** | [Goal] | [Deliverables] |
| **3 — Product** | [Goal] | [Deliverables] |

---

## 15. Open Questions

1. **[Topic]:** [Question and why it matters]
2. **[Topic]:** [Question]

---

## 16. Appendix

### 16.1 Glossary

| Term | Definition |
|------|------------|
| [Term] | [Definition] |

### 16.2 References

- [Related docs, regulations, competitors]

### 16.3 [Optional subsection]

[Future considerations, related products, etc.]

---

## Document History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | [YYYY-MM-DD] | Initial PRD |
```
