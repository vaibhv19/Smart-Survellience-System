# Cross-Track Implementation Reconciliation Record

**Project:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions
**Integration Lead:** Vaibhav — M4: Integration / Backend / System Engineer

---

## 1. Purpose

This document confirms cross-track alignment across all four implementation tracks:
- **M1:** AI / Detection (9 Phases)
- **M2:** Tracking / Rules (14 Phases)
- **M3:** Frontend / Dashboard (16 Phases)
- **M4:** Integration / Backend — Vaibhav (17 Phases)

It ensures:
1. All subsystems can be developed concurrently from Day 1 using typed contracts and mocks.
2. Inter-module contracts have zero mismatches.
3. The **First Vertical Slice (Restricted-Area Entry)** is clearly defined and unblocked.
4. Four-member ownership is preserved with no duplicated responsibilities.
5. Terminology, DB fields, API schemas, and violation lifecycles are synchronized.

---

## 2. Authoritative Source Documents

**Core Context:** [project-context.md](../../project-context.md), [prd.md](../../01_PROJECT_PLANNING/prd.md), [tech-stack.md](../../01_PROJECT_PLANNING/tech-stack.md), [system-architecture.md](../../01_PROJECT_PLANNING/system-architecture.md)

**Technical Specs:** [module-interface-contract.md](../../02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md), [database-schema.md](../../02_TECHNICAL_SPECIFICATIONS/database-schema.md), [backend-api-spec.md](../../02_TECHNICAL_SPECIFICATIONS/backend-api-spec.md), [ai-tracking-rules-spec.md](../../02_TECHNICAL_SPECIFICATIONS/ai-tracking-rules-spec.md), [frontend-spec.md](../../02_TECHNICAL_SPECIFICATIONS/frontend-spec.md), [evidence-alerting-spec.md](../../02_TECHNICAL_SPECIFICATIONS/evidence-alerting-spec.md), [dataset-and-data-plan.md](../../02_TECHNICAL_SPECIFICATIONS/dataset-and-data-plan.md)

**Work Split:** [team-responsibility.md](../../03_WORK_SPLIT/team-responsibility.md) + individual M1–M4 documents.

---

## 3. Module Responsibilities Baseline

| Track | Primary Responsibilities | Does NOT Own |
|---|---|---|
| **M1** | Frame decoding, letterbox ($640\times640$), YOLO inference, baseline & custom training (`person`, `helmet`, `motorcycle`, `vehicle`, `smoking_cue`), Contract 1 output | Tracking, spatial geometry, dwell timing, rules, backend, frontend |
| **M2** | Detection ingestion, ByteTrack (Kalman + bipartite matching), trajectory buffer ($K=90$), spatial association (IoU), PIP math, line crossing, dwell time, Contract 5 generation for 4 core rules | Model training, camera loops, DB writes, video transcoding, WebSockets, UI |
| **M3** | React 18 SPA, design system, role-aware nav, dashboard KPIs, camera grid, violation history, evidence viewer with scrubbing, review workflow, canvas zone editor | Rule computation, JWT issuance, raw video writes, bypassing M4 APIs |
| **M4** | FastAPI, SQLAlchemy ORM + SQLite/PostgreSQL, REST/WS endpoints, JWT/RBAC, pipeline runner, Contract 5 validation + 30s cooldown, evidence clipping (JPEG + 8s H.264 clip via FFmpeg), HTTP 206 streaming, integration tests, Docker | ML algorithms, tracking/rule logic, React components. Coordinates ≠ replaces |

---

## 4. Cross-Track Dependency Map

```mermaid
flowchart TD
    subgraph Perception_Stage["Perception (M1)"]
        M1["M1: YOLOv8 Detector"]
    end

    subgraph Tracking_Rules_Stage["Temporal & Rules (M2)"]
        M2_Adapter["M2: Input Adapter"]
        M2_Tracker["M2: ByteTrack"]
        M2_Engine["M2: Rule Engine"]
    end

    subgraph Backend_Systems_Stage["Persistence & Orchestration (M4)"]
        M4_Orchestrator["M4: Pipeline Runner"]
        M4_Ingestion["M4: Event Ingestion & Dedup"]
        M4_Evidence["M4: FFmpeg Worker"]
        M4_API["M4: REST & WebSocket"]
    end

    subgraph Presentation_Stage["Human Review (M3)"]
        M3_Dashboard["M3: Alert Feed & Dashboard"]
        M3_Player["M3: Evidence Viewer"]
        M3_Review["M3: Review Modal"]
        M3_ZoneEditor["M3: Canvas Zone Editor"]
    end

    M1 -->|"Contract 1: DetectionBatch"| M2_Adapter
    M2_Adapter --> M2_Tracker
    M2_Tracker --> M2_Engine
    M2_Engine -->|"Contract 5: ViolationEvent"| M4_Ingestion
    M4_Ingestion --> M4_Evidence
    M4_Ingestion --> M4_API
    M4_Evidence --> M4_API
    M4_API -->|"Contract 6 & 7: REST & WS"| M3_Dashboard
    M4_API -->|"HTTP 206 Media"| M3_Player
    M3_Review -->|"Contract 8: Review Action"| M4_API
    M3_ZoneEditor -->|"Zone Coords [0.0, 1.0]"| M4_API
    M4_API -->|"Dynamic Rule Config"| M2_Engine
    M4_Orchestrator -.->|"Ingests Frames"| M1
```

### Dependency Ledger

| Upstream | Downstream | Contract | When Available | Decoupled Fallback |
|---|---|---|---|---|
| M1 Phase 07 | M2 Phase 01 | Contract 1 | W2 (pretrained) / W6 (custom) | `mock_detection_generator()` |
| M2 Phase 05–06 | M4 Phase 08 | Contract 5 | W3 / W5 | `generate_mock_violation()` |
| M4 Phase 04, 08, 09 | M3 Phase 06–07 | Contract 6 & 7 | W4 / W8 | `mockApi.ts` |
| M3 Phase 08 | M4 Phase 04 | Contract 8 | W4–5 | Swagger UI / Postman |
| M3 Phase 10 | M4 Phase 10 | Zone Config | W7 | Direct DB seeding |
| M4 Phase 10 | M2 Phase 12 | Dynamic Rule Config | W7 | Static `rules_config.json` |
| M1 Phase 05 | M4 Phase 14 | Model Weights | W7 | Standard `yolov8n.pt` |

---

## 5. Contract Verification Summaries

### Contract 1: M1 → M2 (`DetectionBatch`)
- Contains: `schema_version` (str), `camera_id` (str), `frame_index` (int), `pts_timestamp_ms` (float), `native_resolution` (`{width, height}`), `detections` list of `{detection_id, class_name, confidence, bbox_normalized}` (`[x1, y1, x2, y2]` normalized to $[0.0, 1.0]$).
- **Purity:** No PyTorch tensors or CUDA buffers cross the boundary — NumPy arrays and Pydantic primitives only.
- **Empty frames:** Emit empty `DetectionBatch` ($N=0$), never `None`.

### Contract 5: M2 → M4 (`PotentialViolationEvent`)
- Contains: `violation_id` (UUIDv4), `camera_id`, `rule_id`, `rule_type` (enum: `SMOKING`, `HELMET_VIOLATION`, `RESTRICTED_AREA`, `NO_PARKING`), `severity` (LOW/MEDIUM/HIGH), `review_status` (always `"PENDING_REVIEW"`), `primary_track_id`, `trigger_frame_index`, `trigger_pts_ms`, `confidence_score`, `spatial_context`, `behavior_metadata`.
- **Deduplication:** M4 enforces 30s cooldown per `(camera_id, rule_type, primary_track_id)` tuple.

### Contract 7: M4 → M3 (REST, WS, Media)

| M3 View | M4 Endpoint | Method | Response |
|---|---|---|---|
| Auth | `/api/v1/auth/login` | POST | `{access_token, user: {id, username, role}}` |
| Profile | `/api/v1/auth/me` | GET | User with role |
| Camera Grid | `/api/v1/cameras` | GET | Camera array with status |
| Snapshot | `/api/v1/cameras/{id}/snapshot` | GET | JPEG bytes |
| Dashboard KPIs | `/api/v1/statistics/overview` | GET | Counts + breakdowns |
| Live Alerts | `/ws/alerts` | WS | `NEW_INCIDENT`, `CLIP_READY` |
| History | `/api/v1/violations` | GET | Paginated, filterable list |
| Details | `/api/v1/violations/{id}` | GET | Full record + evidence URLs |
| Keyframe | `/api/v1/evidence/keyframes/{file}` | GET | JPEG image |
| Video Clip | `/api/v1/evidence/clips/{file}` | GET | H.264 MP4, HTTP 206 |
| Review | `/api/v1/violations/{id}/review` | PATCH | Updated record |
| Zone Save | `/api/v1/rules/zones` | POST | Saved configuration |

---

## 6. Vertical Slice 1 Validation (Milestone 1)

```
Recorded MP4 ('corridor_test_01.mp4')
       │
       ▼ [M1: Phase 03/04/07]
Decodes frame, YOLOv8 person detection, normalized DetectionBatch
       │
       ▼ [M2: Phase 01/02/05/06]
ByteTrack tracks person; PIP checks polygon; dwell reaches 2.0s;
emits PotentialViolationEvent (PENDING_REVIEW)
       │
       ▼ [M4: Phase 03/08/09/12/13]
Validates Contract 5; 30s cooldown; commits to SQLite; extracts keyframe;
FFmpeg 8s clip; WebSocket alert
       │
       ▼ [M3: Phase 04/06/07/08]
Dashboard alert appears; proctor opens incident; video scrubs smoothly;
proctor selects CONFIRMED with notes; audit log created
```

**Scope:** Smoking, Helmet, and No-Parking rules are **NOT** prerequisites for Milestone 1. Vertical Slice 1 proves the full pipeline using a single rule on recorded footage.

---

## 7. Unified Incident Lifecycle (12 Steps)

```
Step 01: Frame Ingestion & Decoding (M4 Orchestrator / M1)
Step 02: Object Detection (M1 YOLODetector)
Step 03: Detection Serialization (M1 → Contract 1)
Step 04: Multi-Object Tracking (M2 ByteTracker)
Step 05: Rule Condition Evaluation (M2 RuleEngine: PIP & Dwell)
Step 06: Potential Violation Generation (M2 → Contract 5, PENDING_REVIEW)
Step 07: Event Ingestion & Cooldown (M4: 30s Window Check)
Step 08: DB Persistence (M4: Commit to 'violations' table)
Step 09: Evidence Generation (M4: JPEG Keyframe + 8s MP4 Clip)
Step 10: Real-Time Alert (M4 WebSocket → M3 Banner)
Step 11: Proctor Adjudication (M3: CONFIRMED / DISMISSED)
Step 12: Audit & Analytics Update (M4 DB + M3 Charts)
```

**Cardinal Rule:** AI generates alerts — it **never** makes final decisions. Events are "Potential Violations" until human review.

---

## 8. Entity Consistency Across Subsystems

| Entity / Field | Database | Backend API | Frontend | Standard |
|---|---|---|---|---|
| Rule Type | `VARCHAR(50)` | `str` | `RuleType` | `rule_type` (never `violation_type`) |
| Review Status | `VARCHAR(20)` | `str` | `Status` | `PENDING_REVIEW`, `CONFIRMED`, `DISMISSED` |
| Severity | `VARCHAR(10)` | `str` | `Severity` | `LOW`, `MEDIUM`, `HIGH` |
| Confidence | `REAL` | `float` | `number` | `confidence_score` (violations), `confidence` (detections) |
| Evidence Paths | `keyframe_path`, `clip_path` | `keyframe_url`, `clip_url` | `keyframe_url`, `clip_url` | DB stores relative paths; API returns resolvable URLs |
| Roles | `VARCHAR(20)` | `str` | `Role` | `ADMIN`, `OPERATOR` |
| Zone Coords | `TEXT` (JSON) | `list` | `[x,y][]` | Normalized floats in [0.0, 1.0] |

---

## 9. Parallel Work (Weeks 1–3)

```
├── M1: Campus video curation & YOLOv8 baseline evaluation
├── M2: ByteTrack implementation & PIP math using mock detections
├── M3: React 18 AppShell, dark mode, all 8 views using mockApi.ts
└── M4: FastAPI foundation, SQLAlchemy DB, password hashing, evidence worker
```

---

## 10. Critical Path

$$\text{Setup (W1)} \to \text{Mocks (W1)} \to \text{ByteTrack + Zones (W2–3)} \to \text{Backend DB (W3)} \to \text{Slice 1 (W4–5)} \to \text{Rules (W6–8)} \to \text{Convergence (W9)} \to \text{Testing (W10)} \to \text{Defense (W12)}$$

**Bottlenecks:** Contract Freeze (W1), M1→M2 Handoff (W3), M4 Transcoding (W4), Milestone 1 Validation (W5).
**Buffered:** Custom training (W6–8), frontend polish, remaining rules.

---

## 11. Cross-Track Risks

1. **M1 dataset delay** → Milestone 1 uses pretrained COCO `person`; tracking and backend unblocked.
2. **M2 identity switches** → Spatial dwell with voting filters, resilient to track ID changes.
3. **M4 transcoding latency** → Two-phase: JPEG instant (≤200ms); clip async with `ultrafast` preset.
4. **Live RTSP unavailability** → Recorded MP4 is primary; RTSP is optional demo capability.
5. **Frontend-backend drift** → Both derive types from Pydantic schemas; automated fixture tests.

---

## 12. Corrections Made During Reconciliation

1. Aligned `00-master-timeline.md` into 9 stages with cross-references to all 56 phase files.
2. Corrected phase counts: M1=9, M2=14, M3=16, M4=17.
3. Unified terminology: `rule_type` (not `violation_type`), `confidence_score`, `review_status`.
4. Verified non-punitive language: AI detections = "Potential Violations / Requires Review."
5. Formalized two-phase evidence dispatch (keyframe immediate, clip async).
6. Verified all tracks have mock generators for full parallel velocity.

---

## 13. Open Decisions (Non-Blocking)

1. **Optional hourly endpoint:** `GET /statistics/trends` or `violations_by_hour` field — low-priority Week 9 polish.
2. **Model acceleration:** TensorRT/ONNX export if NVIDIA GPU available; PyTorch FP16 is the fallback.
3. **Live RTSP:** Fully specified but recorded MP4 remains primary for viva.

---

## 14. Reconciliation Verdict

**Status: Ready for Project-Wide Audit**

All four tracks are reconciled, mutually consistent, structurally decoupled via verified contracts, and ready for final audit.
