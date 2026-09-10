# Cross-Track Implementation Reconciliation Record

**Project Title:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Document ID:** `CROSS_TRACK_RECONCILIATION.md`  
**Status:** Authoritative Cross-Track Reconciliation Record  
**Version:** 1.0.0  
**Date:** Academic Semester Schedule Baseline  
**Lead Reviewer:** Senior System Architect & Project Integration Reviewer  
**Integration Lead:** Vaibhav — M4: Integration / Backend / System Engineer  

---

## 1. Purpose

The purpose of this document is to establish a rigorous, authoritative **Cross-Track Reconciliation Record** across the four implementation tracks of the project:
- **Track M1:** AI / Detection Engineering (`docs/04_IMPLEMENTATION_PLAN/M1_AI_DETECTION/`, 9 Phases)
- **Track M2:** Tracking / Behavior / Rule Engine Engineering (`docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/`, 14 Phases)
- **Track M3:** Frontend / Dashboard Engineering (`docs/04_IMPLEMENTATION_PLAN/M3_FRONTEND/`, 16 Phases)
- **Track M4:** Integration / Backend / System Engineering (Vaibhav) (`docs/04_IMPLEMENTATION_PLAN/M4_INTEGRATION_BACKEND/`, 17 Phases)

This document ensures that:
1. All four subsystems can be developed concurrently from Day 1 using typed contracts, stubs, and mock fixtures.
2. Inter-module contracts are strictly aligned with zero interface mismatches.
3. The **First Vertical Slice (Milestone 1 Core: Restricted-Area Entry)** is clearly defined, realistic, and unblocked by secondary features.
4. The four-member ownership model is preserved with zero duplicated responsibilities or structural bottlenecks.
5. Terminology, database fields, API schemas, and violation lifecycles are completely synchronized across the entire codebase.

---

## 2. Current Authoritative Documents

The reconciliation audit treats the following established specifications as the authoritative source of truth:
1. **Core Context & Planning:**
   - [Project Context (`PROJECT_CONTEXT.md`)](../PROJECT_CONTEXT.md) — High-level institutional requirements, constraints, and non-punitive ethics.
   - [Product Requirements Document (`PRD.md`)](../01_PROJECT_PLANNING/PRD.md) — Functional and non-functional requirements.
   - [Technology Stack Specification (`TECH_STACK.md`)](../01_PROJECT_PLANNING/TECH_STACK.md) — Technology selections and library versions.
   - [System Architecture Specification (`SYSTEM_ARCHITECTURE.md`)](../01_PROJECT_PLANNING/SYSTEM_ARCHITECTURE.md) — System topology and pipeline dataflow.
2. **Technical Specifications:**
   - [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](../02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md) — Contracts 1 through 8.
   - [Database Schema Specification (`DATABASE_SCHEMA.md`)](../02_TECHNICAL_SPECIFICATIONS/DATABASE_SCHEMA.md) — Relational schema, indices, and data types.
   - [Backend API Specification (`BACKEND_API_SPEC.md`)](../02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md) — REST and WebSocket endpoints.
   - [AI Tracking Rules Specification (`AI_TRACKING_RULES_SPEC.md`)](../02_TECHNICAL_SPECIFICATIONS/AI_TRACKING_RULES_SPEC.md) — Rule logic, spatial heuristics, and dwell thresholds.
   - [Frontend Specification (`FRONTEND_SPEC.md`)](../02_TECHNICAL_SPECIFICATIONS/FRONTEND_SPEC.md) — Screen inventory, component hierarchy, and design tokens.
   - [Evidence & Alerting Specification (`EVIDENCE_ALERTING_SPEC.md`)](../02_TECHNICAL_SPECIFICATIONS/EVIDENCE_ALERTING_SPEC.md) — Keyframe extraction, 10s video clipping, and alert lifecycles.
   - [Dataset & Data Plan (`DATASET_AND_DATA_PLAN.md`)](../02_TECHNICAL_SPECIFICATIONS/DATASET_AND_DATA_PLAN.md) — Campus video curation and labeling specs.
3. **Work-Split Boundaries:**
   - [Team Responsibilities (`TEAM_RESPONSIBILITY.md`)](../03_WORK_SPLIT/TEAM_RESPONSIBILITY.md) & Individual Member Documents (`M1_AI_DETECTION.md`, `M2_TRACKING_RULES.md`, `M3_FRONTEND.md`, `M4_INTEGRATION_BACKEND.md`).

---

## 3. Module Responsibilities Baseline

| Track | Primary Responsibilities | Strict Boundary Limits (What it Does NOT Own) |
|---|---|---|
| **M1: AI Detection** | Frame decoding, letterbox preprocessing ($640 \times 640$), half-precision inference, NMS suppression, baseline & custom YOLO model training (`person`, `cell phone`, `motorcycle`, `helmet`, `no_helmet`), Contract 1 `DetectionAdapter` output serialization. | Does NOT perform multi-frame tracking, spatial geometry, dwell timing, violation rule evaluation, backend API development, database storage, or frontend views. |
| **M2: Tracking / Rules** | In-memory detection ingestion, ByteTrack multi-object tracking (Kalman filtering + bipartite matching), track history trajectory buffering ($K=90$), spatial entity association (IoU/distance), Ray-Casting Point-in-Polygon (PIP) math, directional line crossing, dwell time calculation, Contract 5 `PotentialViolationPayload` generation for all 6 rules. | Does NOT train deep learning models, own camera capture loops, write directly to database tables, transcode video files to disk, implement WebSockets, or develop user interfaces. |
| **M3: Frontend / UI** | React 18 / TypeScript SPA, TailwindCSS design system, role-aware navigation (`ADMIN`, `OPERATOR`, `AUDITOR`), executive dashboard KPI cards, live camera grid, paginated violation history with multi-criteria filters, modal evidence player with frame-accurate scrubbing, human review adjudication flow (`CONFIRMED` / `DISMISSED`), interactive HTML5 Canvas Zone & Line Editor. | Does NOT compute rule conditions, generate authentication JWTs independently, write raw video to disk, or bypass M4 backend APIs. |
| **M4: Backend / Integration (Vaibhav)** | FastAPI ASGI application, SQLAlchemy 2.0 ORM + SQLite/PostgreSQL persistence, REST and WebSocket endpoints, JWT authentication & RBAC dependencies, video ingestion loop & master pipeline orchestrator (`pipeline_runner.py`), Contract 5 event validation & 30s cooldown deduplication, asynchronous evidence clipping (JPEG keyframe + 10s MP4 H.264 clip via FFmpeg), HTTP 206 Partial Content byte-range media streaming, integration test suites, and Docker deployment. | Does NOT write custom ML algorithms, perform tracking/rule logic, or build frontend React components. M4 coordinates and integrates; M4 does NOT replace other tracks. |

---

## 4. Cross-Track Dependency Map

```mermaid
flowchart TD
    subgraph Perception_Stage["Perception (M1)"]
        M1["M1: YOLOv8 Detector<br/>(P03 Baseline / P05 Custom)"]
    end

    subgraph Tracking_Rules_Stage["Temporal & Rules (M2)"]
        M2_Adapter["M2: Input Adapter (P01)"]
        M2_Tracker["M2: ByteTrack (P02)"]
        M2_Engine["M2: Rule Engine (P05-P12)"]
    end

    subgraph Backend_Systems_Stage["Persistence & Orchestration (M4)"]
        M4_Orchestrator["M4: Pipeline Runner (P07, P14)"]
        M4_Ingestion["M4: Event Ingestion & Deduplication (P08)"]
        M4_Evidence["M4: Asynchronous FFmpeg Worker (P09)"]
        M4_API["M4: FastAPI REST & WebSocket (P04, P05, P11)"]
    end

    subgraph Presentation_Stage["Human Review (M3)"]
        M3_Dashboard["M3: Alert Feed & Dashboard (P04)"]
        M3_Player["M3: Evidence Viewer & Scrubber (P07)"]
        M3_Review["M3: Adjudication Modal (P08)"]
        M3_ZoneEditor["M3: Canvas Zone Editor (P10)"]
    end

    M1 -->|"Contract 1: DetectionBatch"| M2_Adapter
    M2_Adapter --> M2_Tracker
    M2_Tracker --> M2_Engine
    M2_Engine -->|"Contract 5: PotentialViolationPayload"| M4_Ingestion
    M4_Ingestion --> M4_Evidence
    M4_Ingestion --> M4_API
    M4_Evidence --> M4_API
    M4_API -->|"Contract 6 & 7: REST & WS Alerts"| M3_Dashboard
    M4_API -->|"HTTP 206 Byte Range Media"| M3_Player
    M3_Review -->|"Contract 8: Review Action"| M4_API
    M3_ZoneEditor -->|"Zone Coordinates (0.0 to 1.0)"| M4_API
    M4_API -->|"Dynamic Rule Config"| M2_Engine
    M4_Orchestrator -.->|"Ingests Frames"| M1
```

### Detailed Dependency Ledger

| Upstream Producer | Downstream Consumer | Interface / Contract | Shared Artifact | Availability Milestone | Decoupled Fallback for Parallel Dev |
|---|---|---|---|---|---|
| **M1 (Phase 07)** | **M2 (Phase 01)** | Contract 1: `DetectionBatch` | In-memory `DetectionAdapter` class | Milestone M1 (W2 Pretrained) / M9 (W6 Custom) | M1 `mock_detection_generator()` / static JSON fixtures |
| **M2 (Phase 05, 06)** | **M4 (Phase 08)** | Contract 5: `PotentialViolationPayload` | Python callback / internal event queue | Milestone M4 (W3 Standalone) / M8 (W5 Slice 1) | M2 `generate_mock_violation()` synthetic event generator |
| **M4 (Phase 04, 08, 09)** | **M3 (Phase 06, 07)** | Contract 6 & 7: REST APIs, WebSocket `/ws/alerts`, HTTP 206 Media | Running FastAPI server & media endpoints | Milestone M5–M7 (W4 Core) / M10 (W8 Complete) | M3 `mockApi.ts` typed mock server & static fixture images |
| **M3 (Phase 08)** | **M4 (Phase 04)** | Contract 8: Human Review Request | `PATCH /api/v1/violations/{id}/review` | Milestone M7 (W4) / M8 (W5) | FastAPI Swagger UI (`/docs`) / Postman collection |
| **M3 (Phase 10)** | **M4 (Phase 10)** | Zone Configuration Contract | `POST /api/v1/rules/zones` with $[0.0, 1.0]$ coords | Milestone M9 (W7) | Direct database SQL seeding |
| **M4 (Phase 10)** | **M2 (Phase 12)** | Dynamic Rule Config Schema | `RuleEngineConfig` Pydantic models | Milestone M9 (W7) | Static `rules_config.json` local file |
| **M1 (Phase 05)** | **M4 (Phase 14)** | Model Weights Artifact | `best.pt` custom weights file | Milestone M9 (W7) | Standard `yolov8n.pt` baseline weights |

---

## 5. Subsystem Contract Verification Summaries

### 5.1 M1 $\to$ M2 Contract Summary (Contract 1: `DetectionBatch`)
- **Data Structure:** `DetectionBatch` encapsulates:
  - `frame_index` (int, strictly monotonic starting at 0).
  - `pts_ms` (float, presentation timestamp in milliseconds).
  - `boxes` (float32 array of shape $[N, 4]$, normalized $[y_{min}, x_{min}, y_{max}, x_{max}]$ strictly within $[0.0, 1.0]$).
  - `confidences` (float32 array of shape $[N]$, values in $[0.0, 1.0]$).
  - `class_ids` (int32 array of shape $[N]$).
  - `class_names` (list of strings corresponding to approved classes: `person`, `phone`, `motorcycle`, `helmet`, `no_helmet`).
- **Purity Guarantee:** No PyTorch tensors, CUDA buffers, or Ultralytics model internals are passed across the boundary. M1 converts all outputs to standard NumPy arrays and Pydantic primitives before handing off to M2.
- **Edge Case Handling:** Frames with zero detections emit an empty `DetectionBatch` ($N=0$) rather than `None` to ensure M2's Kalman filter prediction step executes uninterrupted.

### 5.2 M2 $\to$ M4 Contract Summary (Contract 5: `PotentialViolationPayload`)
- **Data Structure:** `PotentialViolationPayload` encapsulates:
  - `violation_id` (UUIDv4 string generated by M2).
  - `camera_id` (string, e.g. `CAM_CORRIDOR_01`).
  - `rule_id` (string, e.g. `RC_SERVER_ROOM_01`).
  - `rule_type` (Enum string: `RESTRICTED_ZONE`, `PHONE_USAGE`, `NO_HELMET`, `CROWD_GATHERING`, `LINE_CROSSING`, `HIGH_SPEED_MOVEMENT`).
  - `severity` (Enum string: `LOW`, `MEDIUM`, `HIGH`, `CRITICAL`).
  - `review_status` (String, strictly initialized to `"PENDING_REVIEW"`).
  - `primary_track_id` (integer).
  - `trigger_frame_index` (integer).
  - `trigger_pts_ms` (float).
  - `confidence_score` (float in $[0.0, 1.0]$).
  - `spatial_context` (dictionary containing normalized bounding boxes and polygon/tripwire coordinates).
  - `behavior_metadata` (dictionary containing dwell time, speed, or association scores).
- **Idempotency & Deduplication:** M4 enforces a mandatory **30-second cooldown window** per `(camera_id, rule_type, primary_track_id)` tuple. M2 emits events upon rule threshold satisfaction; M4 acts as the authoritative gatekeeper against database flooding.

### 5.3 M4 $\to$ M3 Contract Summary (REST APIs, WebSockets & Media Streaming)
Every M3 view is mapped to authoritative M4 backend endpoints:

| M3 Feature View | Primary M4 Endpoint | HTTP Method | Expected Response Payload |
|---|---|---|---|
| **Authentication** | `/api/v1/auth/login` | `POST` | `{ access_token, token_type: "bearer", user: { id, username, role } }` |
| **Current User Profile** | `/api/v1/auth/me` | `GET` | User profile with assigned role (`ADMIN`, `OPERATOR`, `AUDITOR`) |
| **Camera Grid List** | `/api/v1/cameras` | `GET` | Array of camera records with status (`ONLINE`, `OFFLINE`) and location |
| **Camera Snapshot** | `/api/v1/cameras/{id}/snapshot` | `GET` | Latest JPEG image byte stream |
| **Main Dashboard KPIs** | `/api/v1/statistics/overview` | `GET` | Summary counts (`total_violations`, `pending_review`, `confirmed`, `dismissed`) and breakdowns |
| **Live Alert Stream** | `/ws/alerts` | `WS` | Real-time JSON messages: `NEW_INCIDENT`, `CLIP_READY` |
| **Violation History Table** | `/api/v1/violations` | `GET` | Paginated incident list with filtering (`camera_id`, `rule_type`, `review_status`, `severity`) |
| **Violation Details Modal** | `/api/v1/violations/{id}` | `GET` | Complete incident record with `keyframe_url`, `clip_url`, and spatial bounding box overlays |
| **Evidence Keyframe Image** | `/api/v1/evidence/keyframes/{filename}` | `GET` | High-resolution JPEG keyframe |
| **Evidence Video Clip** | `/api/v1/evidence/clips/{filename}` | `GET` | H.264 MP4 video clip supporting HTTP 206 Partial Content byte ranges |
| **Human Review Action** | `/api/v1/violations/{id}/review` | `PATCH` | Request: `{ review_status: "CONFIRMED" or "DISMISSED", review_notes }`. Returns updated record. |
| **Rule List View** | `/api/v1/rules` | `GET` | Array of active institutional rule configurations |
| **Zone Configuration Save** | `/api/v1/rules/zones` | `POST` | Request: `{ camera_id, rule_type, polygon_vertices: [[x,y],...] }` in normalized $[0.0, 1.0]$ |

---

## 6. First Vertical Slice Validation (Milestone 1 Core)

The first end-to-end milestone is the **Walking Skeleton (Restricted-Area Entry Violation)**:

```
Recorded MP4 Video ('corridor_test_01.mp4')
       │
       ▼ [M1: Phase 03/04/07]
Decodes frame, runs YOLOv8 person detection, outputs normalized DetectionBatch
       │
       ▼ [M2: Phase 01/02/05/06]
ByteTrack tracks person; Ray-Casting PIP checks polygon; dwell time reaches 2.0s;
emits PotentialViolationPayload (review_status = "PENDING_REVIEW")
       │
       ▼ [M4: Phase 03/08/09/12/13]
Validates Contract 5; checks 30s cooldown; commits row to SQLite 'violations' table;
extracts JPEG keyframe; invokes FFmpeg for 10s MP4 clip; pushes WebSocket alert
       │
       ▼ [M3: Phase 04/06/07/08]
Dashboard alert banner appears; proctor opens incident details; video clip scrubs smoothly;
proctor selects 'CONFIRMED' with notes; audit log created in database
```

### Member Ownership Verification
- **M1 Contribution:** Frame ingestion and YOLO person detection.
- **M2 Contribution:** ByteTrack tracking and restricted-zone Ray-Casting PIP evaluation.
- **M4 Contribution:** Pipeline orchestration, event persistence, FFmpeg evidence extraction, and REST/WS APIs.
- **M3 Contribution:** Web dashboard, alert notification, video scrubbing player, and human review adjudication UI.

**Scope Boundary:** Rules 02 through 06 (Phone, Helmet, Crowd, Line Crossing, Movement) are **NOT** prerequisites for Milestone 1. Vertical Slice 1 demonstrates the complete architectural pipeline using a single rock-solid rule on recorded video footage.

---

## 7. Violation Lifecycle Across All Subsystems

To prevent conceptual contradictions, all four tracks strictly adhere to a **12-Step Unified Incident Lifecycle**:

```
Step 01: Frame Ingestion & Decoding (M4 Orchestrator / M1 Ingestion)
Step 02: Object Detection (M1 YOLODetector)
Step 03: Detection Serialization (M1 DetectionAdapter -> Contract 1)
Step 04: Multi-Object Tracking & Kinematics (M2 ByteTracker)
Step 05: Rule Condition Evaluation (M2 RuleEngine: PIP & Dwell Accumulator)
Step 06: Potential Violation Generation (M2 PotentialViolationPayload -> Contract 5, PENDING_REVIEW)
Step 07: Event Ingestion & Cooldown Validation (M4 Event Service: 30s Window Check)
Step 08: Relational Persistence (M4 Database: Commit to 'violations' Table)
Step 09: Evidence Generation (M4 Asynchronous Worker: JPEG Keyframe + 10s MP4 Clip)
Step 10: Real-Time Alert Broadcast (M4 WebSocket -> M3 Alert Banner)
Step 11: Human Proctor Adjudication (M3 Review UI: Proctor submits CONFIRMED or DISMISSED)
Step 12: Audit & Analytics Update (M4 Updates DB Status & Audit Log; M3 Charts Reflect Change)
```

**Cardinal Rule:** AI is an alert-generation mechanism, **never** a final decision-maker. Detections are labeled *"Potential Violations"* until reviewed by authorized human personnel.

---

## 8. Database, API, and Frontend Entity Consistency

| Entity / Field | Database Schema | Backend API Spec | Frontend Spec | Reconciled Definition |
|---|---|---|---|---|
| **Rule Type** | `rule_type VARCHAR(50)` | `rule_type: str` | `rule_type: RuleType` | Standardized to `rule_type` across all modules (never `violation_type`). |
| **Review Status** | `review_status VARCHAR(20)` | `review_status: str` | `review_status: Status` | Standardized values: `"PENDING_REVIEW"`, `"CONFIRMED"`, `"DISMISSED"`. |
| **Severity Level** | `severity VARCHAR(10)` | `severity: str` | `severity: Severity` | Standardized values: `"LOW"`, `"MEDIUM"`, `"HIGH"`, `"CRITICAL"`. |
| **Confidence Metric** | `confidence_score REAL` | `confidence_score: float` | `confidence_score: number` | Standardized to `confidence_score` for violation records; `confidence` for detection boxes. |
| **Evidence Storage** | `keyframe_path`, `clip_path` | `keyframe_url`, `clip_url` | `keyframe_url`, `clip_url` | DB stores relative file paths; API returns fully resolvable URL endpoints. |
| **User Roles** | `role VARCHAR(20)` | `role: str` | `role: Role` | Standardized roles: `"ADMIN"`, `"OPERATOR"`, `"AUDITOR"`. |
| **Zone Coordinates** | `polygon_json TEXT` | `polygon_vertices: list` | `polygon_vertices: [x,y][]` | Standardized to normalized floating point pairs in $[0.0, 1.0]$. |

---

## 9. Parallel Work Opportunities

Because all four tracks utilize typed contracts and decoupled mock fixtures, team members do not block on one another during the initial weeks:

```
WEEK 1 - 3: PARALLEL SPRINT
├── Track M1: Curation of campus video dataset & YOLOv8 baseline evaluation.
├── Track M2: ByteTrack algorithm implementation & Point-in-Polygon math using synthetic mock detections.
├── Track M3: React 18 AppShell, dark mode layout, and all 8 view components using typed mock API layer ('mockApi.ts').
└── Track M4: FastAPI foundation, SQLAlchemy database schema, password hashing, and evidence clipping worker.
```

---

## 10. Critical Path Analysis

$$\text{Repo Setup (W1)} \longrightarrow \text{Contract Mocks (W1)} \longrightarrow \text{ByteTrack + Zone Logic (W2–3)} \longrightarrow \text{Backend DB/Storage (W3)} \longrightarrow \text{Vertical Slice 1 (W4–5)} \longrightarrow \text{Rule Expansion (W6–8)} \longrightarrow \text{Full Pipeline Convergence (W9)} \longrightarrow \text{Stress Testing (W10)} \longrightarrow \text{Final Defense (W12)}$$

- **Critical Path Bottlenecks:**
  1. Early Contract Freeze (End of Week 1).
  2. M1 $\to$ M2 Detection Handoff (End of Week 3).
  3. M4 Asynchronous Video Transcoding (End of Week 4).
  4. Milestone 1 End-to-End Validation (End of Week 5).
- **Buffered Non-Critical Paths:**
  - M1 custom dataset fine-tuning iterations (runs parallel in Weeks 6–8).
  - M3 frontend styling polish, responsiveness, and dark-theme refinements.
  - Secondary rules 02–06 (Phone, Helmet, Crowd, Tripwire, Movement).

---

## 11. Cross-Track Risks & Mitigations

1. **Risk:** Delay in custom campus dataset curation or fine-tuning (M1).  
   *Mitigation:* Milestone 1 and core tracking pipeline rely strictly on pretrained COCO weights (`person`), unblocking all downstream tracking and backend work.
2. **Risk:** Tracking identity switches during heavy occlusion in campus corridors (M2).  
   *Mitigation:* Spatial containment rules evaluate cumulative dwell time via spatial voting filters, remaining resilient to track ID changes.
3. **Risk:** Video transcoding latency on development laptops (M4).  
   *Mitigation:* Two-phase evidence dispatch: JPEG keyframe is sent instantly ($\le 200\text{ms}$); 10s MP4 clip transcodes in background with `ultrafast` preset and emits `CLIP_READY` notification when complete.
4. **Risk:** Live campus RTSP network latency or disconnection during evaluation.  
   *Mitigation:* The system is designed first and foremost to operate on high-resolution recorded MP4 campus videos. Live RTSP is an optional demonstration capability.
5. **Risk:** Frontend-Backend schema drift.  
   *Mitigation:* Both M3 TypeScript types and M4 Pydantic models are derived from `MODULE_INTERFACE_CONTRACT.md` with automated unit tests validating schemas.

---

## 12. Major Corrections Made During Reconciliation

1. **Reconciled Master Timeline Stages:** Aligned `00_MASTER_TIMELINE.md` into 9 clear implementation stages with explicit cross-references to all 56 phase files across the repository.
2. **Standardized Directory Phase Counts:** Corrected track directory summaries (M1: 9 phases, M2: 14 phases, M3: 16 phases, M4: 17 phases).
3. **Unified Entity Terminology:** Confirmed that `rule_type` (not `violation_type`), `confidence_score` (for incidents), and `review_status` (`PENDING_REVIEW`, `CONFIRMED`, `DISMISSED`) are used universally.
4. **Non-Punitive Language Enforcement:** Verified that AI detections are explicitly termed *"Potential Violations / Requires Review"*, ensuring ethical compliance.
5. **Two-Phase Evidence Clarification:** Formalized that M4 dispatches keyframe images immediately and delivers video clips asynchronously, preventing UI timeouts.
6. **Decoupled Fallback Verification:** Verified that all four tracks possess standalone mock generators (`mock_detection_generator()`, `generate_mock_violation()`, `mockApi.ts`), allowing full parallel velocity.

---

## 13. Remaining Open Decisions (Non-Blocking)

1. **Optional Hourly Trend Endpoint:** M3 Phase 09 recorded an extension request for an hourly distribution endpoint (`GET /statistics/trends`) or field (`violations_by_hour`). M4 Phase 11 currently satisfies baseline charts via `GET /statistics/overview`. This remains an optional low-priority polish item for Week 9.
2. **Model Acceleration Target:** M1 Phase 09 explores TensorRT / ONNX export. If student development laptops lack NVIDIA GPUs, standard PyTorch FP16 on CUDA/CPU remains the fully supported primary fallback.
3. **Live Camera RTSP Streaming:** Live CCTV integration is fully specified but recorded MP4 video files remain the primary deliverable for viva demonstration.

---

## 14. Reconciliation Verdict

**Status:** **Ready for Project-Wide Audit**

All four engineering tracks (M1, M2, M3, M4) are completely reconciled, mutually consistent, structurally decoupled via verified contracts, and ready for the final project-wide documentation and implementation audit.
