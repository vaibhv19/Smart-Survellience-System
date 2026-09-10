# Master Implementation Timeline & Synchronization Plan

**Project Title:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Document ID:** `00_MASTER_TIMELINE.md`  
**Status:** Authoritative Cross-Track Synchronization Plan (Post-Reconciliation)  
**Version:** 2.0.0  
**Target Horizon:** 12-Week Academic Semester Schedule  
**Integration Lead:** Vaibhav — M4: Integration / Backend / System Engineer  
**Parent Context References:**
- [Project Context (`PROJECT_CONTEXT.md`)](../PROJECT_CONTEXT.md)
- [Product Requirements Document (`PRD.md`)](../01_PROJECT_PLANNING/PRD.md)
- [Technology Stack Specification (`TECH_STACK.md`)](../01_PROJECT_PLANNING/TECH_STACK.md)
- [System Architecture Specification (`SYSTEM_ARCHITECTURE.md`)](../01_PROJECT_PLANNING/SYSTEM_ARCHITECTURE.md)
- [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](../02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md)
- [Backend API Specification (`BACKEND_API_SPEC.md`)](../02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md)
- [Database Schema Specification (`DATABASE_SCHEMA.md`)](../02_TECHNICAL_SPECIFICATIONS/DATABASE_SCHEMA.md)
- [Team Responsibilities (`TEAM_RESPONSIBILITY.md`)](../03_WORK_SPLIT/TEAM_RESPONSIBILITY.md)
- [Cross-Track Reconciliation Record (`CROSS_TRACK_RECONCILIATION.md`)](CROSS_TRACK_RECONCILIATION.md)

---

## 1. Executive Summary & Synchronization Strategy

This document serves as the master coordination roadmap synchronizing all four engineering tracks of the project:
- **Track M1:** AI / Detection Engineering (9 Phases)
- **Track M2:** Tracking / Behavior / Rule Engine Engineering (14 Phases)
- **Track M3:** Frontend / Dashboard Engineering (16 Phases)
- **Track M4:** Integration / Backend / System Engineering (Vaibhav) (17 Phases)

### 1.1 The "Walking Skeleton" Core Principle
The project adheres strictly to an early end-to-end integration strategy. Rather than executing a sequential waterfall where frontend or backend waits for computer vision completion, the team builds and proves a **complete vertical slice (Milestone 1 Core: Restricted-Area Entry Violation)** by Week 5:

```
Campus Recorded Video (.mp4)
       │
       ▼ (M1: Frame Ingestion & YOLO Person Detection)
DetectionBatch [Contract 1]
       │
       ▼ (M2: ByteTrack Multi-Object Tracker & Restricted-Zone Rule)
PotentialViolationPayload [Contract 5]
       │
       ▼ (M4: Cooldown Deduplication, SQLite Persistence & Asynchronous Evidence Clipping)
REST APIs & WebSockets (/ws/alerts) [Contract 6 & 7]
       │
       ▼ (M3: React Dashboard Alert Banner & Evidence Review Scrubbing Player)
Authorized Proctor Adjudication (CONFIRMED / DISMISSED) [Contract 8]
```

### 1.2 Non-Punitive Educational System Terminology
Across all tracks, events produced by AI are classified as **`"Potential Violations"`** (`review_status = "PENDING_REVIEW"`). AI never issues automated disciplinary punishments. Human review by an authorized administrator or proctor is the sole authority that transitions an incident to **`CONFIRMED`** or **`DISMISSED`**.

---

## 2. Shared Integration Milestones (M0 to M11)

The cross-track roadmap is anchored by 12 measurable integration milestones:

| Milestone ID | Target Horizon | Title | Required Module Contributions | Gate Verification Criteria |
|---|---|---|---|---|
| **M0** | **Week 1** | Foundation & Contract Freeze | M1, M2, M3, M4 | Repositories initialized; `MODULE_INTERFACE_CONTRACT.md` locked; `mock_detection_generator()` and `generate_mock_violation()` fixtures committed and passing unit schema tests. |
| **M1** | **Week 2** | Detection Baseline Available | M1 | Pretrained YOLOv8 baseline model operational on sample video, yielding person bounding boxes with normalized coordinates in $[0.0, 1.0]$. |
| **M2** | **Week 2** | Tracking Baseline Available | M2 | ByteTrack tracker ingesting mock detection batches and producing consistent anonymous track IDs over 300 synthetic frames. |
| **M3** | **Week 3** | First AI $\to$ Tracking Integration | M1, M2 | M1 live `DetectionAdapter` connected directly to M2 `DetectionInputAdapter` in-memory; zero tensor leakage; sustained $\ge 15\text{ FPS}$. |
| **M4** | **Week 3** | Restricted-Zone Rule Functional | M2 | Ray-casting point-in-polygon algorithm and dwell-time accumulator correctly flags stationary entity in polygon after 2.0s. |
| **M5** | **Week 4** | First Backend Event Integration | M2, M4 | M4 receives `PotentialViolationPayload` via internal ingestion queue, validates Contract 5 schema, enforces 30s cooldown, and writes to database. |
| **M6** | **Week 4** | Evidence & Persistence Flow | M4 | Asynchronous worker captures JPEG keyframe and extracts 10s MP4 evidence clip ($-3\text{s}$ to $+7\text{s}$) with byte-range streaming enabled. |
| **M7** | **Week 4** | Dashboard WebSocket Alerting | M3, M4 | Real-time `NEW_INCIDENT` WebSocket alert dispatched by M4 and rendered as an active incident banner on M3 dashboard without browser refresh. |
| **M8** | **Week 5** | **First Complete Vertical Slice** | **M1, M2, M3, M4** | **Benchmark video `corridor_test_01.mp4` processes through M1 $\to$ M2 $\to$ M4 $\to$ M3; proctor reviews keyframe/clip and commits adjudication review (`CONFIRMED`).** |
| **M9** | **Weeks 6–8** | Horizontal Rule Expansion | M1, M2, M4, M3 | Custom YOLO model fine-tuned for Phone, Helmet, and Two-Wheeler; Rules 02–06 (Phone, Helmet, Crowd, Tripwire, Movement) integrated into rule engine. |
| **M10** | **Weeks 9–10** | Full Master System Convergence | All Members | `pipeline_runner.py` processes multi-camera streams with automated evidence capture, zone editor persistence, and complete regression test pass ($\ge 80\%$ coverage). |
| **M11** | **Weeks 11–12** | Demo-Ready Build & Defense | All Members | Stress-tested 60-minute continuous run, video backup fallbacks prepared, academic project report collated, viva slides completed. |

---

## 3. Synchronized Master Schedule by Implementation Stages

```
Week 1      Week 2-3      Week 4-5        Week 6-8          Week 9-10         Week 11-12
[Phase 0] ─▶ [Phase 1-2] ─▶ [Phase 3]   ─▶ [Phase 4]     ─▶ [Phase 5-6]    ─▶ [Phase 7-8]
Setup &      Baselines &   VERTICAL        Horizontal       Convergence &     Optimization
Contracts    AI-Tracker    SLICE 1 (M8)    Rule Expansion   Stress Testing    & Final Viva
```

### Stage 0: Foundation & Contract Freeze (Week 1)
**Strategic Focus:** Repository initialization, shared virtual environments, dependency baseline, and strict contract freeze.
- **Track M1:** [M1 Phase 01](M1_AI_DETECTION/PHASE_01_SETUP_AND_REPRODUCIBILITY.md) — PyTorch/CUDA environment setup, dataset directory hierarchy, and deterministic seeds.
- **Track M2:** [M2 Phase 01](M2_TRACKING_RULES/PHASE_01_SETUP_AND_DETECTION_ADAPTER.md) — Python tracking environment, coordinate bounds validator ($0.0 \le x, y \le 1.0$), and decoupled detection adapter.
- **Track M3:** [M3 Phase 01](M3_FRONTEND/PHASE_01_FRONTEND_SETUP_AND_REPRODUCIBILITY.md) — React 18, TypeScript, Vite, TailwindCSS initialization, and typed mock API harness (`mockApi.ts`).
- **Track M4:** [M4 Phase 01](M4_INTEGRATION_BACKEND/PHASE_01_REPOSITORY_AND_SYSTEM_SETUP.md), [M4 Phase 02](M4_INTEGRATION_BACKEND/PHASE_02_BACKEND_APPLICATION_FOUNDATION.md), [M4 Phase 03](M4_INTEGRATION_BACKEND/PHASE_03_DATABASE_IMPLEMENTATION.md) — Monorepo workspace structure, FastAPI ASGI application skeleton, and SQLAlchemy 2.0 database schema with SQLite WAL mode.
- **Shared Integration Milestone:** **M0 (Interface Contract Freeze & Fixture Validation)**.

---

### Stage 1: Individual Module Foundations (Week 2)
**Strategic Focus:** Standalone component development in parallel using mock generators and fixtures.
- **Track M1:**
  - [M1 Phase 02](M1_AI_DETECTION/PHASE_02_DATASET_PREPARATION.md) — Campus video curation, Roboflow/CVAT annotation guidelines, and train/val/test splits.
  - [M1 Phase 03](M1_AI_DETECTION/PHASE_03_BASELINE_YOLO_DETECTOR.md) — Pretrained YOLOv8 benchmark on COCO classes (`person`, `motorcycle`, `cell phone`).
- **Track M2:**
  - [M2 Phase 02](M2_TRACKING_RULES/PHASE_02_MULTI_OBJECT_TRACKING.md) — ByteTrack integration, 8-state Kalman filtering ($[x, y, a, h, \dot{x}, \dot{y}, \dot{a}, \dot{h}]$), and track state management (`Tentative`, `Confirmed`, `Lost`, `Deleted`).
  - [M2 Phase 03](M2_TRACKING_RULES/PHASE_03_TRACK_HISTORY_AND_ASSOCIATION.md) — Rolling trajectory buffer ($K=90$ frames) and spatial IoU association stubs.
  - [M2 Phase 04](M2_TRACKING_RULES/PHASE_04_SPATIAL_TEMPORAL_FEATURES.md) — Ray-casting Point-in-Polygon (PIP) vector math and directional line crossing detection.
- **Track M3:**
  - [M3 Phase 02](M3_FRONTEND/PHASE_02_UI_STRUCTURE_AND_DESIGN_SYSTEM.md) — AppShell layout, dark mode enterprise theme, navigation sidebar, and design tokens.
  - [M3 Phase 03](M3_FRONTEND/PHASE_03_AUTHENTICATION_AND_ROLE_AWARE_UI.md) — Login view, JWT storage in `localStorage`, AuthContext, and role-aware element visibility (`ADMIN`, `OPERATOR`, `AUDITOR`).
- **Track M4:**
  - [M4 Phase 04](M4_INTEGRATION_BACKEND/PHASE_04_API_LAYER_AND_DATA_ACCESS.md) — CRUD repository patterns, Pydantic response schemas, and pagination handlers.
  - [M4 Phase 05](M4_INTEGRATION_BACKEND/PHASE_05_AUTHENTICATION_AND_RBAC.md) — Password hashing (bcrypt), JWT generation/validation, and role-checking endpoint dependencies.
  - [M4 Phase 06](M4_INTEGRATION_BACKEND/PHASE_06_CAMERA_CONFIGURATION_AND_MANAGEMENT.md) — Camera metadata endpoints (`/api/v1/cameras`) and snapshot retrieval.
- **Shared Integration Milestones:** **M1 (Detection Baseline)** & **M2 (Tracking Baseline)**.

---

### Stage 2: Core AI Pipeline Integration (Week 3)
**Strategic Focus:** Connecting M1 perception to M2 tracking in-memory, while M3 and M4 build core vertical slice services.
- **Track M1:**
  - [M1 Phase 04](M1_AI_DETECTION/PHASE_04_DETECTION_INFERENCE_PIPELINE.md) — Frame pre-processing (letterbox resizing to $640 \times 640$), half-precision inference, and NMS suppression.
  - [M1 Phase 07](M1_AI_DETECTION/PHASE_07_DETECTION_OUTPUT_AND_M2_HANDOFF.md) — Implementation of `DetectionAdapter` conforming strictly to Contract 1 (`DetectionBatch`).
- **Track M2:**
  - [M2 Phase 05](M2_TRACKING_RULES/PHASE_05_RESTRICTED_ZONE_RULE.md) — Rule 01 implementation (Restricted-Area Entry): zone containment verification and dwell time accumulation ($\ge 2.0\text{s}$).
- **Track M3 (Parallel Development):**
  - [M3 Phase 04](M3_FRONTEND/PHASE_04_MAIN_DASHBOARD.md) — Executive KPI summary cards, quick-action status panels, and real-time alert toast notifications.
  - [M3 Phase 05](M3_FRONTEND/PHASE_05_LIVE_MONITORING.md) — Camera grid layout, snapshot refreshing (1 FPS), and camera offline state handling.
- **Track M4 (Parallel Development):**
  - [M4 Phase 07](M4_INTEGRATION_BACKEND/PHASE_07_VIDEO_INGESTION_AND_PIPELINE_ORCHESTRATION.md) — Video file reader thread, frame generator, and FPS throttling.
  - [M4 Phase 08](M4_INTEGRATION_BACKEND/PHASE_08_VIOLATION_EVENT_INTEGRATION.md) — Potential violation event ingestion (Contract 5), 30s cooldown deduplication, and WebSocket alert broadcasting.
  - [M4 Phase 09](M4_INTEGRATION_BACKEND/PHASE_09_EVIDENCE_STORAGE_AND_RETRIEVAL.md) — Asynchronous evidence clipping worker (JPEG keyframe + 10s H.264 MP4 clip) and HTTP 206 Partial Content streaming.
- **Shared Integration Milestones:** **M3 (Perception-to-Tracking Sync)** & **M4 (Restricted-Zone Rule Operates Standalone)**.

---

### Stage 3: First Complete Vertical Slice / Milestone 1 (Weeks 4–5)
**Strategic Focus:** Assembling and validating the complete walking skeleton end-to-end on recorded corridor footage.
- **Track M1:**
  - Ingestion and frame-by-frame person detection on benchmark clip `corridor_test_01.mp4`.
- **Track M2:**
  - [M2 Phase 06](M2_TRACKING_RULES/PHASE_06_FIRST_END_TO_END_RULE_INTEGRATION.md) — First complete rule pipeline integration: ingests M1 detections, tracks person into server room polygon, accumulates 2.0s dwell time, and emits `PotentialViolationPayload`.
- **Track M4:**
  - [M4 Phase 12](M4_INTEGRATION_BACKEND/PHASE_12_M1_M2_BACKEND_INTEGRATION.md) — Ingestion adapter connecting M2 rule output to M4 event queue; triggers keyframe and 10s video clipping.
  - [M4 Phase 13](M4_INTEGRATION_BACKEND/PHASE_13_M3_FRONTEND_INTEGRATION.md) — Serving live REST endpoints and WebSocket stream to M3 frontend.
- **Track M3:**
  - [M3 Phase 06](M3_FRONTEND/PHASE_06_VIOLATION_HISTORY.md) — Paginated violation table with multi-filter controls (camera, rule, review status).
  - [M3 Phase 07](M3_FRONTEND/PHASE_07_VIOLATION_DETAILS_AND_EVIDENCE_VIEWER.md) — Detailed incident viewer: keyframe modal with bounding box overlay and video playback.
  - [M3 Phase 08](M3_FRONTEND/PHASE_08_HUMAN_REVIEW_WORKFLOW.md) — Proctor review adjudication modal with notes and `PATCH /api/v1/violations/{id}/review` action.
- **Shared Integration Milestone:** **M8 (Milestone 1: First Complete Vertical Slice Validated)**.
  - *Gate Pass Criteria:* `corridor_test_01.mp4` processes completely through M1 $\to$ M2 $\to$ M4 $\to$ M3. The incident appears on M3 dashboard within 3.0s of dwell completion, plays the 10s video clip, and transitions to `CONFIRMED` upon proctor submission with an audit log created.

---

### Stage 4: Horizontal Rule Expansion & Custom Model Training (Weeks 6–8)
**Strategic Focus:** Expanding rule coverage across all institutional priorities while core pipeline architecture remains frozen.
- **Track M1 (Model Specialization):**
  - [M1 Phase 05](M1_AI_DETECTION/PHASE_05_CUSTOM_MODEL_TRAINING.md) — Fine-tuning YOLOv8 on custom campus dataset (`person`, `phone`, `motorcycle`, `helmet`, `no_helmet`).
  - [M1 Phase 06](M1_AI_DETECTION/PHASE_06_MODEL_EVALUATION.md) — Quantitative mAP@50 and mAP@50:95 validation, confusion matrix analysis, and error diagnosis.
  - [M1 Phase 08](M1_AI_DETECTION/PHASE_08_MODEL_IMPROVEMENT.md) — Hard negative mining, augmentation tuning (Mosaic, MixUp), and targeted retraining.
- **Track M2 (Rule Implementation in Priority Order):**
  - [M2 Phase 07](M2_TRACKING_RULES/PHASE_07_PHONE_USAGE_RULE.md) — **Rule 02:** Unauthorized mobile phone usage (spatial IoU/distance association between person upper body and phone, dwell $\ge 3.0\text{s}$).
  - [M2 Phase 08](M2_TRACKING_RULES/PHASE_08_HELMET_RULE.md) — **Rule 03 (Milestone 2):** Two-wheeler no-helmet violation (spatial association between rider track, motorcycle box, and helmet absence, persistence $\ge 1.0\text{s}$).
  - [M2 Phase 09](M2_TRACKING_RULES/PHASE_09_CROWD_DETECTION_RULE.md) — **Rule 04:** Unauthorized crowd gathering (spatial polygon occupancy count $\ge N$, persistence $\ge 5.0\text{s}$).
  - [M2 Phase 10](M2_TRACKING_RULES/PHASE_10_LINE_CROSSING_RULE.md) — **Rule 05:** Directional tripwire line crossing (vector cross-product trajectory intersection, instant trigger debounce).
  - [M2 Phase 11](M2_TRACKING_RULES/PHASE_11_MOVEMENT_RULE.md) — **Rule 06:** Rapid movement / running in sensitive corridors (smoothed image-space pixel centroid velocity threshold, non-calibrated metric).
  - [M2 Phase 12](M2_TRACKING_RULES/PHASE_12_CONFIGURABLE_RULE_ENGINE.md) — Unified rule orchestrator loading active rules dynamically from configuration.
- **Track M3 (Advanced UI Features):**
  - [M3 Phase 09](M3_FRONTEND/PHASE_09_ANALYTICS_AND_STATISTICS.md) — Institutional safety charts (rule breakdown, false alarm ratios, camera incident rankings).
  - [M3 Phase 10](M3_FRONTEND/PHASE_10_RULE_CONFIGURATION_UI.md) — Interactive HTML5 Canvas Zone & Line Editor for drawing normalized polygon zones and tripwire lines.
  - [M3 Phase 11](M3_FRONTEND/PHASE_11_CAMERA_MANAGEMENT_UI.md) — Camera registration and RTSP/video source management view.
- **Track M4 (Configuration & Analytics Backend):**
  - [M4 Phase 10](M4_INTEGRATION_BACKEND/PHASE_10_RULE_CONFIGURATION_BACKEND.md) — Rule configuration APIs (`GET /rules`, `POST /rules/zones`) with polygon vertex validation.
  - [M4 Phase 11](M4_INTEGRATION_BACKEND/PHASE_11_STATISTICS_AND_DASHBOARD_APIS.md) — High-speed SQL aggregation endpoints (`GET /statistics/overview`) executing sub-50ms KPI calculations.
- **Shared Integration Milestone:** **M9 (Horizontal Rule Expansion Completed)**.

---

### Stage 5: Full Master Pipeline Convergence (Weeks 9–10)
**Strategic Focus:** Unifying all modules into the standalone master pipeline runner and finalizing client-server data synchronization.
- **Track M4 / Vaibhav (Lead):**
  - [M4 Phase 14](M4_INTEGRATION_BACKEND/PHASE_14_END_TO_END_PIPELINE_INTEGRATION.md) — Assembling `pipeline_runner.py` to ingest video $\to$ invoke M1 $\to$ channel to M2 $\to$ persist in M4 $\to$ notify M3.
- **Track M2:**
  - [M2 Phase 14](M2_TRACKING_RULES/PHASE_14_M2_FINAL_HANDOFF.md) — Final rule engine packaging and thread-safe execution interface handoff to M4.
- **Track M3:**
  - [M3 Phase 12](M3_FRONTEND/PHASE_12_BACKEND_API_INTEGRATION.md) — Switching frontend environment from mock fixtures to live M4 backend (`VITE_USE_MOCK=false`).
  - [M3 Phase 13](M3_FRONTEND/PHASE_13_FRONTEND_ERROR_LOADING_AND_EMPTY_STATES.md) — Network error boundaries, skeleton loaders, and WebSocket auto-reconnect logic.

---

### Stage 6: Comprehensive Testing & Quantitative Evaluation (Week 10)
**Strategic Focus:** Multi-level testing across unit, integration, and quantitative benchmark suites.
- **Track M1:** [M1 Phase 06](M1_AI_DETECTION/PHASE_06_MODEL_EVALUATION.md) — Quantitative detector benchmarks ($mAP@50 \ge 70\%$, precision/recall curves, latency breakdown).
- **Track M2:** [M2 Phase 13](M2_TRACKING_RULES/PHASE_13_RULE_TESTING_AND_REGRESSION.md) — Rule engine regression suite, false positive stress tests on negative footage, and MOTA tracking evaluation.
- **Track M3:** [M3 Phase 15](M3_FRONTEND/PHASE_15_FRONTEND_TESTING_AND_REGRESSION.md) — Component unit tests (Vitest) and end-to-end review flows (Playwright).
- **Track M4:** [M4 Phase 15](M4_INTEGRATION_BACKEND/PHASE_15_SYSTEM_TESTING_AND_REGRESSION.md) — Pytest suite covering all REST endpoints, WebSocket lifecycle, DB transactions, and 60-minute continuous pipeline soak test.
- **Shared Integration Milestone:** **M10 (Full System Testing Benchmark Achieved)**.

---

### Stage 7: Optimization, Hardening & Deployment (Week 11)
**Strategic Focus:** Runtime acceleration, graceful edge-case handling, and local containerized deployment.
- **Track M1:** [M1 Phase 09](M1_AI_DETECTION/PHASE_09_OPTIMIZATION_AND_PACKAGING.md) — Model optimization (ONNX / TensorRT export, FP16 half-precision inference) targeting $\ge 20\text{ FPS}$ on GPU.
- **Track M3:**
  - [M3 Phase 14](M3_FRONTEND/PHASE_14_RESPONSIVE_ACCESSIBILITY_AND_USABILITY.md) — WCAG 2.1 AA keyboard navigation, responsive viewports, and high-contrast alert styling.
  - [M3 Phase 16](M3_FRONTEND/PHASE_16_M3_FINAL_HANDOFF.md) — Production Vite build packaging, asset compression, and documentation handoff.
- **Track M4:**
  - [M4 Phase 16](M4_INTEGRATION_BACKEND/PHASE_16_DEPLOYMENT_AND_DEMO_SETUP.md) — `docker-compose.yml` local orchestration, database seeding scripts, and automated startup health checks.
  - [M4 Phase 17](M4_INTEGRATION_BACKEND/PHASE_17_M4_FINAL_HANDOFF.md) — Backend packaging, API schema export, and system runbooks.

---

### Stage 8: Demonstration, Academic Report & Viva Defense (Week 12)
**Strategic Focus:** Final academic deliverable synthesis, presentation rehearsal, and system freeze.
- **All Team Members:**
  - Collate cross-track metrics into the major project report (mAP, tracking accuracy, throughput FPS, latency).
  - Prepare pre-rendered 30-second evidence demonstration reels for all 6 violation rules as live backup.
  - Rehearse live demonstration: trigger rule violation in real-time, view WebSocket alert in M3 dashboard, scrub video evidence, and execute proctor review workflow.
- **Shared Integration Milestone:** **M11 (Demo-Ready Build & Defense Sign-Off)**.

---

## 4. Cross-Track Dependency Matrix

The table below maps inter-track dependencies, identifying the upstream producer, downstream consumer, formal contract, and fallback mock:

| Upstream Track & Phase | Downstream Track & Phase | Shared Interface / Contract | Required Artifact | Earliest Availability | Decoupled Fallback for Parallel Dev |
|---|---|---|---|---|---|
| **M1** [Phase 07](M1_AI_DETECTION/PHASE_07_DETECTION_OUTPUT_AND_M2_HANDOFF.md) | **M2** [Phase 01](M2_TRACKING_RULES/PHASE_01_SETUP_AND_DETECTION_ADAPTER.md) | Contract 1: `DetectionBatch` | `DetectionAdapter` class & generator | Week 2 (Pretrained) / Week 6 (Custom) | M1 `mock_detection_generator()` / pre-recorded JSON fixture |
| **M2** [Phase 05](M2_TRACKING_RULES/PHASE_05_RESTRICTED_ZONE_RULE.md), [Phase 06](M2_TRACKING_RULES/PHASE_06_FIRST_END_TO_END_RULE_INTEGRATION.md) | **M4** [Phase 08](M4_INTEGRATION_BACKEND/PHASE_08_VIOLATION_EVENT_INTEGRATION.md) | Contract 5: `PotentialViolationPayload` | Python callback / `POST /api/v1/internal/events` | Week 3 (Standalone) / Week 5 (Slice 1) | M2 `generate_mock_violation()` synthetic event generator |
| **M4** [Phase 04](M4_INTEGRATION_BACKEND/PHASE_04_API_LAYER_AND_DATA_ACCESS.md), [Phase 08](M4_INTEGRATION_BACKEND/PHASE_08_VIOLATION_EVENT_INTEGRATION.md), [Phase 09](M4_INTEGRATION_BACKEND/PHASE_09_EVIDENCE_STORAGE_AND_RETRIEVAL.md) | **M3** [Phase 06](M3_FRONTEND/PHASE_06_VIOLATION_HISTORY.md), [Phase 07](M3_FRONTEND/PHASE_07_VIOLATION_DETAILS_AND_EVIDENCE_VIEWER.md) | Contract 6 & 7: REST APIs, `/ws/alerts`, HTTP 206 Media | Running FastAPI server & media endpoints | Week 4 (Core) / Week 8 (Complete) | M3 `mockApi.ts` typed mock server & static fixture images |
| **M3** [Phase 08](M3_FRONTEND/PHASE_08_HUMAN_REVIEW_WORKFLOW.md) | **M4** [Phase 04](M4_INTEGRATION_BACKEND/PHASE_04_API_LAYER_AND_DATA_ACCESS.md) | Contract 8: Human Review Request | `PATCH /api/v1/violations/{id}/review` | Week 4 | Swagger UI / Postman collection |
| **M3** [Phase 10](M3_FRONTEND/PHASE_10_RULE_CONFIGURATION_UI.md) | **M4** [Phase 10](M4_INTEGRATION_BACKEND/PHASE_10_RULE_CONFIGURATION_BACKEND.md) | Zone Configuration Contract | `POST /api/v1/rules/zones` with $[0.0, 1.0]$ coords | Week 7 | Direct database SQL seeding |
| **M4** [Phase 10](M4_INTEGRATION_BACKEND/PHASE_10_RULE_CONFIGURATION_BACKEND.md) | **M2** [Phase 12](M2_TRACKING_RULES/PHASE_12_CONFIGURABLE_RULE_ENGINE.md) | Dynamic Rule Config Schema | `RuleEngineConfig` Pydantic models | Week 7 | Static `rules_config.json` local file |
| **M1** [Phase 05](M1_AI_DETECTION/PHASE_05_CUSTOM_MODEL_TRAINING.md) | **M4** [Phase 14](M4_INTEGRATION_BACKEND/PHASE_14_END_TO_END_PIPELINE_INTEGRATION.md) | Model Weights Artifact | `best.pt` custom weights file | Week 7 | Standard `yolov8n.pt` baseline weights |

---

## 5. Critical Path for Milestone 1 (Vertical Slice 1)

The critical path governs the minimum elapsed time required to achieve the first demonstrable end-to-end system:

```
[M0: Contract Freeze (W1)]
       │
       ├──────────────────────────────────────────┐
       ▼                                          ▼
[M1: Baseline YOLO (W2)]                  [M2: ByteTrack Engine (W2)]
       │                                          │
       ▼                                          │
[M1: Detection Adapter (W3)]                      │
       │                                          │
       └───────────────────┬──────────────────────┘
                           ▼
               [M2: Restricted-Zone Rule (W3)]
                           │
       ┌───────────────────┴──────────────────────┐
       │                                          │
       ▼                                          ▼
[M4: Database & Schema (W1-2)]             [M3: AppShell & Layout (W2)]
       │                                          │
       ▼                                          │
[M4: Ingestion & Cooldown (W3-4)]                 │
       │                                          │
       ▼                                          │
[M4: Evidence Clipping (W4)]                      │
       │                                          │
       └───────────────────┬──────────────────────┘
                           ▼
               [M3: Alert & Review UI (W4)]
                           │
                           ▼
          =======================================
          MILESTONE 1: VERTICAL SLICE 1 (W5)
          =======================================
```

**Key Takeaway:** Milestone 1 does **NOT** depend on custom model training (M1 Phase 05), secondary rules (M2 Phases 07–11), zone canvas editor (M3 Phase 10), or live RTSP integration. Keeping these features strictly off the critical path prevents pipeline stalls.

---

## 6. Cross-Track Risk Management & Mitigation

| Identified Cross-Track Risk | Potential Impact | Severity | Mitigation & Decoupled Fallback Strategy |
|---|---|---|---|
| **M1 Custom Dataset / Training Delay** | Cannot detect helmets or phones on custom footage. | High | **Pretrained Fallback:** Milestone 1 uses standard COCO `person` detection. Pipeline integration and UI review proceed unimpeded while M1 fine-tunes specialized classes. |
| **M2 Tracking Identity Switches in Dense Crowds** | Track fragmentations cause premature rule evaluation or missed dwell time. | Medium | **Spatial Dwell Fallback:** For restricted zones and crowds, evaluate zone occupancy using spatial centroid presence with temporal voting filters rather than requiring single continuous track ID. |
| **M4 Video Transcoding Latency on Laptops** | FFmpeg CPU encoding takes $> 10\text{s}$, delaying video clip readiness in UI. | Medium | **Two-Phase Evidence:** M4 dispatches keyframe JPEG immediately ($\le 200\text{ms}$) via WebSocket. Video clip transcodes asynchronously with `ultrafast` preset; M3 UI displays spinner until `CLIP_READY` event arrives. |
| **Campus Live RTSP Network Unavailability** | Live CCTV feeds stutter or disconnect during testing/viva. | High | **Recorded MP4 Fallback:** The entire system is architected around recorded MP4 video files as the primary testing medium. Live RTSP is an optional demonstration capability. |
| **Frontend-Backend API Schema Drift** | M3 frontend fails to render backend JSON responses. | High | **Contract Enforcement:** Both M3 and M4 derive their data models directly from Pydantic schemas in `MODULE_INTERFACE_CONTRACT.md` and `BACKEND_API_SPEC.md`. Automated unit tests validate JSON fixtures against schemas. |

---

## 7. Track Phase Reference Summary

The table below provides a quick lookup index of all 56 individual phase specifications across the repository:

| Module Track | Total Phases | Directory Path | Key Milestones & Handoffs |
|---|:---:|---|---|
| **M1 — AI Detection** | 9 | [M1 — AI Detection Track (`M1_AI_DETECTION/`)](M1_AI_DETECTION/) | Baseline YOLO (P03), Pipeline (P04), Custom Training (P05), Contract 1 Adapter (P07), ONNX (P09). |
| **M2 — Tracking / Rules** | 14 | [M2 — Tracking Rules Track (`M2_TRACKING_RULES/`)](M2_TRACKING_RULES/) | Adapter (P01), ByteTrack (P02), Spatial PIP (P04), Restricted Zone (P05), Slice 1 (P06), Rules 02–06 (P07–P11), Engine (P12). |
| **M3 — Frontend / UI** | 16 | [M3 — Frontend Track (`M3_FRONTEND/`)](M3_FRONTEND/) | Mocks (P01), Design (P02), Auth (P03), Dashboard (P04), Evidence (P07), Review (P08), Zone Canvas (P10), API Wire-up (P12). |
| **M4 — Backend / Systems (Vaibhav)** | 17 | [M4 — Integration & Backend Track (`M4_INTEGRATION_BACKEND/`)](M4_INTEGRATION_BACKEND/) | FastAPI (P02), SQLite (P03), Auth (P05), Ingestion (P07), Events (P08), Evidence (P09), E2E Slice (P12–14), Docker (P16). |
