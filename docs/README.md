# Documentation

Product and technical documentation for the **AI Physical Math Paper Grading Assistant**.

| Document | Description | Status |
|----------|-------------|--------|
| [ARCHITECTURE-GUIDE.md](./ARCHITECTURE-GUIDE.md) | **Start here** — plain-language architecture + API overview | Draft v1.0 |
| [PRD.md](./PRD.md) | Product requirements: users, workflow, functional/non-functional requirements, roadmap | Draft v1.1 |
| [ARCHITECTURE.md](./ARCHITECTURE.md) | High-level system architecture: components, communication, diagrams, boundary ambiguities | Draft v1.0 |
| [API.md](./API.md) | REST API contracts: endpoints, request/response shapes, auth, errors | Draft v1.0 |
| [EPICS-AND-STORIES.md](./EPICS-AND-STORIES.md) | **Epics & user stories** (P0/P1) for sprint planning | Draft v1.0 |
| [ENGINEERING-BACKLOG.md](./ENGINEERING-BACKLOG.md) | Epics → stories → UI/API/pipeline/DB tasks + sprint plan | Draft v1.1 |
| [PRODUCT-BACKLOG.md](./PRODUCT-BACKLOG.md) | Epics, features, stories, MVP boundaries, FR traceability | Draft v1.0 |
| [DEPENDENCY-MAP.md](./DEPENDENCY-MAP.md) | Epic and component dependency graphs, critical path | Draft v1.0 |
| [PRIORITY.md](./PRIORITY.md) | Phased delivery plan, MoSCoW, top stories | Draft v1.0 |

## How the documents relate

- **PRD** defines *what* the product must do and *why*.
- **Architecture** defines *how* the system is structured to satisfy the PRD — components, async pipeline, data stores, and integration boundaries.
- **Architecture guide** explains architecture and API in plain language before you read the full specs.
- **API** defines the REST contract between clients and the application layer.
- **Backlog, dependency map, and priority** turn the PRD into build order and scope boundaries.

When PRD open questions (§15) are resolved, update both documents: requirements in the PRD, system boundaries and component design in the architecture doc.

## Quick links

- [Architecture reader's guide (start here)](./ARCHITECTURE-GUIDE.md)
- [Executive summary & north-star outcome](./PRD.md#1-executive-summary)
- [MVP functional requirements](./PRD.md#81-mvp-minimum-viable-product)
- [Architecture overview & diagrams](./ARCHITECTURE.md#2-architecture-overview)
- [API contracts & endpoint summary](./API.md#12-endpoint-summary)
- [PRD ambiguities affecting system boundaries](./ARCHITECTURE.md#6-prd-ambiguities--system-boundaries)
