# M4 — Integration / Backend / System Implementation Track

## Track Lead
**Vaibhav — M4 (Integration / Backend / System Engineer)**

## Mission & Boundaries
M4 owns the core backend services, database persistence, evidence compilation, inter-module pipeline runner, and system coordination. Ensures M1, M2, and M3 converge into a unified application.

M4 does **not** own ML training, tracking heuristics, rule logic, or React UI components. M4 integrates subsystems — it does not replace them.

## Phase Index

| # | Phase | Focus | Status |
|---|---|---|---|
| 01 | [Repository & System Setup](./phase-01-repository-and-system-setup.md) | Monorepo, Git, pre-commit hooks | Planned |
| 02 | [Backend Foundation](./phase-02-backend-application-foundation.md) | FastAPI skeleton, CORS, ASGI | Planned |
| 03 | [Database Implementation](./phase-03-database-implementation.md) | SQLAlchemy ORM, SQLite WAL, migrations | Planned |
| 04 | [API Layer & Data Access](./phase-04-api-layer-and-data-access.md) | CRUD repos, Pydantic schemas, pagination | Planned |
| 05 | [Authentication & RBAC](./phase-05-authentication-and-rbac.md) | JWT, bcrypt, role guards | Planned |
| 06 | [Camera Configuration](./phase-06-camera-configuration-and-management.md) | Camera endpoints, snapshots | Planned |
| 07 | [Video Ingestion & Pipeline](./phase-07-video-ingestion-and-pipeline-orchestration.md) | Video reader, frame generator, FPS throttle | Planned |
| 08 | [Violation Event Integration](./phase-08-violation-event-integration.md) | Contract 5 ingestion, cooldown, WebSocket | Planned |
| 09 | [Evidence Storage & Retrieval](./phase-09-evidence-storage-and-retrieval.md) | JPEG keyframe, H.264 clip, HTTP 206 | Planned |
| 10 | [Rule Configuration Backend](./phase-10-rule-configuration-backend.md) | Rule APIs, polygon validation | Planned |
| 11 | [Statistics & Dashboard APIs](./phase-11-statistics-and-dashboard-apis.md) | KPI aggregation endpoints | Planned |
| 12 | [M1/M2 Backend Integration](./phase-12-m1-m2-backend-integration.md) | Ingestion adapter, M2→M4 queue | Planned |
| 13 | [M3 Frontend Integration](./phase-13-m3-frontend-integration.md) | Live REST/WS serving to M3 | Planned |
| 14 | [E2E Pipeline Integration](./phase-14-end-to-end-pipeline-integration.md) | `pipeline_runner.py` assembly | Planned |
| 15 | [System Testing & Regression](./phase-15-system-testing-and-regression.md) | Pytest suite, 60-min soak test | Planned |
| 16 | [Deployment & Demo Setup](./phase-16-deployment-and-demo-setup.md) | Docker compose, DB seeding, health checks | Planned |
| 17 | [M4 Final Handoff](./phase-17-m4-final-handoff.md) | API docs, runbooks, packaging | Planned |

---

## Key Integration Points

### From M2 (Tracking/Rules)
- Consumes `PotentialViolationPayload` (Contract 5) via thread-safe queue.
- Provides `RuleEngineConfig` for dynamic zone loading.

### From M1 (Detection)
- Imports `detect_frame()` into pipeline runner.
- Loads `best.pt` + `model_metadata.json`.

### To M3 (Frontend)
- Serves REST APIs (Contract 7), WebSocket `/ws/alerts`, authenticated media streaming.

---

## Synchronization
See [Master Timeline](../00-master-timeline.md) for global checkpoints and cross-track dependencies.
