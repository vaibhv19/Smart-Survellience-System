# M4 — Integration / Backend / System Engineer (Vaibhav): Responsibility & Scope Specification

**Project Title:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Document ID:** `M4_INTEGRATION_BACKEND.md`  
**Status:** Authoritative Work Specification  
**Version:** 1.0.0  
**Designated Role:** Vaibhav — M4: Integration / Backend / System Engineer  
**Parent Context References:** [Project Context (`PROJECT_CONTEXT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/PROJECT_CONTEXT.md), [Product Requirements Document (`PRD.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/01_PROJECT_PLANNING/PRD.md), [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md), [Database Schema Specification (`DATABASE_SCHEMA.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/DATABASE_SCHEMA.md), [Backend API Specification (`BACKEND_API_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md), [Evidence & Alerting Specification (`EVIDENCE_ALERTING_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/EVIDENCE_ALERTING_SPEC.md), [Team Responsibilities (`TEAM_RESPONSIBILITY.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/03_WORK_SPLIT/TEAM_RESPONSIBILITY.md)  

---

## 1. Role Objective

The primary objective of the **Integration / Backend / System Engineer (Vaibhav — M4)** is to architect the core backend application services, implement relational database persistence, orchestrate automated evidence video compilation, manage real-time alert dispatch, build the master integration runner connecting all subsystems, and coordinate repository version control and integration testing.

---

## 2. Primary Ownership

M4 (Vaibhav) holds complete, end-to-end technical ownership over:
- Backend application architecture using **FastAPI** (REST APIs, dependency injection, CORS middleware).
- Relational database schema design, migrations, indexing, and session management using **SQLAlchemy ORM** (SQLite with WAL mode / PostgreSQL ready).
- Real-time alert broadcast hub using **FastAPI WebSockets** (`ws://<host>:<port>/ws/alerts`).
- The automated **Evidence Compilation Subsystem** (keyframe rendering and asynchronous H.264 video clip transcoding via FFmpeg with `-movflags +faststart` and HTTP 206 range streaming).
- Authentication and Role-Based Access Control (RBAC) using OAuth2 password flow, JWT tokens, and `bcrypt` password hashing.
- The master pipeline integration runner (`pipeline_runner.py`) wiring video ingestion, detection, tracking, rules, and backend persistence.
- End-to-end automated integration testing harnesses and Git repository/PR review workflows.

---

## 3. Core Technical Responsibilities

### 3.1 Backend Application & API Implementation
- Build and maintain the modular FastAPI application with clean route separation (`/auth`, `/cameras`, `/violations`, `/rules`, `/evidence`, `/statistics`).
- Implement Pydantic v2 request/response validation schemas strictly enforcing the OpenAPI specifications in [Backend API Specification (`BACKEND_API_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md).
- Serve static media artifacts with full support for **HTTP 206 Partial Content (Byte Range Requests)** so that M3’s HTML5 video player can scrub without stalling.

### 3.2 Relational Database Persistence & Migrations
- Implement declarative SQLAlchemy 2.0 ORM models for all 6 system entities: `users`, `cameras`, `rule_configurations`, `violations`, `evidence`, and `review_audit_logs`.
- Configure SQLite connection pragmas (`PRAGMA journal_mode=WAL;`, `PRAGMA busy_timeout=15000;`) to prevent database write-lock collisions during concurrent ingestion and dashboard querying.
- Ensure 100% schema compatibility with PostgreSQL via environment variable connection strings (`DATABASE_URL`).

### 3.3 Evidence Compilation & Two-Phase Buffering Lifecycle
- Orchestrate the asynchronous Two-Phase Evidence Lifecycle:
  - *Phase 1 ($t=0\text{s}$):* Immediately extract trigger frame from pipeline buffer, render clean bounding boxes and track labels using OpenCV, save `KEY_<violation_id>.jpg`, insert DB record, and broadcast `NEW_INCIDENT` via WebSocket.
  - *Phase 2 ($t=+5\text{s}$):* When post-roll frames are buffered ($3\text{s}$ pre $+ 5\text{s}$ post = $8\text{s}$ total), spawn a non-blocking background task to transcode raw frames into web-compatible H.264 `CLIP_<violation_id>.mp4` via `imageio-ffmpeg`, update database to `clip_status='READY'`, and broadcast `CLIP_READY` via WebSocket.

### 3.4 Master Integration Runner & System Testing
- Build the master pipeline runner (`pipeline_runner.py`) that wires video decoding, M1 detection inference, M2 tracking/rules, rolling frame buffer slicing, and database event persistence into a cohesive execution loop.
- Build integration test suites using `pytest` and FastAPI `TestClient` verifying data flow from synthetic mock feeds to database records and WebSocket alerts.

### 3.5 Repository & PR Coordination
- Maintain Git branching hygiene (`main`, `develop`, `feature/*`), review cross-module Pull Requests, and ensure interface contracts are respected prior to merging.

---

## 4. Inputs & Outputs

```
┌─────────────────────────────────────────────────────────────┐
│                       INPUTS TO M4                          │
├─────────────────────────────────────────────────────────────┤
│ 1. PotentialViolationPayload events (Contract 5) from M2    │
│ 2. Raw video frame buffer slices from pipeline runner       │
│ 3. Client REST requests and WebSocket connections from M3   │
│ 4. Trained YOLO model weights & metadata from M1            │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
        [ Module 4: Integration, Backend & System ]
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                      OUTPUTS FROM M4                        │
├─────────────────────────────────────────────────────────────┤
│ 1. Persisted SQLite / PostgreSQL database records           │
│ 2. Encoded H.264 video clips and annotated JPEG keyframes   │
│ 3. WebSocket alert push broadcasts (NEW_INCIDENT, CLIP_READY)│
│ 4. JSON REST API responses (Contract 7) to M3               │
│ 5. Master pipeline executable (pipeline_runner.py)          │
└─────────────────────────────────────────────────────────────┘
```

---

## 5. Module Boundaries & Anti-Overload Safeguards

### 5.1 The Integration Boundary: Integration is Not Everyone Else's Work
> [!IMPORTANT]
> **Anti-Overload Protection:** M4 is responsible for *integrating* subsystems, **NOT** for implementing another member's core module simply because integration is difficult or an academic deadline approaches.
>
> If a member's subsystem is incomplete:
> - M4 provides **mock stubs, adapter interfaces, and diagnostic logs** to isolate the boundary.
> - M4 coordinates testing against synthetic fixtures.
> - **Ownership does NOT transfer:** Authorship, debugging, and delivery of M1's model, M2's rule algorithms, or M3's UI components remain strictly with the assigned engineer unless an explicit, unanimous team decision is documented.

### 5.2 Explicit Non-Responsibilities
- M4 does **NOT** collect datasets or train/fine-tune YOLO neural network models (owned by M1).
- M4 does **NOT** write tracking heuristics, polygon intersection math, or rule state machines (owned by M2).
- M4 does **NOT** build React UI components, CSS layouts, or canvas drawing tools (owned by M3).
- M4 is **NOT** a formal manager or hierarchical authority over M1, M2, or M3.

---

## 6. Technologies & Tools

- **Backend Runtime:** Python 3.10+, FastAPI, Uvicorn, Starlette, Pydantic v2.
- **Database & ORM:** SQLAlchemy 2.0+, SQLite (WAL mode) / PostgreSQL, Alembic.
- **Media & Encoding:** FFmpeg (`imageio-ffmpeg`), OpenCV (`cv2.imwrite`).
- **Security & Auth:** `python-jose` (JWT), `passlib[bcrypt]`.
- **Testing & Tooling:** `pytest`, `httpx` (TestClient), Git / GitHub.

---

## 7. Interfaces With Other Team Members

### 7.1 Interface with M1 (AI / Detection)
- **Consumes:** Model weights (`best.pt`) and metadata (`model_metadata.json`).
- **Pipeline Wiring:** Imports M1's `detect_frame()` function into the master pipeline runner.
- **Testing Support:** Validates that M1's output conforms strictly to Contract 1 before passing to M2.

### 7.2 Interface with M2 (Tracking / Behavior / Rule Engine)
- **Consumes:** **Contract 5 (Potential Violation Event Contract)** via thread-safe `asyncio.Queue` (or local HTTP ingestion endpoint).
- **Provides:** Rolling frame buffer slices matching M2's trigger timestamp for evidence compilation.
- **Provides:** **Contract 8 (Rule Configuration)** queried from the database so M2 can dynamically load active zones.

### 7.3 Interface with M3 (Frontend / Dashboard)
- **Provides:** **Contract 7 (Backend API $\leftrightarrow$ Frontend Contract)**.
  - Interactive Swagger/OpenAPI documentation (`http://localhost:8000/docs`).
  - WebSocket alert broadcast channel (`/ws/alerts`).
  - Authenticated video streaming with byte-range scrubbing support (`/api/v1/evidence/clips/{filename}`).
  - Frozen camera snapshots for canvas zone editor (`/api/v1/cameras/{id}/snapshot`).
- **Consumes:**
  - Administrative triage submissions (`PATCH /api/v1/violations/{id}/review`).
  - Zone polygon coordinate definitions (`POST /api/v1/rules/zones`).

---

## 8. Testing & Validation Responsibility

- **API Integration Tests:** Automated `pytest` suite testing all REST endpoints (authentication, incident filtering, review patching) using FastAPI `TestClient`.
- **Video Transcoding Tests:** Automated test asserting that generated `.mp4` clips are valid H.264 video streams containing both pre-roll and post-roll durations with FastStart enabled.
- **Database Concurrency Tests:** Verify that writing violation records and slicing media concurrently with multiple active read queries causes zero SQLite write-lock timeouts.
- **End-to-End Walking Skeleton Test:** Test running `pipeline_runner.py` on a sample video clip, verifying that a potential violation is triggered, saved to SQLite, and received over WebSockets.

---

## 9. Documentation Responsibility

M4 is solely responsible for authoring and maintaining:
- [Database Schema Specification (`DATABASE_SCHEMA.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/DATABASE_SCHEMA.md).
- [Backend API Specification (`BACKEND_API_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md).
- [Evidence & Alerting Specification (`EVIDENCE_ALERTING_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/EVIDENCE_ALERTING_SPEC.md).
- Master backend setup and installation runbooks (`requirements.txt`, environment `.env` configuration, database initialization scripts).
- Git repository contribution guides and PR templates.

---

## 10. Success Criteria (Definition of Done for M4)

The M4 module is considered successful when:
1. The FastAPI backend serves all REST endpoints and WebSockets with zero crashes.
2. The SQLite database operates cleanly in WAL mode, handling concurrent writes and audit logging without lock contention.
3. The Evidence Subsystem automatically generates annotated JPEG keyframes and web-compatible H.264 video clips that scrub smoothly in HTML5 browser players.
4. The master pipeline runner (`pipeline_runner.py`) connects M1, M2, and M4 into an integrated processing loop executing the end-to-end "walking skeleton".
5. The repository branching workflow and integration test harnesses allow M1, M2, and M3 to merge features safely.

---

## 11. Risks & Failure Modes

| Potential Failure Mode | Root Cause | Mitigation Strategy |
|---|---|---|
| **SQLite Locked Contention** | Video ingestion worker writes violation events while dashboard queries incidents simultaneously. | Enforce `PRAGMA journal_mode=WAL;` and 15s busy timeout; manage scoped database sessions per request/task. |
| **FFmpeg Transcoding Stalls** | High CPU utilization during heavy video transcoding slows down the vision loop. | Spawn FFmpeg subprocesses asynchronously in dedicated background threads (`asyncio.to_thread` / thread pools). |
| **Video Playback Scrubbing Fails** | Missing byte-range support in HTTP streaming causes browser player to freeze when seeking. | Implement custom chunked streaming response in FastAPI handling `Range: bytes=start-end` headers explicitly. |
