# System Testing & Quality Assurance Plan

**Integration Lead:** Vaibhav — M4  
**Primary References:** `module-interface-contract.md`, `00-master-timeline.md`, `definition-of-done.md`

---


## 1. Testing Philosophy

The testing strategy for this AI-based educational surveillance system is grounded in four fundamental engineering principles:

1. **Specification-First & Contract-Driven:** Every test verifies explicit boundaries defined in [Module Interface Contract (`module-interface-contract.md`)](../02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md). Subsystems must pass unit schema verification before attempting cross-module execution.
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
- **Examples:** M1 `DetectionAdapter` passing `DetectionBatch` in-memory to M2 `DetectionInputAdapter` (Contract 1); M2 dispatching `PotentialViolationEvent` to M4 event ingestion queue (Contract 5); M3 Axios client fetching incidents from M4 FastAPI REST API (Contract 7).

### 2.4 Level 4: End-to-End (E2E) Test
- **Definition:** Tests the unbroken multi-threaded pipeline from raw video input decoding through perception, tracking, rule evaluation, event generation, video evidence clipping, database persistence, real-time WebSocket alert dispatch, and UI rendering.
- **Examples:** Running `pipeline_runner.py` on `corridor_test_01.mp4`, generating a restricted zone violation, and inspecting the alert in the running React web dashboard.

### 2.5 Level 5: Acceptance Test
- **Definition:** Validates that the fully assembled system satisfies the operational requirements, human review workflows, and ethical non-punitive safeguards defined in the project PRD.
- **Examples:** An authorized proctor logs into the dashboard, inspects flagged potential violations, reviews the 8-second video evidence clip, inputs mandatory review notes, and marks the incident `CONFIRMED` or `DISMISSED`.

---

## 3. Team Testing Ownership

Testing is a shared engineering responsibility across the entire 4-person team. While **Vaibhav (M4)** coordinates integration testing, repository test suites, and system-level test runners, each engineer owns the verification of their primary module:

| Team Role | Engineer | Primary Testing Domain | Key Test Responsibilities |
|---|---|---|---|
| **M1** | AI / Detection Engineer | Perception Subsystem | Model inference latency, bounding box coordinate normalization ($[0.0, 1.0]$), test-split precision/recall/mAP, empty-frame handling, Contract 1 serialization. |
| **M2** | Tracking / Rules Engineer | Temporal & Rule Engine | ByteTrack trajectory continuity, Kalman filter state math, spatial associations (smoking-cue-to-person, helmet-to-rider, vehicle-to-zone), rule state machines, dwell timers, Contract 5 event schema. |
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
| `smoking_area_01.mp4` | Individual holding cigarette / smoking cue in hand-to-mouth gesture in restricted perimeter. | Validates Rule 01 (Smoking) upper-body spatial association and temporal persistence ($\ge 3.0\text{s}$, 60/90 frames). | 25s |
| `helmet_gate_pos_01.mp4` | Two-wheeler enters campus gate; rider is wearing standard safety helmet. | Validates helmet detection and negative violation outcome (compliant). | 15s |
| `helmet_gate_neg_01.mp4` | Two-wheeler enters campus gate; rider is bareheaded (no helmet). | Validates Rule 02 (Helmet Violation) rider-motorcycle-helmet association at $\ge 1.0\text{s}$. | 15s |
| `corridor_test_01.mp4` | Single student walks down hallway, enters marked server room polygon, and stays stationary. | Validates Rule 03 (Restricted-Area Entry) polygon containment trigger at $\ge 2.0\text{s}$. | 20s |
| `driveway_parking_01.mp4` | Vehicle enters designated red-curb drop-off zone and remains stationary ($V < 0.05$). | Validates Rule 04 (No-Parking) bottom-center zone anchor and dwell timer ($\ge 5.0\text{s}$). | 30s |
| `occlusion_stress_01.mp4` | Two students cross paths; one completely occludes the other for 15 frames. | Validates ByteTrack Kalman coasting and track ID preservation. | 20s |
| `lighting_stress_01.mp4` | Corridor with sudden overhead lighting switch or strong evening backlighting. | Validates detector robustness and confidence calibration under glare/shadows. | 30s |

### 5.2 Synthetic Unit Fixtures
To test downstream modules without video decoding overhead, the following mock fixtures are committed to the codebase under `tests/fixtures/`:
1. `mock_detections_corridor.json`: Monotonically timestamped bounding boxes conforming to Contract 1 (`DetectionBatch`).
2. `mock_potential_violation.json`: Validated incident event payload conforming to Contract 5 (`PotentialViolationEvent`).
3. `mock_zones_config.json`: Standard normalized polygon vertices for test cameras (`CAM_01` server room, `CAM_DRIVEWAY_01` parking zone).

### 5.3 Privacy & Data Governance During Testing
- All campus test footage must be recorded with consensual student volunteers in public educational areas (corridors, building entry gates, computer labs, driveways).
- Raw test videos must be stored locally in `data/` and on encrypted team cloud storage; **never** committed to public GitHub repositories.
- Facial identities are treated as non-target data; detection models are trained strictly for object classes (`person`, `helmet`, `motorcycle`, `vehicle`, `smoking_cue`), with zero facial recognition capabilities.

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
- `test_spatial_association_smoking_cue()`: Tests bounding box spatial containment between person upper-body bounding box $[x_1, y_1, x_2, y_1 + 0.6(y_2 - y_1)]$ and detected smoking cue (`cigarette`/`smoking_cue`); validates correlation and persistence accumulation ($\ge 3.0\text{s}$, 60/90 frames).
- `test_spatial_association_helmet_rider()`: Tests bounding box overlap calculation between motorcycle, rider person track, and head helmet bounding box; validates compliant vs. non-compliant state classification.
- `test_no_parking_ground_contact_anchor()`: Tests vehicle ground-contact anchor point $[(x_1+x_2)/2, y_2]$ containment within parking restriction polygon and velocity thresholding ($V_{\text{scaled}} < 0.05$) across a 5.0s dwell window.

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
- **Assertions:** Ingests serialized detection batch, initializes ByteTrack tracker, assigns persistent track IDs, accumulates zone dwell times, and outputs a valid `PotentialViolationEvent` when dwell threshold is exceeded.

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

Integration tests verify that data passed between modules adheres strictly to [Module Interface Contract (`module-interface-contract.md`)](../02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md):

```
[M1: DetectionBatch] ────▶ [M2: Tracking & Rules] ────▶ [M4: PotentialViolationEvent]
    (Contract 1)                                            (Contract 5)
                                                                 │
                                                                 ▼
[M3: Review Action] ◀──── [M3: REST & WebSockets] ◀─── [M4: Backend Ingestion]
    (Contract 7)                (Contract 7)
```

### 8.1 Integration Test Matrix

| Test ID | Contract Interface | Sender | Receiver | Test Methodology & Verification Criteria |
|---|---|---|---|---|
| **INT-01** | Contract 1: `DetectionBatch` | M1 `DetectionAdapter` | M2 `DetectionInputAdapter` | In-memory stream of 300 frames. Asserts zero NumPy tensor leakage, bounding boxes correctly clamped to $[0.0, 1.0]$, and valid presentation timestamps (`pts_timestamp_ms`). |
| **INT-02** | Contract 5: `PotentialViolationEvent` | M2 `RuleEngine` | M4 `EventIngestionService` | M2 fires violation event; M4 validates Pydantic schema, applies cooldown check, commits violation record, and triggers evidence capture within $\le 50\text{ms}$. |
| **INT-03** | Contract 7: REST API Schemas | M4 FastAPI Endpoints | M3 Axios Client | Automated schema validation testing all REST endpoints. Verifies response JSON models match TypeScript DTO interfaces in `frontend/src/types/api.ts`. |
| **INT-04** | Contract 7: WebSocket Alert Stream | M4 WebSocket Broadcast | M3 `useAlertWebSocket` Hook | M4 publishes `NEW_INCIDENT` packet to `/ws/alerts`; M3 receives payload and triggers visual alert toast within $\le 500\text{ms}$ without page refresh. |
| **INT-05** | Contract 7: Human Review Audit | M3 Adjudication Modal | M4 Review Endpoint | M3 sends `PATCH /api/v1/violations/{id}/review` with status `CONFIRMED` and mandatory notes; M4 updates record, appends audit log, and increments analytics counter. |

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
PotentialViolationEvent (review_status = PENDING_REVIEW, rule_type = "RESTRICTED_AREA")
         │
         ▼ (M4 System Ingestion & Asynchronous Worker)
Database Record Created (violation_id = UUID) -> Keyframe Captured -> FFmpeg Extracts 8s MP4 Clip
         │
         ▼ (M4 WebSocket Service)
Broadcast 'NEW_INCIDENT' over /ws/alerts
         │
         ▼ (M3 Web Dashboard)
Real-time Alert Banner Pops Up -> Operator Clicks 'Inspect'
         │
         ▼ (M3 Evidence Viewer)
Synchronized Keyframe & 8s MP4 Video Scrubbing Player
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
4. 8-second H.264 MP4 evidence clip ($-3\text{s}$ to $+5\text{s}$) is generated, stored, and streams smoothly with byte-range headers.
5. Real-time WebSocket notification displays on the frontend within $\le 3.0\text{s}$ of physical dwell condition satisfaction.
6. The human proctor successfully reviews the incident and transitions status to `CONFIRMED`.

---

## 10. Rule-Specific Testing Specifications

For each of the four core surveillance rules, four concrete operational cases must be executed:

```
┌─────────────────┐   ┌─────────────────┐   ┌─────────────────┐   ┌─────────────────┐
│   Normal Case   │   │ Violation Case  │   │ Borderline Case │   │ False-Positive  │
│  (No Trigger)   │   │(Correct Trigger)│   │ (Debounce Test) │   │ (Negative Pass) │
└─────────────────┘   └─────────────────┘   └─────────────────┘   └─────────────────┘
```

### 10.1 Rule 01: Smoking (`SMOKING` — HIGH Severity)
- **Target Policy:** Detects cigarette or active smoking cue associated with a person's upper body / head region with temporal persistence ($\ge 3.0\text{s}$, e.g., 60/90 frames) for campus fire safety and smoke-free policy enforcement.
- **Test Scenarios:**
  - *Normal Case:* Individual walking or standing with hands at their side or in pockets. (Expected: Zero events).
  - *Violation Case:* Individual brings cigarette/smoking cue to mouth region and maintains posture for $\ge 3.0\text{s}$ (60/90 frames). (Expected: Spatial association links cue to person upper 60% bounding box; HIGH severity violation emitted with keyframe and 8s video clip).
  - *Borderline Case:* Brief flicker of small object in hand for 3 frames ($<3.0\text{s}$ threshold). (Expected: Temporal persistence filter suppresses alert; zero events emitted).
  - *False-Positive Test:* Person holding a pen, eating a snack, or holding a water bottle near mouth. (Expected: Negative detector suppression and mandatory human review workflow prevent false disciplinary action).

### 10.2 Rule 02: Helmet Violation (`HELMET_VIOLATION` — HIGH Severity)
- **Target Policy:** Detects riders operating motorcycles or two-wheelers through campus entry gates without a safety helmet for $\ge 1.0\text{s}$.
- **Test Scenarios:**
  - *Normal Case:* Motorcyclist rides through gate wearing standard safety helmet. (Expected: Spatial association detects `motorcycle` + `person` + `helmet`; compliant, zero events).
  - *Violation Case:* Motorcyclist rides through gate bareheaded. (Expected: Spatial association detects `motorcycle` + `person` with no helmet detected in head zone for $\ge 1.0\text{s}$; HIGH severity violation emitted).
  - *Borderline Case:* Cyclist on non-motorized bicycle rides past without helmet. (Expected: Class filtering confirms vehicle is bicycle, not motorcycle; rule ignored if restricted to two-wheelers, or flagged depending on gate zone policy).
  - *False-Positive Test:* Rider wearing a dark turban, thick winter beanie, or hooded jacket. (Expected: Documented as an edge case flagged with review notes for human proctor verification).

### 10.3 Rule 03: Restricted-Area Entry (`RESTRICTED_AREA` — MEDIUM Severity)
- **Target Policy:** Detects unauthorized human presence inside a user-defined polygon (e.g., server room, electrical vault, restricted laboratory) for $\ge 2.0\text{s}$.
- **Test Scenarios:**
  - *Normal Case:* Student walks down hallway along corridor path, completely outside restricted room polygon. (Expected: Zero events).
  - *Violation Case:* Student enters server room polygon and remains stationary for $3.5\text{s}$. (Expected: Potential violation emitted at $t = 2.0\text{s}$; keyframe and clip recorded).
  - *Borderline Case:* Student steps one foot into the polygon boundary for $1.2\text{s}$ and exits immediately. (Expected: Timer resets; zero events emitted).
  - *False-Positive Test:* Student walks past the outside edge of the polygon glass wall; shadow projects into the polygon. (Expected: Bottom-center centroid $(x_{mid}, y_{max})$ is outside polygon; zero events emitted).

### 10.4 Rule 04: No-Parking (`NO_PARKING` — LOW/MEDIUM Severity)
- **Target Policy:** Detects stationary vehicles inside designated no-parking zones, emergency access corridors, or drop-off curb areas for $\ge 5.0\text{s}$.
- **Test Scenarios:**
  - *Normal Case:* Vehicle drives through no-parking lane without stopping ($V > 0.05$). (Expected: Moving track resets dwell timer; zero events).
  - *Violation Case:* Vehicle stops in red-curb drop-off zone and remains stationary ($V_{\text{scaled}} < 0.05$) for $7.0\text{s}$. (Expected: Ground-contact anchor $[(x_1+x_2)/2, y_2]$ verified inside polygon; violation emitted at $t = 5.0\text{s}$).
  - *Borderline Case:* Vehicle slows down momentarily for 3 seconds to yield to pedestrians, then continues moving. (Expected: Dwell time $<5.0\text{s}$; timer resets upon motion; zero events emitted).
  - *False-Positive Test:* Pedestrian walking across no-parking zone. (Expected: Class filtering restricts rule strictly to `vehicle`/`car`/`truck`/`motorcycle`; zero events emitted).

---

## 11. Backend, API, Database & Security Testing

### 11.1 REST API & WebSocket Testing (`backend/tests/api/`)
- **HTTP Status Code Verification:** Verifies correct response codes across all endpoints: `200 OK`, `201 Created`, `206 Partial Content`, `400 Bad Request`, `401 Unauthorized`, `403 Forbidden`, `404 Not Found`, and `422 Unprocessable Entity`.
- **Pagination & Query Filters:** Tests `/api/v1/violations` with query parameters `?camera_id=CAM_01&rule_type=RESTRICTED_AREA&review_status=PENDING_REVIEW&page=1&limit=20`. Asserts paginated envelope matches schema.
- **WebSocket Reconnection & Heartbeat:** Simulates abrupt network drop during alert broadcast; verifies server handles disconnected socket cleanly without thread leaks.

### 11.2 Database & Persistence Testing
- **SQLite WAL Mode Concurrency:** Tests 10 concurrent threads simultaneously reading violation history while an asynchronous worker writes new incidents; confirms zero `database is locked` exceptions.
- **Foreign Key Cascade Integrity:** Deleting a camera record with child violations: verifies behavior conforms to `ON DELETE RESTRICT` or `ON DELETE CASCADE` schema rules.

### 11.3 Authentication & RBAC Endpoint Security
- **Role Enforcement:**
  - `ADMIN` role can create/update camera configurations and rule polygons, and review incidents.
  - `OPERATOR` role can inspect incidents and submit reviews, but receives `403 Forbidden` on admin-only rule/camera endpoints.
- **Token Tampering:** Modifying token payload signature; asserts immediate `401 Unauthorized` rejection.

---

## 12. Frontend Web Application Testing

Frontend test suites verify responsiveness, accessibility, and robust handling of network anomalies:

### 12.1 Interactive Zone Canvas Editor Testing
- User draws a 4-vertex polygon on the HTML5 canvas over a reference snapshot.
- Verifies normalized coordinate output $[(x_1, y_1), \dots, (x_4, y_4)]$ accurately corresponds to click positions.
- Verifies that self-intersecting polygons or polygons with $< 3$ vertices display clear validation warnings and disable the "Save" button.

### 12.2 Dual-Media Evidence Viewer Testing
- Verifies that navigating to `/incidents/:id` loads both the annotated high-resolution JPEG keyframe and the 8-second MP4 evidence player.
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
| **Tracker Loss (Occlusion)** | Injected 10 consecutive frames where person detector emits no bounding boxes. | ByteTrack maintains track state in `LOST` mode using Kalman prediction; re-identifies track upon reappearance. | Track ID preserved after occlusion without spawning new entity ID. |
| **Camera RTSP Disconnect** | Terminated RTSP simulation process abruptly. | Ingestion thread enters reconnection loop with exponential backoff (1s, 2s, 4s... up to 30s); UI displays offline status. | Reconnects automatically when feed resumes without restarting application. |
| **Malformed Ingestion Payload** | Injected Contract 5 JSON payload with negative coordinates and missing `rule_id`. | Backend Pydantic validation rejects payload with HTTP 422; writes payload to `dead_letter_events.log`. | Database remains clean; valid pipeline events continue processing unaffected. |
| **FFmpeg Clipping Failure** | Temporarily simulated full disk or missing H.264 encoder. | Keyframe JPEG is preserved; database records incident with `clip_url = null` (`clip_status = "FAILED"`); logs detailed alert. | Incident remains reviewable via high-resolution keyframe; UI handles missing video gracefully. |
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
| **Rule Engine Evaluation Latency** | $\le 5\text{ms}$ per frame | $\le 15\text{ms}$ per frame | Evaluation time for 4 core rules across all tracks. |
| **Keyframe Capture Latency** | $\le 150\text{ms}$ | $\le 400\text{ms}$ | Delta from rule trigger to JPEG written to disk. |
| **8s Clip Transcoding Time** | $\le 4.0\text{s}$ | $\le 8.0\text{s}$ | Time for FFmpeg subprocess to extract, encode, and flush MP4 clip. |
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
python scripts/run_e2e_pipeline_test.py --video data/benchmark_videos/corridor_test_01.mp4 --rule RESTRICTED_AREA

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
