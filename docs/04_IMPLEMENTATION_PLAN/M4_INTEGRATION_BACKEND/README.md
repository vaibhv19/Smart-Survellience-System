# M4 — Integration / Backend / System Engineer: Implementation Plan

**Subsystem:** Module 4 (Integration / Backend / System Engineering — Vaibhav)  
**Assigned Engineer:** Vaibhav — M4: Integration / Backend / System Engineer  
**Parent Specifications:** [Backend API Specification (`BACKEND_API_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md), [Database Schema Specification (`DATABASE_SCHEMA.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/DATABASE_SCHEMA.md), [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md), [Evidence & Alerting Specification (`EVIDENCE_ALERTING_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/EVIDENCE_ALERTING_SPEC.md)  
**Work Scope Definition:** [M4 — Integration & Backend (`M4_INTEGRATION_BACKEND.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/03_WORK_SPLIT/M4_INTEGRATION_BACKEND.md)  
**Master Timeline Reference:** [Master Timeline (`00_MASTER_TIMELINE.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/00_MASTER_TIMELINE.md)

---

## 1. Track Overview & Architecture

The **Module 4 (Integration / Backend / System Engineering)** implementation track defines the complete engineering roadmap for developing the system's foundational backend, database persistence, REST and WebSocket APIs, video pipeline orchestrator, inter-module adapters, and end-to-end integration harness.

### 1.1 Technical Stack & Core Principles
- **Core Technologies:** Python 3.10+, FastAPI (asynchronous ASGI framework), Uvicorn, SQLAlchemy 2.0 (declarative ORM), Alembic (schema migrations), Pydantic v2 (data validation), SQLite (zero-config local dev default) / PostgreSQL (production target), Passlib (bcrypt hashing), python-jose (JWT auth), OpenCV (frame ingestion), FFmpeg (evidence clipping & H.264 transcoding).
- **Inter-Module Integration Role:** M4 acts as the central glue stitching the project together: ingesting video $
ightarrow$ invoking M1 detection $
ightarrow$ channeling to M2 tracking & rules $
ightarrow$ persisting events in database $
ightarrow$ clipping multimedia evidence $
ightarrow$ serving APIs & WebSockets to M3 dashboard.
- **Cardinal Boundary Rule:** M4 owns the presentation and integration layer between modules, but **never** takes over M1's model training, M2's tracking/rule algorithms, or M3's UI component styling.

---

## 2. Phase-by-Phase Roadmap Index

| Phase | Document | Primary Deliverables | Stage | Target Days |
|:---:|---|---|:---:|:---:|
| **01** | [Phase 01 — Repository and System Setup](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M4_INTEGRATION_BACKEND/PHASE_01_REPOSITORY_AND_SYSTEM_SETUP.md) | Backend project scaffolding, environment configuration, dependency management, storage directories | Stage 1 | Days 1–3 |
| **02** | [Phase 02 — Backend Application Foundation](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M4_INTEGRATION_BACKEND/PHASE_02_BACKEND_APPLICATION_FOUNDATION.md) | FastAPI instance, ASGI server, CORS middleware, uniform JSON error handler, health diagnostics | Stage 1 | Days 4–6 |
| **03** | [Phase 03 — Database Implementation](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M4_INTEGRATION_BACKEND/PHASE_03_DATABASE_IMPLEMENTATION.md) | SQLAlchemy 2.0 models (6 tables), Alembic migration harness, composite query indexes, seed script | Stage 2 | Days 7–10 |
| **04** | [Phase 04 — API Layer and Data Access](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M4_INTEGRATION_BACKEND/PHASE_04_API_LAYER_AND_DATA_ACCESS.md) | REST endpoints matching `BACKEND_API_SPEC.md`, Pydantic DTOs, service layer data access isolation | Stage 2 & 3 | Days 11–14 |
| **05** | [Phase 05 — Authentication and RBAC](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M4_INTEGRATION_BACKEND/PHASE_05_AUTHENTICATION_AND_RBAC.md) | Bcrypt hashing, 8-hour JWT Bearer tokens, `/auth/login`, `/auth/me`, RBAC guards (`ADMIN`, `OPERATOR`, `FACULTY`) | Stage 3 | Days 15–18 |
| **06** | [Phase 06 — Camera Configuration and Management](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M4_INTEGRATION_BACKEND/PHASE_06_CAMERA_CONFIGURATION_AND_MANAGEMENT.md) | Camera inventory services, stream URI credential masking, snapshot generator (`/cameras/{id}/snapshot`) | Stage 4 | Days 19–21 |
| **07** | [Phase 07 — Video Ingestion and Pipeline Orchestration](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M4_INTEGRATION_BACKEND/PHASE_07_VIDEO_INGESTION_AND_PIPELINE_ORCHESTRATION.md) | Multi-camera background worker threads, frame rate pacing control, 300-frame circular buffer | Stage 5 | Days 22–25 |
| **08** | [Phase 08 — Violation Event Integration](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M4_INTEGRATION_BACKEND/PHASE_08_VIOLATION_EVENT_INTEGRATION.md) | Contract 5 ingestion, deduplication cooldown filter, database persistence, WebSocket `NEW_INCIDENT` alert | Stage 5 | Days 26–28 |
| **09** | [Phase 09 — Evidence Storage and Retrieval](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M4_INTEGRATION_BACKEND/PHASE_09_EVIDENCE_STORAGE_AND_RETRIEVAL.md) | FFmpeg video clip clipper ($5	ext{s}$ pre $+ 	ext{duration} + 5	ext{s}$ post), keyframes, HTTP 206 streaming, `CLIP_READY` | Stage 6 | Days 29–32 |
| **10** | [Phase 10 — Rule Configuration Backend](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M4_INTEGRATION_BACKEND/PHASE_10_RULE_CONFIGURATION_BACKEND.md) | Rule persistence (`/rules`, `/rules/zones`), polygon vertex normalization validation $[0.0, 1.0]$, hot reload | Stage 6 | Days 33–36 |
| **11** | [Phase 11 — Statistics and Dashboard APIs](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M4_INTEGRATION_BACKEND/PHASE_11_STATISTICS_AND_DASHBOARD_APIS.md) | Aggregated KPI endpoint (`GET /statistics/overview`), optimized SQL GROUP BY queries, sub-50ms execution | Stage 7 | Days 37–40 |
| **12** | [Phase 12 — M1 + M2 + Backend Integration](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M4_INTEGRATION_BACKEND/PHASE_12_M1_M2_BACKEND_INTEGRATION.md) | M1 detector adapter (`m1_adapter.py`), M2 tracker adapter (`m2_adapter.py`), synthetic fallback mode | Stage 7 & 8 | Days 41–44 |
| **13** | [Phase 13 — M3 Frontend Integration](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M4_INTEGRATION_BACKEND/PHASE_13_M3_FRONTEND_INTEGRATION.md) | M4 $\leftrightarrow$ M3 end-to-end integration, CORS validation, WebSocket handshake, review triage transaction | Stage 8 | Days 45–47 |
| **14** | [Phase 14 — End-to-End Pipeline Integration](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M4_INTEGRATION_BACKEND/PHASE_14_END_TO_END_PIPELINE_INTEGRATION.md) | **Milestone 1 Complete Vertical Slice**: Recorded Video $
ightarrow$ M1 $
ightarrow$ M2 $
ightarrow$ M4 $
ightarrow$ M3 $
ightarrow$ Human Review | Stage 8 | Days 48–50 |
| **15** | [Phase 15 — System Testing and Regression](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M4_INTEGRATION_BACKEND/PHASE_15_SYSTEM_TESTING_AND_REGRESSION.md) | 10-category automated test suite, 6-rule regression matrix, edge-case fault tolerance, performance telemetry | Stage 9 | Days 51–53 |
| **16** | [Phase 16 — Deployment and Demo Setup](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M4_INTEGRATION_BACKEND/PHASE_16_DEPLOYMENT_AND_DEMO_SETUP.md) | One-click launch (`run_system.bat`), 100% offline demonstration mode, 8-step evaluator presentation guide | Stage 10 | Days 54–55 |
| **17** | [Phase 17 — M4 Final Handoff](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M4_INTEGRATION_BACKEND/PHASE_17_M4_FINAL_HANDOFF.md) | Deliverables package, formal inter-module handoffs, documented limitations, and final system sign-off | Stage 10 | Day 56 |

---

## 3. Major Inter-Module Boundaries & Responsibilities

```
┌─────────────────────────────────────────────────────────────┐
│                 Module 1: AI Detection                       │
│             YOLO Model Inference (Contract 1)               │
└──────────────────────────────┬──────────────────────────────┘
                               │ (DetectionBatch)
                               ▼
┌─────────────────────────────────────────────────────────────┐
│             Module 2: Tracking & Rule Engine                 │
│    ByteTrack Tracking + Behavioral Rules (Contract 3 & 5)   │
└──────────────────────────────┬──────────────────────────────┘
                               │ (PotentialViolationPayload)
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                 Module 4: Integration Backend                │
│  FastAPI + SQLAlchemy + FFmpeg Evidence + WebSockets        │
└──────────────────────────────┬──────────────────────────────┘
                               │ (REST JSON + WebSockets + Byte-Range Media)
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                 Module 3: Frontend Dashboard                 │
│        React SPA Control Room Workspace & Triage UI         │
└─────────────────────────────────────────────────────────────┘
```

### 3.1 Strict Non-Responsibilities (What M4 Does Not Own)
- **NO YOLO Training or Tuning:** M4 does not annotate datasets, train YOLO weights, or evaluate mAP metrics (owned strictly by M1).
- **NO Tracker or Association Algorithms:** M4 does not implement Kalman filters or ByteTrack bipartite matching (owned strictly by M2).
- **NO Rule Logic Execution:** M4 does not compute polygon ray-casting or calculate running speeds (owned strictly by M2).
- **NO Frontend UI Implementation:** M4 does not create React components or write CSS styles (owned strictly by M3).
- **NO Autonomous Disciplinary Decisions:** M4 stores incident telemetry and proctor review actions, never issuing disciplinary penalties autonomously.

---

## 4. Master Timeline Synchronization Checkpoints

- **Checkpoint 1 (Day 6):** Phase 01 & 02 complete $
ightarrow$ FastAPI foundation and health endpoints operational.
- **Checkpoint 2 (Day 14):** Phase 03, 04 & 05 complete $
ightarrow$ Database models, JWT authentication, and core REST endpoints active.
- **Checkpoint 3 (Day 28):** Phase 07 & 08 complete $
ightarrow$ Video ingestion and Contract 5 violation persistence operational.
- **Checkpoint 4 (Day 36):** Phase 09, 10 & 11 complete $
ightarrow$ FFmpeg byte-range video streaming, rule persistence, and statistics APIs active.
- **Checkpoint 5 (Day 50):** Phase 12, 13 & 14 complete $
ightarrow$ **Vertical Slice 1 Complete** (End-to-end integration verified across recorded video, M1, M2, M4, and M3).
- **Checkpoint 6 (Day 56):** Phase 15, 16 & 17 complete $
ightarrow$ Full regression suite passed, one-click offline demo operational, and final handoff signed off.

---

## 5. Verification Command Summary

```bash
# Set up virtual environment and dependencies
python -m venv .venv
source .venv/bin/activate  # Or .venv\Scriptsctivate on Windows
pip install -r requirements.txt

# Apply database migrations and seed data
alembic upgrade head
python scripts/seed_db.py

# Launch FastAPI development server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Launch video pipeline orchestrator
python scripts/run_pipeline.py

# Run complete automated test suite
pytest tests/ -v

# Launch complete system (one-click demo)
./scripts/run_system.sh  # Or scripts
un_system.bat on Windows
```
