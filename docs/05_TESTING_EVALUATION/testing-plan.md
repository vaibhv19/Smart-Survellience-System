# System Testing & Quality Assurance Plan

**Project Title:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Document ID:** `TESTING_PLAN.md`  
**Status:** Authoritative System Testing Specification  
**Version:** 2.0.0  
**Target Horizon:** 12-Week Academic Semester Major Project  
**Quality & Integration Lead:** Vaibhav — M4: Integration / Backend / System Engineer  
**Parent Specifications & References:**
- [Product Requirements Document (`PRD.md`)](../01_PROJECT_PLANNING/PRD.md)
- [System Architecture Specification (`SYSTEM_ARCHITECTURE.md`)](../01_PROJECT_PLANNING/SYSTEM_ARCHITECTURE.md)
- [Technology Stack Specification (`TECH_STACK.md`)](../01_PROJECT_PLANNING/TECH_STACK.md)
- [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](../02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md)
- [Database Schema Specification (`DATABASE_SCHEMA.md`)](../02_TECHNICAL_SPECIFICATIONS/DATABASE_SCHEMA.md)
- [Backend API Specification (`BACKEND_API_SPEC.md`)](../02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md)
- [Frontend Specification (`FRONTEND_SPEC.md`)](../02_TECHNICAL_SPECIFICATIONS/FRONTEND_SPEC.md)
- [Evidence & Alerting Specification (`EVIDENCE_ALERTING_SPEC.md`)](../02_TECHNICAL_SPECIFICATIONS/EVIDENCE_ALERTING_SPEC.md)
- [Master Timeline (`00_MASTER_TIMELINE.md`)](../04_IMPLEMENTATION_PLAN/00_MASTER_TIMELINE.md)
- [Definition of Done (`DEFINITION_OF_DONE.md`)](../06_TEAM_MANAGEMENT/DEFINITION_OF_DONE.md)

---

## 1. Testing Philosophy

The testing strategy for this AI-based educational surveillance system is grounded in four fundamental engineering principles:

1. **Specification-First & Contract-Driven:** Every test verifies explicit boundaries defined in [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](../02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md). Subsystems must pass unit schema verification before attempting cross-module execution.
2. **Early Vertical Integration ("Walking Skeleton"):** Rather than waiting for all computer vision models and full-featured UI views to be finalized, the team validates a complete end-to-end slice (Milestone 1 Core: Restricted-Area Entry Violation) by Week 5 using recorded benchmark video.
3. **Decoupled Development via Typed Test Fixtures:** Engineers must be able to develop and test their modules independently. M1 provides synthetic detection fixtures for M2; M2 provides synthetic potential violation event payloads for M4; M4 provides typed mock REST/WebSocket responses for M3.
4. **Zero Fabricated Test Results:** Test cases specify exact inputs, execution steps, measurement methods, and expected criteria. Actual performance values (e.g. FPS, latency, detection accuracy) are strictly recorded after empirical test execution on physical hardware, never pre-populated.

---

## 2. Testing Levels

To ensure defects are isolated to their originating subsystem before polluting the master pipeline runner, testing is partitioned into five distinct, non-overlapping levels:

```
┌─────────────────────────────────────────────────────────────┐
│ Level 5: Acceptance & Evaluator Demo Readiness Testing     │
├─────────────────────────────────────────────────────────────┤
│ Level 4: Full System End-to-End (E2E) Pipeline Testing      │
├─────────────────────────────────────────────────────────────┤
│ Level 3: Cross-Module Integration Contract Testing          │
├─────────────────────────────────────────────────────────────┤
│ Level 2: Subsystem Module-Level Functional Testing          │
├─────────────────────────────────────────────────────────────┤
│ Level 1: Isolated Unit & Mathematical Component Testing     │
└─────────────────────────────────────────────────────────────┘
```

### 2.1 Level 1: Unit Test
- **Definition:** Tests a small, isolated function, class, mathematical formula, or UI component without external dependencies, network calls, or disk I/O.
- **Examples:** Point-in-polygon ray-casting algorithm, bounding box coordinate normalization validator, password hashing utility, JWT expiration validator, React status badge component.

### 2.2 Level 2: Module Test
- **Definition:** Tests a single engineer's subsystem as an integrated functional unit using local test doubles, mocks, or synthetic stubs.
- **Examples:** M1 running YOLO inference over a static batch of 10 JPEG images; M2 running ByteTrack over a pre-recorded sequence of bounding boxes; M3 navigating through the dashboard using `mockApi.ts`; M4 executing CRUD operations against an in-memory SQLite database.

### 2.3 Level 3: Integration Test
- **Definition:** Tests the live data exchange and communication protocol between two adjacent modules across a defined contract boundary.
- **Examples:** M1 `DetectionAdapter` passing `DetectionBatch` in-memory to M2 `DetectionInputAdapter` (Contract 1); M2 dispatching `PotentialViolationPayload` to M4 event ingestion queue (Contract 5); M3 Axios client fetching incidents from M4 FastAPI REST API (Contract 6).

### 2.4 Level 4: End-to-End (E2E) Test
- **Definition:** Tests the unbroken multi-threaded pipeline from raw video input decoding through perception, tracking, rule evaluation, event generation, video evidence clipping, database persistence, real-time WebSocket alert dispatch, and UI rendering.
- **Examples:** Running `pipeline_runner.py` on `corridor_test_01.mp4`, generating a restricted zone violation, and inspecting the alert in the running React web dashboard.

### 2.5 Level 5: Acceptance Test
- **Definition:** Validates that the fully assembled system satisfies the operational requirements, human review workflows, and ethical non-punitive safeguards defined in the project PRD.
- **Examples:** An authorized proctor logs into the dashboard, inspects flagged potential violations, reviews the 10-second video evidence clip, inputs mandatory review notes, and marks the incident `CONFIRMED` or `DISMISSED`.

---

## 3. Team Testing Ownership

Testing is a shared engineering responsibility across the entire 4-person team. While **Vaibhav (M4)** coordinates integration testing, repository test suites, and system-level test runners, each engineer owns the verification of their primary module:

| Team Role | Engineer | Primary Testing Domain | Key Test Responsibilities |
|---|---|---|---|
| **M1** | AI / Detection Engineer | Perception Subsystem | Model inference latency, bounding box coordinate normalization ($[0.0, 1.0]$), test-split precision/recall/mAP, empty-frame handling, Contract 1 serialization. |
| **M2** | Tracking / Rules Engineer | Temporal & Rule Engine | ByteTrack trajectory continuity, Kalman filter state math, spatial associations (phone-to-person, helmet-to-rider), rule state machines, dwell timers, Contract 5 event schema. |
| **M3** | Frontend Engineer | Web Dashboard Application | React component rendering, AppShell navigation, interactive Canvas Zone Editor coordinate normalization, video evidence player scrubbing, role-based UI guards, loading/error states. |
| **M4** | Integration & Backend Engineer (Vaibhav) | Backend, Database, Pipeline & E2E | FastAPI REST endpoints, SQLite WAL database transactions, JWT authentication & RBAC guards, asynchronous evidence video clipping (FFmpeg), WebSocket broadcasts, master pipeline orchestration, system regression suite. |

> [!IMPORTANT]
> **Anti-Bottleneck Policy:** Vaibhav is not expected to personally execute or write all tests across the project. Each member must provide passing unit and module tests with their Pull Request before Vaibhav integrates it into the master pipeline runner.

---

## 4. Test Environments

The team maintains three standardized test environments to ensure consistency between development, automated testing, and presentation demonstration:

### 4.1 Local Development Environment (Mock Mode)
- **Purpose:** Fast, isolated feature development without requiring live camera hardware or heavy GPU resources.
- **Configuration:** Python 3.10+ virtual environment (`venv`), Node.js 18+ for Vite/React, SQLite local file database (`surveillance_dev.db`), and synthetic mock data generators (`mock_detection_generator()`, `generate_mock_violation()`, `mockApi.ts`).

### 4.2 Automated Integration Test Environment
- **Purpose:** Deterministic execution of unit, contract, and regression test suites via `pytest` and `vitest`.
- **Configuration:** Headless execution, in-memory SQLite database (`sqlite:///:memory:`), mock video fixtures, pre-recorded detection JSON sequences, and deterministic random seeds (`SEED = 42`).

### 4.3 Staged Physical Hardware Environment (Benchmark & Demo Mode)
- **Purpose:** True end-to-end performance benchmarking and evaluator demonstration.
- **Target Hardware Specifications:**
  - **Primary GPU Target:** NVIDIA GeForce RTX 3050 / 3060 / 4060 (Laptop or Desktop), 4 GB–8 GB VRAM, CUDA 11.8 / 12.x, PyTorch with cuDNN.
  - **CPU Fallback Target:** Modern 8-core CPU (Intel Core i5/i7 11th+ Gen or AMD Ryzen 5000+), 16 GB System RAM, frame-skipping policy enabled (every 2nd or 3rd frame processed).
  - **Storage:** NVMe SSD with at least 15 GB available space for temporary video evidence buffers and SQLite WAL logs.

---

## 5. Test Data & Fixtures Strategy

Testing computer vision and surveillance rules requires diverse, ethically curated test datasets. Under no circumstances should unvetted or non-consensual footage be introduced.

### 5.1 Test Video Clip Categories
The team creates and maintains a local library of standard benchmark video clips stored in `data/benchmark_videos/` (excluded from Git, managed via shared cloud storage):

| Clip Identifier | Scenario Description | Primary Target Evaluation | Duration |
|---|---|---|---|
| `normal_walking_01.mp4` | Students walking down corridor during passing period; normal speed, no restricted zones entered. | Negative control; validates zero false positive alerts. | 30s |
| `corridor_test_01.mp4` | Single student walks down hallway, enters marked server room polygon, and stays stationary. | **Milestone 1 Core:** Validates Restricted-Zone Rule 01 trigger at $\ge 2.0\text{s}$. | 20s |
| `phone_classroom_01.mp4` | Student seated in study desk holding mobile phone to ear / texting continuously for 5 seconds. | Validates Rule 02 upper-body phone association and 3.0s dwell persistence. | 25s |
| `helmet_gate_pos_01.mp4` | Two-wheeler enters campus gate; rider is wearing standard safety helmet. | Validates helmet detection and negative violation outcome (compliant). | 15s |
| `helmet_gate_neg_01.mp4` | Two-wheeler enters campus gate; rider is bareheaded (no helmet). | Validates Rule 03 no-helmet detection and event trigger at $\ge 1.0\text{s}$. | 15s |
| `crowd_hallway_01.mp4` | Group of 6 students congregating in a designated hallway junction for over 6 seconds. | Validates Rule 04 spatial polygon counting ($N \ge 4$) and 5.0s dwell timer. | 30s |
| `tripwire_boundary_01.mp4`| Individual climbs/steps across designated boundary tripwire in unauthorized direction. | Validates Rule 05 directional line crossing cross-product vector math. | 15s |
| `rapid_movement_01.mp4` | Individual running rapidly down restricted corridor towards exit. | Validates Rule 06 pixel-centroid velocity threshold exceeding baseline. | 15s |
| `occlusion_stress_01.mp4` | Two students cross paths; one completely occludes the other for 15 frames. | Validates ByteTrack Kalman coasting and track ID preservation. | 20s |
| `lighting_stress_01.mp4` | Corridor with sudden overhead lighting switch or strong evening backlighting. | Validates detector robustness and confidence calibration under glare/shadows. | 30s |

### 5.2 Synthetic Unit Fixtures
To test downstream modules without video decoding overhead, the following mock fixtures are committed to the codebase under `tests/fixtures/`:
1. `mock_detections_corridor.json`: Monotonically timestamped bounding boxes conforming to Contract 1 (`DetectionBatch`).
2. `mock_potential_violation.json`: Validated incident event payload conforming to Contract 5 (`PotentialViolationPayload`).
3. `mock_zones_config.json`: Standard normalized polygon vertices for test cameras (`CAM_01` server room, `CAM_02` classroom zone).

### 5.3 Privacy & Data Governance During Testing
- All campus test footage must be recorded with consensual student volunteers in public educational areas (corridors, building entry gates, computer labs).
- Raw test videos must be stored locally in `data/` and on encrypted team cloud storage; **never** committed to public GitHub repositories.
- Facial identities are treated as non-target data; detection models are trained strictly for object classes (`person`, `phone`, `helmet`, `motorcycle`), with zero facial recognition capabilities.

---

## 6. Unit Testing Specifications

Unit tests run in seconds and provide the first line of defense against logic bugs.

### 6.1 M1: Perception Unit Tests (`services/detection/tests/`)
- `test_coordinates_normalized()`: Verifies that bounding box coordinates $x_{min}, y_{min}, x_{max}, y_{max}$ strictly satisfy $0.0 \le val \le 1.0$.
- `test_box_geometry_validity()`: Asserts that $x_{min} < x_{max}$ and $y_{min} < y_{max}$; flags inverted coordinates.
- `test_empty_frame_handling()`: Supplies a black frame ($640 \times 640 \times 3$ zeros); asserts that `detector.process_frame()` returns an empty `DetectionBatch` ($N=0$) without crashing.
- `test_confidence_thresholding()`: Feeds predictions with confidence scores from $0.1$ to $0.9$; asserts that detections below `conf_threshold = 0.40` are discarded.
- `test_unsupported_class_filtering()`: Injects synthetic COCO classes (e.g. `dog`, `bottle`); confirms only target classes are emitted.

### 6.2 M2: Tracking & Spatial Math Unit Tests (`services/tracking/tests/`)
- `test_point_in_polygon_interior()`: Tests standard internal coordinates against a concave 5-vertex polygon; asserts result is `True`.
- `test_point_in_polygon_exterior()`: Tests points clearly outside the polygon bounds; asserts result is `False`.
- `test_point_in_polygon_edge_and_vertex()`: Tests boundary conditions (coordinates precisely on polygon edges or vertices); verifies deterministic ray-crossing handling.
- `test_dwell_time_accumulation()`: Simulates 60 frames at 30 FPS inside a zone; verifies dwell timer registers exactly $2.0\text{s}$.
- `test_tripwire_directional_crossing()`: Simulates a track moving from $(0.2, 0.4)$ to $(0.2, 0.6)$ across line $y = 0.5$; asserts directional vector cross product correctly triggers on authorized vs. unauthorized vector headings.
- `test_spatial_association_iou()`: Tests bounding box overlap calculation between person upper body and detected cell phone; validates IoU $\ge 0.15$ or centroid distance threshold.

### 6.3 M3: Frontend Component Unit Tests (`frontend/tests/unit/`)
- `test_badge_color_mapping()`: Asserts `StatusBadge` renders yellow for `PENDING_REVIEW`, red for `CONFIRMED`, and green for `DISMISSED`.
- `test_coordinate_normalization_converter()`: Verifies that HTML5 canvas pixel clicks on an $800 \times 450$ element correctly convert to normalized coordinates $[0.0, 1.0]$.
- `test_empty_state_rendering()`: Mounts `ViolationHistoryTable` with an empty array; verifies clear display of *"No incidents recorded for this filter criteria"*.
- `test_error_boundary_fallback()`: Simulates an unhandled rendering crash; asserts the application renders a recoverable error alert instead of a blank screen.

### 6.4 M4: Backend & Database Unit Tests (`backend/tests/unit/`)
- `test_password_hashing()`: Verifies bcrypt generates distinct salted hashes for identical passwords; confirms `verify_password()` works accurately.
- `test_jwt_generation_and_decode()`: Generates access token; asserts user ID and role are correctly extracted; verifies token with past `exp` raises `HTTPException(401)`.
- `test_deduplication_cooldown_filter()`: Injects 5 identical violation payloads for `track_id = 101` on `CAM_01` within a 10-second window; asserts only 1 database entry is created.
- `test_partial_content_header_parser()`: Sends header `Range: bytes=0-1023`; asserts response contains `Content-Range: bytes 0-1023/1048576` and HTTP status code `206`.

---

## 7. Module-Level Testing Specifications

Module testing validates complete subsystem pipelines in isolation before wiring inter-module adapters:

### 7.1 M1 Perception Subsystem Smoke Test
```bash
python scripts/test_m1_perception_standalone.py --weights models/yolov8n.pt --source data/benchmark_videos/normal_walking_01.mp4 --fps-target 20
```
- **Assertions:** Decodes video without errors, emits valid `DetectionBatch` instances for all frames, achieves sustained $\ge 15\text{ FPS}$ on GPU (or $\ge 8\text{ FPS}$ on CPU), and terminates cleanly with zero CUDA memory leaks.

### 7.2 M2 Tracking & Rule Engine Standalone Test
```bash
python scripts/test_m2_rules_standalone.py --detections tests/fixtures/mock_detections_corridor.json --rules-config config/rules.json
```
- **Assertions:** Ingests serialized detection batch, initializes ByteTrack tracker, assigns persistent track IDs, accumulates zone dwell times, and outputs a valid `PotentialViolationPayload` when dwell threshold is exceeded.

### 7.3 M3 Frontend Mock Dashboard Test
```bash
cd frontend && npm run test:mock-e2e
```
- **Assertions:** Launches Vite dev server with `VITE_USE_MOCK_API=true`, loads 8 standard navigation views, validates simulated WebSocket incident banners appear dynamically, and verifies evidence scrubbing video player loads without network dependencies.

### 7.4 M4 Backend Standalone Test
```bash
pytest backend/tests/test_backend_standalone.py -v
```
- **Assertions:** Initializes SQLite WAL database, applies Alembic migrations, starts Uvicorn ASGI server in test mode, executes complete CRUD cycles for `/api/v1/cameras` and `/api/v1/violations`, and validates token-based authentication.

---

## 8. Integration Testing & Contract Validation

Integration tests verify that data passed between modules adheres strictly to [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](../02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md):

```
[M1: DetectionBatch] ────▶ [M2: Tracking & Rules] ────▶ [M4: PotentialViolationPayload]
    (Contract 1)                                            (Contract 5)
                                                                 │
                                                                 ▼
[M3: Review Action] ◀──── [M3: REST & WebSockets] ◀─── [M4: Backend Ingestion]
    (Contract 8)             (Contracts 6 & 7)
```

### 8.1 Integration Test Matrix

| Test ID | Contract Interface | Sender | Receiver | Test Methodology & Verification Criteria |
|---|---|---|---|---|
| **INT-01** | Contract 1: `DetectionBatch` | M1 `DetectionAdapter` | M2 `DetectionInputAdapter` | In-memory stream of 300 frames. Asserts zero NumPy tensor leakage, bounding boxes correctly clamped to $[0.0, 1.0]$, and valid presentation timestamps (`pts_ms`). |
| **INT-02** | Contract 5: `PotentialViolationPayload` | M2 `RuleEngine` | M4 `EventIngestionService` | M2 fires violation event; M4 validates Pydantic schema, applies cooldown check, commits violation record, and triggers evidence capture within $\le 50\text{ms}$. |
| **INT-03** | Contract 6: REST API Schemas | M4 FastAPI Endpoints | M3 Axios Client | Automated schema validation testing all 13 REST endpoints. Verifies response JSON models match TypeScript DTO interfaces in `frontend/src/types/api.ts`. |
| **INT-04** | Contract 7: WebSocket Alert Stream | M4 WebSocket Broadcast | M3 `useAlertWebSocket` Hook | M4 publishes `NEW_INCIDENT` packet to `/ws/alerts`; M3 receives payload and triggers visual alert toast within $\le 500\text{ms}$ without page refresh. |
| **INT-05** | Contract 8: Human Review Audit | M3 Adjudication Modal | M4 Review Endpoint | M3 sends `PATCH /api/v1/violations/{id}/review` with status `CONFIRMED` and mandatory notes; M4 updates record, appends audit log, and increments analytics counter. |

---

## 9. End-to-End Pipeline Testing (The Walking Skeleton)

The **First End-to-End Walking Skeleton** serves as the primary technical gate for **Milestone 1 Core (Week 5)**. It tests the complete physical dataflow from recorded video to human adjudication:

```
Recorded Video File: 'corridor_test_01.mp4'
         │
         ▼ (M1 Frame Decoding & Preprocessing)
Letterboxed RGB Array (640x640)
         │
         ▼ (M1 YOLO Person Detector)
DetectionBatch (person bounding box at [x1, y1, x2, y2])
         │
         ▼ (M2 ByteTrack Multi-Object Tracker)
EntityTrack (persistent track_id = 1, trajectory history buffer)
         │
         ▼ (M2 Restricted-Zone Ray-Casting Rule)
Zone Containment Verified -> Dwell Time >= 2.0s Threshold Reached
         │
         ▼ (M2 Serialization)
PotentialViolationPayload (status = PENDING_REVIEW, rule_id = "RULE_RESTRICTED_ZONE")
         │
         ▼ (M4 System Ingestion & Asynchronous Worker)
Database Record Created (id = 1) -> Keyframe Captured -> FFmpeg Extracts 10s MP4 Clip
         │
         ▼ (M4 WebSocket Service)
Broadcast 'NEW_INCIDENT' over /ws/alerts
         │
         ▼ (M3 Web Dashboard)
Real-time Alert Banner Pops Up -> Operator Clicks 'Inspect'
         │
         ▼ (M3 Evidence Viewer)
Synchronized Keyframe & 10s MP4 Video Scrubbing Player
         │
         ▼ (M3 Human Review Action)
Proctor selects 'CONFIRMED', enters "Unauthorized access to server room", clicks Submit
         │
         ▼ (M4 Review Endpoint)
Violation status updated to 'CONFIRMED' -> Review audit log persisted -> Analytics refreshed
```

### 9.1 Milestone 1 Pass / Fail Acceptance Criteria:
1. Continuous pipeline execution completes without unhandled exceptions, memory crashes, or thread deadlocks.
2. System produces exactly one violation event when the student dwells inside the restricted polygon for $\ge 2.0\text{s}$.
3. Evidence JPEG keyframe is successfully captured and served via `/api/v1/evidence/keyframes/{filename}`.
4. 10-second H.264 MP4 evidence clip ($-3\text{s}$ to $+7\text{s}$) is generated, stored, and streams smoothly with byte-range headers.
5. Real-time WebSocket notification displays on the frontend within $\le 3.0\text{s}$ of physical dwell condition satisfaction.
6. The human proctor successfully reviews the incident and transitions status to `CONFIRMED`.

---

## 10. Rule-Specific Testing Specifications

For each of the six safety rules, four concrete operational cases must be executed:

```
┌─────────────────┐   ┌─────────────────┐   ┌─────────────────┐   ┌─────────────────┐
│   Normal Case   │   │ Violation Case  │   │ Borderline Case │   │ False-Positive  │
│  (No Trigger)   │   │(Correct Trigger)│   │ (Debounce Test) │   │ (Negative Pass) │
└─────────────────┘   └─────────────────┘   └─────────────────┘   └─────────────────┘
```

### 10.1 Rule 01: Restricted-Area Entry Violation
- **Target Policy:** Detects unauthorized human presence inside a user-defined polygon for $\ge 2.0\text{s}$.
- **Test Scenarios:**
  - *Normal Case:* Student walks down hallway along corridor path, completely outside restricted room polygon. (Expected: Zero events).
  - *Violation Case:* Student enters server room polygon and remains stationary for $3.5\text{s}$. (Expected: Potential violation emitted at $t = 2.0\text{s}$; keyframe and clip recorded).
  - *Borderline Case:* Student steps one foot into the polygon boundary for $1.2\text{s}$ and exits immediately. (Expected: Timer resets; zero events emitted).
  - *False-Positive Test:* Student walks past the outside edge of the polygon glass wall; shadow projects into the polygon. (Expected: Bottom-center centroid $(x_{mid}, y_{max})$ is outside polygon; zero events emitted).
- **Persistence Behavior:** Debounce cooldown prevents re-triggering on the same `track_id` for 30 seconds.

### 10.2 Rule 02: Unauthorized Mobile Phone Usage
- **Target Policy:** Detects phone held to ear or sustained texting posture in designated quiet/academic study areas for $\ge 3.0\text{s}$.
- **Test Scenarios:**
  - *Normal Case:* Student seated at desk reading a textbook with empty hands. (Expected: Zero events).
  - *Violation Case:* Student brings mobile phone to ear level and maintains position for $4.0\text{s}$. (Expected: Spatial association links phone box to person upper-body; violation emitted at $t = 3.0\text{s}$).
  - *Borderline Case:* Student pulls phone out of pocket to glance at time for $1.5\text{s}$ and puts it away. (Expected: Dwell threshold not reached; zero events emitted).
  - *False-Positive Test:* Student scratches ear or holds a black rectangular pencil case to their ear. (Expected: Object detector correctly classifies object as non-phone or low confidence; zero events emitted).

### 10.3 Rule 03: Campus Two-Wheeler No-Helmet Violation
- **Target Policy:** Detects riders operating two-wheelers through campus entry gates without a safety helmet for $\ge 1.0\text{s}$.
- **Test Scenarios:**
  - *Normal Case:* Motorcyclist rides through gate wearing full-face or standard open helmet. (Expected: Spatial association detects `motorcycle` + `person` + `helmet`; compliant, zero events).
  - *Violation Case:* Motorcyclist rides through gate bareheaded. (Expected: Spatial association detects `motorcycle` + `person` with no helmet detected in head zone for $\ge 1.0\text{s}$; violation emitted).
  - *Borderline Case:* Cyclist on non-motorized bicycle rides past without helmet. (Expected: Class filtering confirms vehicle is bicycle, not motorcycle; rule ignored if restricted to two-wheelers, or flagged depending on zone policy).
  - *False-Positive Test:* Rider wearing a dark turban, thick black winter beanie, or hooded jacket. (Expected: Model evaluated for classification reliability; documented as a known edge case if flagged, reviewable by proctor).

### 10.4 Rule 04: Unauthorized Crowd Gathering
- **Target Policy:** Detects gathering of $\ge N$ individuals (default $N=4$) congregating within a defined spatial zone for $\ge 5.0\text{s}$.
- **Test Scenarios:**
  - *Normal Case:* 2 students standing and talking in corridor junction. (Expected: Headcount $2 < 4$; zero events).
  - *Violation Case:* 5 students gather in corridor junction and remain for $7.0\text{s}$. (Expected: Headcount $\ge 4$ persists $> 5.0\text{s}$; crowd gathering violation emitted).
  - *Borderline Case:* 6 students walk past each other in opposite directions; headcount reaches 5 for $2.0\text{s}$ while passing, then drops to 2. (Expected: Dwell timer resets before $5.0\text{s}$; zero events emitted).
  - *False-Positive Test:* Static classroom desks or posters misdetected as multiple people. (Expected: High detection confidence threshold prevents phantom crowd clusters).

### 10.5 Rule 05: Directional Boundary Line Crossing (Tripwire)
- **Target Policy:** Detects crossing of a virtual tripwire line $(A, B)$ in an unauthorized direction (e.g. exit-only door used as entrance).
- **Test Scenarios:**
  - *Normal Case:* Student walks through door in authorized direction (Vector $A \to B \to C$). (Expected: Directional cross-product verifies authorized heading; zero events).
  - *Violation Case:* Individual steps through door in reverse, unauthorized heading. (Expected: 2D line segment intersection detected with opposite vector sign; instant violation emitted).
  - *Borderline Case:* Student walks up to line, hesitates, touches boundary without traversing, and walks back. (Expected: Trajectory segment does not cross line; zero events).
  - *False-Positive Test:* Person standing stationary near line; tracker bounding box jiggles slightly across line coordinates. (Expected: Displacements smaller than minimum trajectory threshold are suppressed).

### 10.6 Rule 06: Rapid Movement / Running in Sensitive Corridors
- **Target Policy:** Detects unusually rapid transit along quiet academic hospital/library corridors based on smoothed image-space pixel centroid velocity exceeding configured thresholds.
- **Test Scenarios:**
  - *Normal Case:* Students walking at standard transit pace ($\approx 1.2\text{ m/s}$, normal pixel delta). (Expected: Velocity below threshold; zero events).
  - *Violation Case:* Student sprints down hallway at high speed. (Expected: Smoothed 5-frame pixel centroid displacement exceeds threshold; violation emitted).
  - *Borderline Case:* Student takes 2 quick steps to catch an elevator, then returns to walking. (Expected: Short-duration spike filtered out by rolling average; zero events).
  - *False-Positive Test:* Person walks very close to foreground camera (perspective makes angular speed appear artificially high). (Expected: Perspective scaling compensation applied or documented as camera geometry constraint).

---

## 11. Backend, API, Database & Security Testing

### 11.1 REST API & WebSocket Testing (`backend/tests/api/`)
- **HTTP Status Code Verification:** Verifies correct response codes across all endpoints: `200 OK`, `201 Created`, `206 Partial Content`, `400 Bad Request`, `401 Unauthorized`, `403 Forbidden`, `404 Not Found`, and `422 Unprocessable Entity`.
- **Pagination & Query Filters:** Tests `/api/v1/violations` with query parameters `?camera_id=CAM_01&rule_type=RESTRICTED_ZONE&status=PENDING_REVIEW&page=1&limit=20`. Asserts paginated envelope matches schema.
- **WebSocket Reconnection & Heartbeat:** Simulates abrupt network drop during alert broadcast; verifies server handles disconnected socket cleanly without thread leaks.

### 11.2 Database & Persistence Testing
- **SQLite WAL Mode Concurrency:** Tests 10 concurrent threads simultaneously reading violation history while an asynchronous worker writes new incidents; confirms zero `database is locked` exceptions.
- **Foreign Key Cascade Integrity:** Deleting a camera record with child violations: verifies behavior conforms to `ON DELETE RESTRICT` or `ON DELETE CASCADE` schema rules.

### 11.3 Authentication & RBAC Endpoint Security
- **Role Enforcement:**
  - `Admin` role can create/update camera configurations and rule polygons.
  - `Operator` role can inspect incidents and submit reviews, but receives `403 Forbidden` on camera creation.
  - `Auditor` role has strictly read-only access.
- **Token Tampering:** Modifying token payload signature; asserts immediate `401 Unauthorized` rejection.

---

## 12. Frontend Web Application Testing

Frontend test suites verify responsiveness, accessibility, and robust handling of network anomalies:

### 12.1 Interactive Zone Canvas Editor Testing
- User draws a 4-vertex polygon on the HTML5 canvas over a reference snapshot.
- Verifies normalized coordinate output $[(x_1, y_1), \dots, (x_4, y_4)]$ accurately corresponds to click positions.
- Verifies that self-intersecting polygons or polygons with $< 3$ vertices display clear validation warnings and disable the "Save" button.

### 12.2 Dual-Media Evidence Viewer Testing
- Verifies that navigating to `/incidents/:id` loads both the annotated high-resolution JPEG keyframe and the 10-second MP4 evidence player.
- Tests keyboard frame-stepping controls ($\pm 1$ frame via arrow keys).
- Verifies video scrubber smoothly seeks across byte-range chunks without player freeze.

### 12.3 Resilient Error & Empty State Testing
- **Backend Disconnected:** UI renders top alert banner: *"Backend API unreachable. Retrying connection..."*.
- **Camera Stream Offline:** Camera grid card replaces black box with clean placeholder: *"Camera stream offline — Check RTSP connection"*.
- **Empty Incident Log:** Clean visual graphic with explanatory prompt.

---

## 13. System Failure & Chaos Recovery Testing

Surveillance systems operate continuously; unhandled exceptions must not terminate the video processing pipeline. The following failure injection tests are executed:

| Failure Mode | Injection Technique | Expected System Recovery Behavior | Verification Metric |
|---|---|---|---|
| **Corrupted Video Frame** | Injected non-decodable byte sequence into test MP4. | Pipeline catches OpenCV decode error, logs warning, skips frame, and resumes processing. | Master pipeline runner does not crash; frame drop counter increments. |
| **Tracker Loss (Occlusion)** | Injected 10 consecutive frames where person detector emits no bounding boxes. | ByteTrack maintains track state in `Lost` mode using Kalman prediction; re-identifies track upon reappearance. | Track ID preserved after occlusion without spawning new entity ID. |
| **Camera RTSP Disconnect** | Terminated RTSP simulation process abruptly. | Ingestion thread enters reconnection loop with exponential backoff (1s, 2s, 4s... up to 30s); UI displays offline status. | Reconnects automatically when feed resumes without restarting application. |
| **Malformed Ingestion Payload** | Injected Contract 5 JSON payload with negative coordinates and missing `rule_id`. | Backend Pydantic validation rejects payload with HTTP 422; writes payload to `dead_letter_events.log`. | Database remains clean; valid pipeline events continue processing unaffected. |
| **FFmpeg Clipping Failure** | Temporarily simulated full disk or missing H.264 encoder. | Keyframe JPEG is preserved; database records incident with `video_clip_url = null`; logs detailed alert. | Incident remains reviewable via high-resolution keyframe; UI handles missing video gracefully. |
| **Database Lock Contention** | Simulated prolonged transaction lock on SQLite file. | Event worker buffers violation payload in memory queue; retries write up to 5 times before failing over. | Zero dropped violation incidents during brief database contention. |

---

## 14. Performance & Resource Benchmarking

Performance tests evaluate latency, throughput, and hardware resource utilization.

> [!NOTE]
> In accordance with academic audit rules, all quantitative values below represent measurable targets. **Actual measured numbers will be recorded during implementation testing on physical target machines.**

| Performance Metric | Target Engineering Threshold | Acceptable Project Baseline | Measurement Method |
|---|---|---|---|
| **Inference Latency (YOLOv8)** | $\le 35\text{ms}$ per frame | $\le 65\text{ms}$ per frame | Measured via CUDA event timer over 1,000 frames. |
| **Pipeline Throughput (GPU)** | $\ge 20\text{ FPS}$ | $\ge 15\text{ FPS}$ | Frame rate processed by `pipeline_runner.py` on NVIDIA RTX GPU. |
| **Pipeline Throughput (CPU Fallback)**| $\ge 10\text{ FPS}$ (frame striding) | $\ge 6\text{ FPS}$ | Processed on 8-core CPU with frame striding (process 1 in every 3 frames). |
| **Tracking Latency (ByteTrack)** | $\le 10\text{ms}$ per frame | $\le 20\text{ms}$ per frame | Measured in M2 tracking engine for 10 active tracks. |
| **Rule Engine Evaluation Latency** | $\le 5\text{ms}$ per frame | $\le 15\text{ms}$ per frame | Evaluation time for 6 active rules across all tracks. |
| **Keyframe Capture Latency** | $\le 150\text{ms}$ | $\le 400\text{ms}$ | Delta from rule trigger to JPEG written to disk. |
| **10s Clip Transcoding Time** | $\le 4.0\text{s}$ | $\le 8.0\text{s}$ | Time for FFmpeg subprocess to extract, encode, and flush MP4 clip. |
| **End-to-End Notification Latency** | $\le 2.0\text{s}$ | $\le 3.5\text{s}$ | Physical dwell satisfaction to M3 UI alert banner pop-up. |
| **REST API Response Time (p95)** | $\le 50\text{ms}$ | $\le 150\text{ms}$ | Measured over 500 requests to `/api/v1/violations`. |
| **System Memory Footprint** | $\le 4\text{ GB}$ System RAM / $\le 3\text{ GB}$ VRAM | $\le 6\text{ GB}$ System RAM | Measured during 60-minute continuous processing run. |

---

## 15. Regression Testing Strategy

Regression testing ensures that fixes or enhancements added to one module do not silently break existing capabilities.

### 15.1 When Regression Tests Must Be Executed
1. After fine-tuning or retraining YOLO weights (M1).
2. After modifying tracking association thresholds or rule state logic (M2).
3. After applying database migrations or modifying REST/WebSocket endpoints (M4).
4. After updating frontend API clients or UI component hierarchies (M3).
5. Prior to every major Milestone Release (Milestones M0, M3, M8, M9, M10, M11).

### 15.2 The Minimum Viable Regression Suite
The minimum regression suite consists of 6 automated commands that must all pass with zero errors:

```bash
# 1. Run all backend & API unit/integration tests
pytest backend/tests/ -v

# 2. Run tracking & rule engine mathematical regression tests
pytest services/tracking/tests/ -v

# 3. Run AI perception coordinate & adapter regression tests
pytest services/detection/tests/ -v

# 4. Run frontend component tests
cd frontend && npm run test:unit

# 5. Execute Walking Skeleton end-to-end integration test
python scripts/run_e2e_pipeline_test.py --video data/benchmark_videos/corridor_test_01.mp4 --rule RESTRICTED_ZONE

# 6. Execute Negative Control regression test (assert 0 false alarms)
python scripts/run_e2e_pipeline_test.py --video data/benchmark_videos/normal_walking_01.mp4 --expect-zero-violations
```

---

## 16. Standard Bug Reporting Protocol

When a defect is discovered during testing, it must be recorded as an Issue on GitHub using this standardized format:

```markdown
### Defect Title: [Module Prefix] Brief summary of failure

**Environment:**
- OS: Windows 11 / Linux Ubuntu 22.04
- Execution Mode: GPU (CUDA 12.1) / CPU Fallback
- Branch & Commit: `develop` @ `commit_sha`
- Test Clip: `corridor_test_01.mp4`

**Steps to Reproduce:**
1. Launch backend: `uvicorn main:app --reload`
2. Run pipeline: `python pipeline_runner.py --video data/benchmark_videos/corridor_test_01.mp4`
3. Observe rule evaluation at frame #145.

**Expected Result:**
Potential violation emitted when track #1 dwells in polygon for $\ge 2.0\text{s}$.

**Actual Result:**
Python unhandled exception in `rules/restricted_zone.py`: `ZeroDivisionError: float division by zero`.

**Severity Level:**
- [x] Critical (Blocks pipeline / crashes runner)
- [ ] Major (Rule failure / data corruption)
- [ ] Minor (Visual UI glitch / non-blocking log warning)

**Relevant Logs / Stack Trace:**
[Paste terminal error traceback here]
```

---

## 17. Standard Test Result Recording Template

Every formal testing session must record results into the following tabular ledger:

| Test ID | Date | Tester | Module | Scenario / Target | Input Source | Expected Result | Actual Result | Status | Defect Reference |
|---|---|---|---|---|---|---|---|---|---|
| `TEST-001` | YYYY-MM-DD | Member | M1 | Coordinates Normalized | Synthetic Array | All coords in $[0.0, 1.0]$ | Verified | PASS | None |
| `TEST-002` | YYYY-MM-DD | Member | M2 | Restricted Zone Entry | `corridor_test_01.mp4` | Trigger at $t \ge 2.0\text{s}$ | Emitted at $t=2.1\text{s}$ | PASS | None |
| `TEST-003` | YYYY-MM-DD | Member | M4 | Deduplication Cooldown | 10 rapid events | Exactly 1 DB record | 1 DB record created | PASS | None |
| `TEST-004` | YYYY-MM-DD | Member | M3 | Canvas Zone Editor | Polygon drawing | Coordinates saved | Coords saved correctly | PASS | None |

---

## 18. Pre-Demo & Evaluator Defense Verification Checklist

To guarantee a flawless presentation before university faculty and external examiners, the team executes this checklist 24 hours prior to defense:

- [ ] **Demo Branch Locked:** Code checked out on `main` at official release tag `v1.0-final-demo`.
- [ ] **Dependencies Verified:** Clean virtualenv install passes without package version conflicts.
- [ ] **Database Pre-Seeded:** Test admin account (`admin@college.edu` / `Admin@1234`) and operator account active; sample historical incidents loaded for analytics charts.
- [ ] **Hardware Acceleration Check:** PyTorch confirms `torch.cuda.is_available() == True` and detects NVIDIA GPU.
- [ ] **Storage Health:** Temporary directories (`evidence_storage/keyframes`, `evidence_storage/clips`) writable and verified.
- [ ] **Offline Fallback Ready:** If live RTSP camera feed drops during viva, master pipeline runner instantly toggles to pre-recorded benchmark video clips with a single configuration flag (`USE_SIMULATED_FEED=true`).
