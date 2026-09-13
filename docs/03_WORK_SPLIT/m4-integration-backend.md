# M4 — Integration / Backend / System Engineer (Vaibhav): Scope

**Role:** Vaibhav — M4: Integration / Backend / System Engineer
**Parent:** [module-interface-contract.md](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md), [database-schema.md](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/database-schema.md), [backend-api-spec.md](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/backend-api-spec.md), [evidence-alerting-spec.md](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/evidence-alerting-spec.md), [team-responsibility.md](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/03_WORK_SPLIT/team-responsibility.md)

---

## 1. Objective

Architect the core backend services, database persistence, evidence compilation, inter-module pipeline runner, and system coordination. Ensure M1, M2, and M3 converge into a unified, crash-resilient application.

---

## 2. Ownership

M4 (Vaibhav) owns end-to-end:
- Backend application (FastAPI: REST, dependency injection, CORS).
- Database schema, migrations, indexing, sessions (SQLAlchemy ORM — SQLite WAL / PostgreSQL ready).
- Real-time alert broadcast (FastAPI WebSockets at `/ws/alerts`).
- Evidence Compilation Subsystem (keyframe rendering + async H.264 transcoding via FFmpeg with `-movflags +faststart` and HTTP 206 streaming).
- Authentication and RBAC (OAuth2 password flow, JWT, bcrypt).
- Master pipeline runner (`pipeline_runner.py`).
- End-to-end integration tests and Git repo/PR workflows.

---

## 3. Core Responsibilities

### 3.1 Backend & API
- FastAPI with clean route separation (`/auth`, `/cameras`, `/violations`, `/rules`, `/evidence`, `/statistics`).
- Pydantic v2 request/response validation per [backend-api-spec.md](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/backend-api-spec.md).
- Static media with **HTTP 206 Partial Content** for HTML5 video scrubbing.

### 3.2 Database
- SQLAlchemy 2.0 ORM for 6 entities: `users`, `cameras`, `rule_configurations`, `violations`, `evidence`, `review_audit_logs`.
- SQLite pragmas: `PRAGMA journal_mode=WAL;`, `PRAGMA busy_timeout=15000;`.
- 100% PostgreSQL compatibility via `DATABASE_URL` env var.

### 3.3 Evidence Compilation (Two-Phase Lifecycle)
- **Phase 1 ($t=0$s):** Extract trigger frame from buffer → render bounding boxes via OpenCV → save `KEY_<id>.jpg` → insert DB record → broadcast `NEW_INCIDENT` via WebSocket.
- **Phase 2 ($t=+5$s):** Buffer 3s pre + 5s post (8s total) → spawn background FFmpeg transcoding → save `CLIP_<id>.mp4` → update `clip_status='READY'` → broadcast `CLIP_READY`.

### 3.4 Pipeline Runner & System Testing
- `pipeline_runner.py` wiring video decode → M1 detection → M2 tracking/rules → frame buffer → DB persistence.
- `pytest` + FastAPI `TestClient` integration tests: mock feeds → DB records → WebSocket alerts.

### 3.5 Repository Coordination
- Git branching (`main`, `develop`, `feature/*`), PR reviews, merge conflicts, contract compliance.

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
│ 3. WebSocket broadcasts (NEW_INCIDENT, CLIP_READY)          │
│ 4. JSON REST API responses (Contract 7) to M3               │
│ 5. Master pipeline executable (pipeline_runner.py)          │
└─────────────────────────────────────────────────────────────┘
```

---

## 5. Boundaries

### Anti-Overload Protection
> [!IMPORTANT]
> M4 integrates subsystems — it does NOT implement another member's module because integration is complex or a deadline approaches.
>
> If a subsystem is incomplete, M4 provides **mock stubs, adapter interfaces, and diagnostic logs** to isolate the boundary. Ownership does NOT transfer unless an explicit, unanimous team decision is documented.

### Does NOT Own
- Datasets, YOLO training (M1)
- Tracking heuristics, polygon math, rule state machines (M2)
- React UI components, CSS, canvas tools (M3)
- M4 is **NOT** a manager over M1, M2, or M3.

---

## 6. Technologies

- **Backend:** Python 3.10+, FastAPI, Uvicorn, Starlette, Pydantic v2
- **Database:** SQLAlchemy 2.0+, SQLite (WAL) / PostgreSQL, Alembic
- **Media:** FFmpeg (`imageio-ffmpeg`), OpenCV (`cv2.imwrite`)
- **Security:** `python-jose` (JWT), `passlib[bcrypt]`
- **Testing:** `pytest`, `httpx` (TestClient), Git/GitHub

---

## 7. Interfaces

### With M1 (Detection)
- Consumes model weights (`best.pt`) and metadata (`model_metadata.json`).
- Imports `detect_frame()` into pipeline runner.
- Validates Contract 1 output before passing to M2.

### With M2 (Tracking / Rules)
- Consumes **Contract 5** via thread-safe `asyncio.Queue` (or local HTTP endpoint).
- Provides rolling frame buffer slices for evidence compilation.
- Provides **Contract 8** (Rule Configuration from DB for dynamic zone loading).

### With M3 (Frontend)
- Provides **Contract 7**: Swagger docs at `/docs`, WebSocket at `/ws/alerts`, authenticated video streaming with byte-range support, camera snapshots for zone editor.
- Consumes admin triage (`PATCH /violations/{id}/review`) and zone definitions (`POST /rules/zones`).

---

## 8. Testing

- **API Integration:** All REST endpoints (auth, filtering, review) via `TestClient`.
- **Transcoding:** Generated `.mp4` clips are valid H.264 with pre/post-roll and FastStart.
- **DB Concurrency:** Concurrent writes and reads with zero SQLite lock timeouts.
- **E2E Walking Skeleton:** `pipeline_runner.py` on sample video → violation triggered → saved to DB → received over WebSocket.

---

## 9. Documentation Ownership

M4 authors and maintains:
- [database-schema.md](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/database-schema.md)
- [backend-api-spec.md](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/backend-api-spec.md)
- [evidence-alerting-spec.md](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/evidence-alerting-spec.md)
- Backend setup runbooks (`requirements.txt`, `.env`, DB initialization).
- Git contribution guides and PR templates.

---

## 10. Success Criteria

1. FastAPI serves all REST endpoints and WebSockets with zero crashes.
2. SQLite WAL mode handles concurrent writes and audit logging without lock contention.
3. Evidence Subsystem generates annotated JPEGs and H.264 clips that scrub smoothly in browsers.
4. `pipeline_runner.py` connects M1, M2, M4 into an integrated "walking skeleton" processing loop.
5. Repo workflow and integration tests allow M1, M2, M3 to merge features safely.

---

## 11. Risks

| Risk | Cause | Mitigation |
|---|---|---|
| SQLite locked contention | Pipeline writes violations while dashboard reads | `PRAGMA journal_mode=WAL;` + 15s busy timeout; scoped sessions |
| FFmpeg transcoding stalls | CPU contention slows the vision loop | Async subprocesses (`asyncio.to_thread` / thread pools) |
| Video scrubbing fails | Missing byte-range support | Custom chunked streaming with `Range: bytes=start-end` headers |
