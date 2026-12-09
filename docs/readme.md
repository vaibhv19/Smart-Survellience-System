# Documentation System & Master Index

> [!IMPORTANT]
> **Start Here (Top-Level Authority):** [DEMO_SCOPE.md](DEMO_SCOPE.md) — Defines the frozen **Solo Demo Build** scope and supersedes multi-team/full-scope specifications wherever they conflict.
>
> Solo demo build, see [DEMO_SCOPE.md](DEMO_SCOPE.md). Sections below describe the full-scope design; deferred items are marked [DEFERRED].  
> Active Solo Roadmap: [solo-demo-plan.md](04_IMPLEMENTATION_PLAN/solo-demo-plan.md) · Live Demo Runbook: [DEMO_RUNBOOK.md](DEMO_RUNBOOK.md) · Project Overview: [Root README](../README.md).

**Project:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions
**Team:** Solo B.Tech final-year demo build (originally documented for a 4-member team M1–M4)

---

## 1. Why This Documentation Exists

This project follows a **specification-first, contract-driven** process — all data schemas, module boundaries, and team responsibilities are defined *before* code is written.

This documentation suite:
- **Creates a single source of truth** — every team member builds against the same requirements, data formats, and benchmarks.
- **Prevents integration problems** — data contracts (bounding boxes, tracking IDs, API payloads) are locked down before modules are built separately.
- **Clarifies ownership** — each of the 4 modules (M1–M4) has clearly defined responsibilities and boundaries.
- **Ensures academic rigor** — full traceability from problem statement to unit tests, hardware benchmarks, and evaluation metrics.

---

## 2. Directory Structure

```
docs/
├── DEMO_SCOPE.md                             # Top-level authority — solo demo scope
├── DEMO_RUNBOOK.md                           # Step-by-step live demo script & fallback plan
├── readme.md                                 # This file — master index
├── project-context.md                        # Project baseline and source of truth
├── final-project-audit.md                    # System readiness audit
├── documentation-syntax-audit.md             # Syntax and formatting audit report
│
├── _audit/                                   # Documentation consistency audit reports
├── _archive/team-plan/                       # [DEFERRED] Archived 4-person timeline & M1–M4 phases
│
├── 01_PROJECT_PLANNING/                      # Vision, scope, and tech stack
│   ├── synopsis-document-index.md            # Guide for project synopsis documents
│   ├── prd.md                                # Product Requirements (features, constraints, personas)
│   ├── tech-stack.md                         # Chosen frameworks, libraries, and rationale
│   └── system-architecture.md                # End-to-end pipeline and system design
│
├── 02_TECHNICAL_SPECIFICATIONS/              # Engineering contracts and schemas
│   ├── module-interface-contract.md          # Data structures and formats between modules
│   ├── dataset-and-data-plan.md              # [DEFERRED] Custom training dataset & annotation plan
│   ├── database-schema.md                    # Data models, indexes
│   ├── ai-tracking-rules-spec.md             # Zone definitions, violation rule logic
│   ├── backend-api-spec.md                   # REST/WebSocket endpoints, auth
│   ├── frontend-spec.md                      # UI pages, state management, alert UX
│   └── evidence-alerting-spec.md             # Incident packet generation and clip storage
│
├── 03_WORK_SPLIT/                            # [DEFERRED] 4-person module split (reference only)
│   ├── team-responsibility.md                # RACI matrix and cross-cutting duties
│   ├── m1-ai-detection.md                    # Detection — datasets, model, inference
│   ├── m2-tracking-rules.md                  # Tracking — spatial/temporal rules
│   ├── m3-frontend.md                        # Frontend — dashboard, alerts, analytics
│   └── m4-integration-backend.md             # Backend — APIs, database, system glue
│
├── 04_IMPLEMENTATION_PLAN/                   # Solo demo execution roadmap
│   └── solo-demo-plan.md                     # Milestones D0–D6 for solo demo build
│
├── 05_TESTING_EVALUATION/                    # QA, benchmarking, academic evaluation
│   ├── testing-plan.md                       # Unit, integration, E2E, regression tests
│   └── evaluation-plan.md                    # Precision/Recall, FPS, latency metrics
│
└── 06_TEAM_MANAGEMENT/                       # Governance and collaboration
    ├── git-workflow.md                       # Branching, commits, PR reviews
    ├── collaboration-workflow.md             # Standups, code reviews, pair programming
    ├── task-tracking.md                      # Issue board, labels, priorities
    ├── definition-of-done.md                 # Quality bar for features and milestones
    ├── blocker-and-escalation.md             # Escalation procedures and risk management
    ├── technical-decision-log.md             # Architecture Decision Records (ADRs)
    ├── decision-closure-register.md          # Decision inventory and freeze register
    └── knowledge-sharing.md                  # Setup runbooks, troubleshooting, shared notes
```

---

## 3. Authoring Sequence

Documents must be written in order. Downstream docs depend on upstream docs — writing them out of order causes rework.

```mermaid
flowchart TD
    subgraph Phase_0["Phase 0: Governance Baseline"]
        P0_A["06_TEAM_MANAGEMENT/git-workflow.md"]
        P0_B["06_TEAM_MANAGEMENT/collaboration-workflow.md"]
        P0_C["06_TEAM_MANAGEMENT/task-tracking.md"]
    end

    subgraph Phase_1["Phase 1: Foundational Vision & Scope"]
        P1_A["01_PROJECT_PLANNING/prd.md"] --> P1_B["01_PROJECT_PLANNING/tech-stack.md"]
        P1_B --> P1_C["01_PROJECT_PLANNING/system-architecture.md"]
    end

    subgraph Phase_2["Phase 2: Technical Specifications & Contracts"]
        P1_C --> P2_A["02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md"]
        P2_A --> P2_B["02_TECHNICAL_SPECIFICATIONS/dataset-and-data-plan.md"]
        P2_A --> P2_C["02_TECHNICAL_SPECIFICATIONS/database-schema.md"]
        P2_A --> P2_D["02_TECHNICAL_SPECIFICATIONS/ai-tracking-rules-spec.md"]
        P2_C --> P2_E["02_TECHNICAL_SPECIFICATIONS/backend-api-spec.md"]
        P2_E --> P2_F["02_TECHNICAL_SPECIFICATIONS/frontend-spec.md"]
        P2_D --> P2_G["02_TECHNICAL_SPECIFICATIONS/evidence-alerting-spec.md"]
        P2_E --> P2_G
    end

    subgraph Phase_3["Phase 3: Work Split & Responsibilities"]
        P2_A --> P3_A["03_WORK_SPLIT/team-responsibility.md"]
        P1_A --> P3_A
        P3_A --> P3_B["03_WORK_SPLIT/m1-ai-detection.md"]
        P3_A --> P3_C["03_WORK_SPLIT/m2-tracking-rules.md"]
        P3_A --> P3_D["03_WORK_SPLIT/m3-frontend.md"]
        P3_A --> P3_E["03_WORK_SPLIT/m4-integration-backend.md"]
    end

    subgraph Phase_4["Phase 4: Implementation Roadmaps"]
        P3_B --> P4_A["04_IMPLEMENTATION_PLAN/solo-demo-plan.md"]
        P3_C --> P4_A
        P3_D --> P4_A
        P3_E --> P4_A
        P4_A --> P4_B["_archive/team-plan/ (4-Person Plans)"]
    end

    subgraph Phase_5["Phase 5: Verification & Quality Assurance"]
        P2_A --> P5_A["05_TESTING_EVALUATION/testing-plan.md"]
        P4_A --> P5_A
        P1_A --> P5_B["05_TESTING_EVALUATION/evaluation-plan.md"]
        P2_D --> P5_B
    end

    P0_C --> P1_A
```

### Drafting Phases

1. **Phase 0: Governance** — Set up Git workflow, collaboration rules, and Definition of Done before writing begins.
2. **Phase 1: Project Scope** — Define what the system does, the target environment, and the tech stack.
3. **Phase 2: Technical Specs** — Write the Module Interface Contract first, then data schemas, rules, APIs, frontend specs, and evidence specs.
4. **Phase 3: Work Allocation** — Assign each team member their module scope, bounded by the frozen contracts.
5. **Phase 4: Implementation Plans** — Create the master timeline and per-module phase breakdowns.
6. **Phase 5: Testing & Evaluation** — Define test strategies and academic evaluation metrics.

---

## 4. Authoritative Documents (Source of Truth)

When documents conflict, these hold final authority:

| Domain | Authoritative Document | Rule |
|---|---|---|
| **Demo Scope (Top Authority)** | `DEMO_SCOPE.md` | Master authority for the solo demo build; overrides full-team specs where scoped down. |
| **Project Baseline** | `project-context.md` | Baseline assumptions, pipeline, and constraints. |
| **System Scope** | `prd.md` | Defines what is in-scope and out-of-scope. No unapproved features. |
| **Module Communication** | `module-interface-contract.md` | Exact field names, data types, coordinate systems, and transport formats. No unilateral changes. |
| **System Design** | `system-architecture.md` | Pipeline flow, storage mechanisms, and execution environments. |
| **Data Storage** | `database-schema.md` | Entity models, relations, and indexing. |
| **Architectural Changes** | `technical-decision-log.md` | Any change to a frozen contract must be recorded via an ADR. |

---

## 5. Freezing Prerequisites

Don't author downstream documents until their upstream dependencies are frozen:

| Document | Must Wait For | Why |
|---|---|---|
| `module-interface-contract.md` | `prd.md` & `system-architecture.md` | Can't define payload fields until pipeline boundaries are set. |
| `ai-tracking-rules-spec.md` | `prd.md` | Rule triggers depend on approved requirements. |
| `database-schema.md` | `prd.md` & `system-architecture.md` | Data models must match defined entities and storage technology. |
| `backend-api-spec.md` | `module-interface-contract.md` & `database-schema.md` | APIs can't be defined until contracts and DB entities are stable. |
| `frontend-spec.md` | `prd.md` & `backend-api-spec.md` | UI views consume the backend API and PRD user stories. |
| `evidence-alerting-spec.md` | `module-interface-contract.md` & `ai-tracking-rules-spec.md` | Evidence packets need frozen alert structures. |
| `03_WORK_SPLIT/*` | All of `02_TECHNICAL_SPECIFICATIONS/` | Work can't be assigned until each module's scope is concrete. |
| `04_IMPLEMENTATION_PLAN/*` | `03_WORK_SPLIT/` & `02_TECHNICAL_SPECIFICATIONS/` | Schedules can't be planned without clear task boundaries. |
| `05_TESTING_EVALUATION/*` | `prd.md` & `02_TECHNICAL_SPECIFICATIONS/` | Test assertions need definitive expected outputs. |
