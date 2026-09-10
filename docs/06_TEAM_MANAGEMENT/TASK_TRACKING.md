# Task Tracking & Project Board Governance

**Project Title:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Document ID:** `TASK_TRACKING.md`  
**Status:** Authoritative Operational Task Governance  
**Version:** 2.0.0  
**Target Horizon:** 12-Week Academic Semester Major Project  
**Integration Lead:** Vaibhav — M4: Integration / Backend / System Engineer  
**Parent Specifications & References:**
- [Master Timeline (`00_MASTER_TIMELINE.md`)](../04_IMPLEMENTATION_PLAN/00_MASTER_TIMELINE.md)
- [Team Responsibilities (`TEAM_RESPONSIBILITY.md`)](../03_WORK_SPLIT/TEAM_RESPONSIBILITY.md)
- [Definition of Done (`DEFINITION_OF_DONE.md`)](DEFINITION_OF_DONE.md)
- [Git Workflow (`GIT_WORKFLOW.md`)](GIT_WORKFLOW.md)
- [Blocker Resolution & Escalation (`BLOCKER_AND_ESCALATION.md`)](BLOCKER_AND_ESCALATION.md)

---

## 1. Task Planning Hierarchy

Project work is structured in a clear, 4-tier operational hierarchy to ensure day-to-day coding activities remain directly traceable to semester milestones:

```
┌─────────────────────────────────────────────────────────────┐
│ 1. SEMESTER MILESTONE (M0 through M11)                      │
│ High-level integration gates defined in Master Timeline     │
├─────────────────────────────────────────────────────────────┤
│ 2. SUBSYSTEM PHASE (M1: 9 Phases, M2: 14, M3: 16, M4: 17)   │
│ Module-level engineering stages defined in implementation   │
├─────────────────────────────────────────────────────────────┤
│ 3. TRACKABLE SPRINT TASK (GitHub Issue / Card)              │
│ Individual unit of work deliverable in 1 to 4 days          │
├─────────────────────────────────────────────────────────────┤
│ 4. SUBTASK / PR CHECKLIST ITEM                              │
│ Concrete technical steps (e.g. write function, add test)    │
└─────────────────────────────────────────────────────────────┘
```

1. **Milestone (M0 to M11):** Strategic cross-track checkpoints (e.g. `Milestone 1 Core: First Complete Vertical Slice Validated` at Week 5).
2. **Implementation Phase:** Modular engineering chapters defined in track plans (e.g. `M2 Phase 05: Restricted-Zone Rule`).
3. **Sprint Task (Primary Tracking Unit):** Concrete deliverable managed on the project board (e.g. `[M2-P05-T01] Implement Ray-Casting PIP algorithm`).
4. **Subtask (PR Checklist):** Fine-grained code steps embedded in PR descriptions (e.g. `Implement concave polygon handler`, `Add 10 unit test cases`).

---

## 2. Project Board Structure (GitHub Projects Kanban)

The team utilizes a centralized GitHub Projects Kanban board organized into six standard operational columns:

```
[ Backlog ] ──▶ [ Ready ] ──▶ [ In Progress ] ──▶ [ Blocked ] ──▶ [ In Review (PR) ] ──▶ [ Done ]
```

### 2.1 Column Definitions & Transition Policies
- **Backlog:** Future implementation phases and potential enhancements. Tasks are unassigned until groomed.
- **Ready:** Groomed tasks with explicit requirements, assigned owners, and verified prerequisites. Ready to be pulled into a sprint.
- **In Progress:** Tasks actively being implemented.
  - **Strict WIP Limit: Maximum 2 active tasks per engineer** to prevent multitasking fragmentation and stale branches.
- **Blocked:** Work halted due to an external dependency, contract mismatch, or hardware failure. (Must link to a Blocker item in [Blocker Resolution & Escalation (`BLOCKER_AND_ESCALATION.md`)](BLOCKER_AND_ESCALATION.md)).
- **In Review (PR):** Implementation complete and submitted as a GitHub Pull Request awaiting peer review.
- **Done:** Code merged into `develop`, verified against [Definition of Done (`DEFINITION_OF_DONE.md`)](DEFINITION_OF_DONE.md), with integration validated.

---

## 3. Standard Task Card Template

Every task card created on the project board must follow this uniform markdown schema:

```markdown
### Task Title: [Track-Phase-ID] Short descriptive title
*Example: [M2-P05-T01] Implement Point-in-Polygon Ray-Casting Algorithm*

**Metadata:**
- **Owner / Assignee:** M1 / M2 / M3 / M4 (Vaibhav)
- **Target Milestone:** [e.g. M8 - Milestone 1 Core]
- **Estimated Duration:** [e.g. 2 Days]
- **Track Phase Document:** [Phase 05 — Restricted Zone Rule](../04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/PHASE_05_RESTRICTED_ZONE_RULE.md)

**Task Description:**
Brief summary explaining what technical capability is being constructed and why.

**Dependencies & Prerequisites:**
- [x] Pre-requisite task A completed (e.g. Coordinate bounds validator available).
- [ ] Upstream input ready (e.g. M1 Contract 1 `DetectionBatch` format verified).

**Expected Outputs:**
- Source files: `src/rules/spatial_math.py`
- Test files: `tests/unit/test_spatial_math.py`

**Acceptance Criteria (Definition of Done):**
- [ ] Mathematical ray-casting algorithm correctly identifies interior, exterior, and edge points.
- [ ] All coordinates are normalized in range $[0.0, 1.0]$.
- [ ] Unit test suite passes with $\ge 90\%$ branch coverage.
- [ ] Execution latency $\le 2.0\text{ms}$ per polygon check on 10 active tracks.

**Status & Blockers:**
- Status: `In Progress`
- Active Blocker: None (or describe impediment).

**Related PR:** #15 (linked once opened)
```

---

## 4. Cross-Module Dependency Tracking

In an integrated surveillance system, modules are deeply interconnected. To prevent surprise delays, dependencies must be made explicitly visible on task cards:

```
Perception (M1) ──────▶ Tracking & Rules (M2) ──────▶ System Backend (M4) ──────▶ Dashboard (M3)
(Contract 1: Boxes)     (Contract 5: Events)         (Contract 6 & 7: API/WS)    (Contract 8: Review)
```

### 4.1 Primary Critical-Path Dependencies

| Upstream Producer | Deliverable Contract | Required By | Operational Dependency Rule |
|---|---|---|---|
| **M1 (Perception)** | Contract 1: `DetectionBatch` | **M2 (Tracking)** | M2 cannot finalize tracker tuning without bounding box input. *Rule: If M1 is delayed, M2 uses `mock_detection_generator()`.* |
| **M2 (Rules)** | Contract 5: `PotentialViolationPayload` | **M4 (Backend)** | M4 cannot test event ingestion or evidence clipping without events. *Rule: If M2 is delayed, M4 uses `generate_mock_violation()`.* |
| **M4 (Backend)** | Contracts 6 & 7: REST / WebSockets | **M3 (Frontend)** | M3 cannot test live dashboard alert banners without backend endpoints. *Rule: If M4 is delayed, M3 uses `mockApi.ts`.* |
| **M3 (Frontend)** | Contract 8: Adjudication Action | **M4 (Backend)** | M4 cannot verify human review audit trails without review submission payloads. *Rule: Tested via `pytest` curl fixtures.* |

### 4.2 The "No Silent Waiting" Mandate
> [!IMPORTANT]
> **Anti-Blocker Rule:** Under no circumstances should any team member sit idle waiting for an upstream teammate to finish a module.
> - If an upstream dependency is delayed past its scheduled date, the downstream engineer **must immediately notify the team** in `#general-sync` and switch to the agreed mock fixture (e.g. `mockApi.ts` or synthetic JSON detection streams).
> - Work continues unhindered in decoupled mock mode until the live upstream module is ready for integration handoff.

---

## 5. Daily Task Management Routine

Engineers manage their daily tasks according to three simple habits:

1. **Morning Board Inspection (10:00 AM):**
   - Check the **In Progress** column. Ensure your active branch matches your active task card.
   - If blocked, move the card to **Blocked**, label it with `blocker:p0` or `blocker:p1`, and post in `#general-sync`.
2. **Branch & PR Linking:**
   - Always include the task identifier in your branch name: `feature/m2-p05-ray-casting`.
   - In your PR description, write `Closes #15` so the task card automatically moves across columns when merged.
3. **Closing a Task:**
   - Never move a card to **Done** merely because code has been written.
   - A card is moved to **Done** only when all acceptance criteria and the [Definition of Done (`DEFINITION_OF_DONE.md`)](DEFINITION_OF_DONE.md) are verified and the PR is merged into `develop`.

---

## 6. Task Status Transition Matrix

| Current Status | Next Permitted Status | Transition Requirement & Action |
|---|---|---|
| **Backlog** | **Ready** | Task is fully specified, assigned an owner, and prerequisites are available. |
| **Ready** | **In Progress** | Engineer starts active work (WIP limit verified: $\le 2$ tasks in progress). Branch created. |
| **In Progress** | **Blocked** | Technical impediment halts work for $> 60\text{ minutes}$. Blocker recorded. |
| **Blocked** | **In Progress** | Impediment resolved or temporary mock fallback activated. Work resumes. |
| **In Progress** | **In Review (PR)** | Code written, unit tests pass locally, PR opened on GitHub with template completed. |
| **In Review** | **Done** | PR approved by peer reviewer, merged into `develop`, downstream integration verified. |

---

## 7. Board Governance & Audit Responsibilities

- **Weekly Board Hygiene Audit (Vaibhav / M4):** Every Friday before the Saturday sync, Vaibhav reviews the board to ensure:
  - No stale tasks linger in **In Progress** for $> 5$ days without commit updates.
  - Closed tasks have corresponding merged PRs.
  - Blocked tasks have documented resolution paths.
- **Module Autonomy:** Each engineer owns the creation and updating of cards for their track, ensuring accurate representation of their implementation progression.
