# Definition of Done (DoD) & Quality Standards

**Project Title:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Document ID:** `DEFINITION_OF_DONE.md`  
**Status:** Authoritative Quality & Completion Standard  
**Version:** 2.0.0  
**Target Horizon:** 12-Week Academic Semester Major Project  
**Integration & Quality Lead:** Vaibhav — M4: Integration / Backend / System Engineer  
**Parent Specifications & References:**
- [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](../02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md)
- [System Testing Plan (`TESTING_PLAN.md`)](../05_TESTING_EVALUATION/TESTING_PLAN.md)
- [Git Workflow (`GIT_WORKFLOW.md`)](GIT_WORKFLOW.md)
- [Task Tracking (`TASK_TRACKING.md`)](TASK_TRACKING.md)

---

## 1. Core Principle: "Code Written" vs. "Work Completed"

In multi-component engineering systems, the most common source of integration failure is premature completion declaration. Writing lines of code on a local machine does not mean a task is finished.

```
┌─────────────────────────────────────────────────────────────┐
│ "CODE WRITTEN" (Local Progress)                            │
│ - Logic drafted in local files                             │
│ - Runs only on developer's machine                         │
│ - Untested against negative edge cases                     │
│ - Inter-module contracts unverified                        │
└─────────────────────────────────────────────────────────────┘
                               │
                [ DEFINITION OF DONE APPLIED ]
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ "WORK COMPLETED" (Production Done)                         │
│ - Merged into develop via approved Pull Request            │
│ - Unit and integration tests pass with zero regressions    │
│ - Conforms strictly to frozen interface contracts         │
│ - Downstream consumer verified integration compatibility   │
└─────────────────────────────────────────────────────────────┘
```

A task card on the project board may only transition to **Done** when all criteria in this document are strictly satisfied.

---

## 2. Universal Project-Wide Definition of Done

Regardless of subsystem, **every Pull Request and sprint task** must satisfy this baseline checklist before merging into `develop`:

### 2.1 Implementation & Code Quality
- [ ] Code is fully implemented according to the task description and implementation phase document.
- [ ] Adheres strictly to project style standards: PEP 8 for Python (enforced via `flake8` / `black`); ESLint and Prettier for TypeScript/React.
- [ ] No hardcoded machine-specific absolute paths (e.g. `C:\Users\username\...` or `/home/user/...`). All paths use relative pathing or environment variables.
- [ ] No hardcoded passwords, secret keys, or authentication tokens in code.
- [ ] No prohibited heavy files committed: zero raw videos (`.mp4`), deep learning weights ($> 50\text{ MB}$), virtual environments (`venv/`), or `node_modules/`.

### 2.2 Interface & Contract Integrity
- [ ] All inputs and outputs strictly match the schemas defined in [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](../02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md).
- [ ] All spatial bounding box and polygon coordinates are normalized in the range $[0.0, 1.0]$.
- [ ] Timestamps are formatted as monotonically increasing integers (`pts_timestamp_ms`) or ISO 8601 UTC strings.

### 2.3 Testing & Verification
- [ ] All new logic is accompanied by automated unit test cases.
- [ ] Unit test suite passes locally with zero failures or skipped assertions.
- [ ] Negative control scenarios (empty frames, zero detections, out-of-boundary coordinates, network drops) are handled gracefully without unhandled exceptions.
- [ ] The Minimum Viable Regression Suite passes with zero broken existing features.

### 2.4 Peer Review & Repository Hygiene
- [ ] The author has self-reviewed the entire diff on GitHub before requesting review.
- [ ] Pull Request template is fully populated, including testing evidence (terminal logs or UI screenshots).
- [ ] At least one designated peer reviewer has inspected the code, verified contract compliance, and submitted an official GitHub approval.
- [ ] All review comments and feedback have been resolved.
- [ ] Merged cleanly into `develop` using **Squash and Merge** with zero unresolved merge conflicts.

---

## 3. Subsystem-Specific Definitions of Done

In addition to the universal criteria, each track must satisfy domain-specific quality gates:

### 3.1 M1: AI Perception & Detection Subsystem Tasks
A task in the M1 track is **Done** only when:
- [ ] Detector output encapsulates predictions in validated Pydantic `DetectionBatch` DTOs (Contract 1).
- [ ] Bounding boxes $x_{min}, y_{min}, x_{max}, y_{max}$ are rigorously clamped to $[0.0, 1.0]$.
- [ ] Frames with zero detections emit an empty batch ($N=0$) rather than returning `None` or raising exceptions.
- [ ] Non-target COCO classes are discarded before serialization.
- [ ] For model training phases: Dataset splits follow the leak-free 70/15/15 scene split; validation metrics (mAP@50, mAP@50:95) are evaluated on the held-out test split and recorded in the evaluation ledger.
- [ ] Inference speed meets target thresholds ($\ge 20\text{ FPS}$ on target GPU; $\ge 10\text{ FPS}$ on CPU fallback).

### 3.2 M2: Tracking & Behavioral Rule Engine Tasks
A task in the M2 track is **Done** only when:
- [ ] Trajectory history buffers maintain continuous sliding windows ($K=90$ frames) with zero memory leaks.
- [ ] Kalman filter transitions maintain numerical stability; division by zero or NaN coordinate propagations are explicitly guarded.
- [ ] Point-in-Polygon ray-casting math correctly classifies interior, exterior, edge, and vertex intersections on arbitrary convex and concave polygons.
- [ ] Dwell time accumulators persist across temporary detector dropouts (Kalman coasting up to 15 frames) without resetting prematurely.
- [ ] Emitted violation payloads strictly conform to Contract 5 (`PotentialViolationPayload`) with initial status `PENDING_REVIEW`.
- [ ] Zero raw PyTorch or NumPy tensor objects leak through the interface boundaries (pure Python primitives and Pydantic DTOs only).

### 3.3 M3: Frontend Web Dashboard Application Tasks
A task in the M3 track is **Done** only when:
- [ ] UI components render cleanly across target resolutions ($1920 \times 1080$, $1366 \times 768$, and $1024 \times 768$ tablet).
- [ ] All terminology adheres strictly to ethical, non-punitive guidelines: labeled as *"Potential Violations / Requires Review"*, never automated convictions.
- [ ] The dual-media evidence viewer correctly renders both high-resolution keyframe JPEGs and the 10-second HTML5 MP4 player with frame scrubbing controls.
- [ ] Interactive Canvas Zone Editor correctly converts click coordinates to normalized floats in $[0.0, 1.0]$ and blocks saving invalid polygons ($< 3$ vertices or self-intersecting edges).
- [ ] Role-based UI gating hides administrative controls from unauthorized roles (`Operator` and `Auditor`).
- [ ] Component renders gracefully during loading states (skeleton shimmers), empty queries, and network error states.
- [ ] Tested against typed mock server (`mockApi.ts`) and verified against live FastAPI backend.

### 3.4 M4: Integration, Backend & System Engineering Tasks (Vaibhav)
A task in the M4 track is **Done** only when:
- [ ] FastAPI endpoints conform exactly to [Backend API Specification (`BACKEND_API_SPEC.md`)](../02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md) routes, request models, and response envelopes.
- [ ] Relational schema migrations are managed cleanly via Alembic; all tables enforce foreign keys, non-nullable constraints, and proper indexes.
- [ ] SQLite database is configured with Write-Ahead Logging (`PRAGMA journal_mode=WAL`) and handles concurrent read/write transactions without lock errors.
- [ ] Event deduplication cooldown logic prevents duplicate violation records within a 30-second sliding window for the same `(camera_id, rule_type, track_id)`.
- [ ] Asynchronous evidence clipping worker captures keyframes immediately ($\le 200\text{ms}$) and extracts 10-second H.264 MP4 clips without blocking the main event loop.
- [ ] Static media endpoints support HTTP 206 Partial Content byte-range requests for smooth HTML5 video player seeking.
- [ ] JWT authentication correctly enforces bcrypt password verification and returns HTTP 401/403 on invalid tokens or insufficient permissions.

---

## 4. Cross-Module Integration Definition of Done

When completing a major milestone phase involving inter-module handoffs:

```
[M1: Perception Adapter] ──▶ [M2: Tracking Adapter] ──▶ [M4: System Ingestion] ──▶ [M3: Dashboard UI]
```

A cross-module integration task is **Done** only when:
1. **Live Adapter Connectivity:** The upstream producer and downstream consumer execute end-to-end without mock adapters.
2. **Zero Ingestion Failures:** Ingesting 300 continuous frames yields zero deserialization errors, type mismatches, or unhandled exceptions.
3. **Downstream Sign-Off:** The receiving engineer explicitly tests and signs off on the integration handoff in the Pull Request comments:
   - *Example:* M2 writes: *"Verified M1's `DetectionAdapter` with live campus benchmark video. Bounding boxes are properly normalized and tracking initializes cleanly. Approved."*
4. **Integration Test Suite Passes:** The automated test runner (`test_walking_skeleton.py`) executes successfully on the unified `develop` branch.

---

## 5. Milestone Completion & Release Definition of Done

A strategic semester milestone (e.g. Milestone 1 Core at Week 5, or Milestone 2 Full Rules at Week 8) is declared **Done** only when:
- [ ] All prerequisite track phases are merged into `develop`.
- [ ] The full system passes the 60-minute continuous recorded video soak test with zero memory leaks, thread crashes, or zombie processes.
- [ ] Demonstration benchmark videos are verified and playable in the dashboard evidence viewer.
- [ ] PR from `develop` into `main` is reviewed and merged by Vaibhav.
- [ ] An official Git release tag (e.g. `v0.3-walking-skeleton`) is pushed to GitHub.
- [ ] The Master Timeline status is updated to **Completed**.
