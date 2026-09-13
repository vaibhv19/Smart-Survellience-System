# System Architecture Specification

**Project Title:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Document ID:** `SYSTEM_ARCHITECTURE.md`  
**Status:** Authoritative Architectural Baseline  
**Version:** 1.0.0  
**Target Academic Level:** B.Tech Final-Year Major Project  
**Lead Coordinator / Integration Lead:** Vaibhav — M4: Integration / Backend / System Engineer  
**Parent Context References:** [Project Context (`PROJECT_CONTEXT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/PROJECT_CONTEXT.md), [Product Requirements Document (`PRD.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/01_PROJECT_PLANNING/PRD.md), [Technology Stack Specification (`TECH_STACK.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/01_PROJECT_PLANNING/TECH_STACK.md)  

---

## 1. Architecture Goals

The architecture of this system is designed to fulfill five fundamental engineering objectives:
1. **Decoupled Module Autonomy:** Enable a 4-member engineering team to develop, test, and benchmark their respective subsystems (Detection, Tracking & Rules, Frontend, and Backend/Integration) independently using formal mock interfaces before full system convergence.
2. **Deterministic Processing Pipeline:** Guarantee a strictly sequential and auditable data flow from raw video frames to human-reviewable evidence packets.
3. **Temporal & Spatial Noise Rejection:** Prevent transient detector flicker from generating false alarms by embedding stateful spatio-temporal reasoning directly into the rule pipeline.
4. **Separation of Real-Time Vision from Web Serving:** Isolate computationally intensive vision loops (GPU/CPU frame decoding, matrix tensor ops, tracking) from web request handling (FastAPI endpoints, database queries, WebSocket dispatch).
5. **Ethical & Verifiable Triage:** Architecturally enforce that the system produces *potential violation events* paired with immutable visual evidence, ensuring conclusive authority remains solely with human administrators.

---

## 2. Architecture Principles

- **Principle 1 (Human-in-the-Loop):** The pipeline outputs evidential incident packets. It possesses zero autonomous authority to levy disciplinary actions or issue penalties.
- **Principle 2 (Contract-First Integration):** All data exchange across module boundaries must adhere strictly to statically typed, validated Pydantic schemas.
- **Principle 3 (Single-Frame Rejection):** No single video frame may trigger an institutional violation on its own. Every violation requires verified temporal persistence and/or spatial trajectory context.
- **Principle 4 (Anonymous Identity by Default):** Subjects are identified solely by ephemeral, numerical session track IDs (`Track #104`). No facial recognition, biometric hashing, or identity linkage is permitted.
- **Principle 5 (Walking Skeleton Priority):** The architecture must support an end-to-end MVP slice (Recorded Video $\rightarrow$ M1 $\rightarrow$ M2 $\rightarrow$ M4 $\rightarrow$ M3) prior to multi-rule concurrency.

---

## 3. High-Level Architecture (Diagram A: Presentation & Report View)

This high-level diagram represents the conceptual system topology, suitable for academic project reports, viva defense, and presentation slides:

```mermaid
flowchart LR
    subgraph S1["1. Ingestion & Vision Layer"]
        A["Campus Video<br/>(Recorded MP4/AVI)"] --> B["Video Ingestion &<br/>Preprocessing"]
        B --> C["YOLO Object Detector<br/>(person, phone, helmet, motorcycle)"]
    end

    subgraph S2["2. Tracking & Rule Analytics Layer"]
        C --> D["Multi-Object Tracking<br/>(Persistent Track IDs)"]
        D --> E["Spatio-Temporal &<br/>Association Engine"]
        E --> F["Campus Rule Engine<br/>(Stateful Violation Logic)"]
    end

    subgraph S3["3. Backend & Evidence Layer"]
        F --> G["Potential Violation<br/>Event Generator"]
        G --> H["Evidence Packaging<br/>(Keyframes & H.264 Clips)"]
        H --> I["FastAPI Service &<br/>Relational Database"]
    end

    subgraph S4["4. Presentation & Review Layer"]
        I --> J["WebSocket Alert Push<br/>& REST API"]
        J --> K["Web Dashboard<br/>(Real-Time Incident Feed)"]
        K --> L["Human Administrator<br/>(Confirm / Dismiss / Note)"]
    end
```

---

## 4. Detailed Technical Component Architecture (Diagram B: Engineering View)

The following diagram defines the inter-module boundary contracts, internal queues, shared storage, and data structures:

```mermaid
flowchart TD
    subgraph M1_Scope["Module 1: AI Detection Subsystem"]
        V_IN["Video Source: Recorded File Path"] --> DECODER["Frame Decoder & Resizer: OpenCV VideoCapture"]
        DECODER -->|"FrameBuffer: ndarray BGR, FrameIndex, Timestamp"| YOLO["YOLO Model Inference: PyTorch / TensorRT Engine"]
        YOLO -->|"DetectionPayload: BoundingBoxes, Confidences, ClassIDs"| DET_OUT["M1 Output Adapter: Pydantic Validated"]
    end

    subgraph M2_Scope["Module 2: Tracking, Behavior & Rule Subsystem"]
        DET_OUT --> TRACKER["Multi-Object Tracker: ByteTrack / BoT-SORT"]
        TRACKER -->|"ActiveTracks: TrackID, Class, BBox, State"| THIST["Track History Buffer: Centroid Trajectory, Velocity"]
        THIST --> ASSOC["Entity Association Engine: IoU / Spatial Proximity"]
        ASSOC --> SPATIAL["Spatial Analysis Module: Point-in-Polygon & Tripwire"]
        SPATIAL --> TEMPORAL["Temporal Filter & State Machine: Dwell Time Counters"]
        TEMPORAL --> RULE_ENG["Campus Rule Engine: Evaluates Active Rules"]
        RULE_ENG -->|"Trigger Criteria Satisfied"| VIOL_GEN["Violation Event Generator: Compiles ViolationPayload"]
    end

    subgraph M4_Scope["Module 4: Integration, Backend & Storage Subsystem (Vaibhav)"]
        VIOL_GEN -->|"ViolationPayload Event Queue: Thread-Safe Queue"| EV_GEN["Evidence Compiler: Keyframe & FFmpeg H.264 Clip"]
        EV_GEN -->|"Media Artifacts"| FS_STORE[("Local Filesystem: storage/keyframes and storage/clips")]
        EV_GEN -->|"Event Metadata and Media URIs"| ORM["SQLAlchemy ORM Service"]
        ORM --> DB[("Relational Database: SQLite / PostgreSQL")]
        ORM --> WS_MGR["WebSocket Manager: Broadcasts new_alert event"]
        API["FastAPI REST Endpoints: Auth, Incidents, Cameras, Zones"] --> ORM
        API --> FS_STORE
    end

    subgraph M3_Scope["Module 3: Frontend & Dashboard Subsystem"]
        WS_MGR -->|"WebSocket Alert Stream"| WS_CLIENT["Client WebSocket Listener: Browser Runtime"]
        API -->|"REST Requests: JSON"| API_CLIENT["HTTP Client: Axios / Fetch"]
        WS_CLIENT --> UI_STORE["UI State Store: Incident Feed, Counter"]
        API_CLIENT --> UI_STORE
        UI_STORE --> DASH["Operator Alert Dashboard: Live Alert Cards & Table"]
        DASH --> EV_VIEW["Evidence Inspection View: Keyframe & HTML5 Video Player"]
        EV_VIEW --> REVIEW_ACT["Human Triage Action Bar: Approve / Dismiss / Notes"]
        REVIEW_ACT -->|"PATCH /api/v1/incidents/review"| API
        DASH --> ZONE_UI["Zone / Tripwire Drawing Tool: Canvas Polygon Editor"]
        ZONE_UI -->|"POST /api/v1/rules/zones"| API
    end
```

---

## 5. Detailed Component Specifications

### 5.1 Video Input Layer
- **Responsibility:** Ingest video sources into memory, manage source metadata (resolution, frame rate, total duration), and provide a seekable/sequential frame stream.
- **Input:** File system path to recorded video (`.mp4`, `.avi`).
- **Output:** Decoded raw frame data with sequence metadata: `FramePacket(frame_index: int, timestamp_ms: float, frame_data: np.ndarray)`.
- **Dependencies:** OpenCV (`cv2.VideoCapture`), OS filesystem.
- **Owner Candidate:** Module 1 (Frame ingestion component).
- **Integration Boundary:** Delivers `FramePacket` to the frame preprocessing layer via internal Python generator or thread-safe iterator.

### 5.2 Frame Processing Layer
- **Responsibility:** Standardize video frames for optimal neural inference and tracking consistency: color space conversion (BGR to RGB), aspect-ratio preserving letterboxing, normalization, and optional frame skipping/striding.
- **Input:** Raw `FramePacket`.
- **Output:** Standardized image tensor `(1, 3, 640, 640)` for YOLO and cloned original BGR frame buffer for visualization/keyframe capture.
- **Dependencies:** NumPy, OpenCV.
- **Owner Candidate:** Module 1.
- **Integration Boundary:** Internal to M1; outputs preprocessed tensor directly to the YOLO model.

### 5.3 YOLO Detection Layer
- **Responsibility:** Execute deep learning inference to identify, classify, and localize all target campus objects with bounding boxes and confidence scores.
- **Input:** Standardized image tensor `(1, 3, 640, 640)`.
- **Output:** `DetectionPayload`: List of detections `[x1, y1, x2, y2, confidence, class_id]` where `class_id` $\in \{\text{person}, \text{phone}, \text{helmet}, \text{motorcycle}\}$.
- **Dependencies:** PyTorch, Ultralytics YOLO framework, CUDA runtime (if GPU available) with CPU fallback.
- **Owner Candidate:** Module 1.
- **Integration Boundary:** **Primary Contract Boundary (M1 $\rightarrow$ M2).** Emits a validated Pydantic `DetectionBatch` containing frame metadata and normalized/pixel coordinate detections.

### 5.4 Multi-Object Tracking Layer
- **Responsibility:** Associate detections across consecutive frames to maintain consistent identities; assign persistent numeric `track_id` values; manage track states (`New`, `Tracked`, `Lost`, `Removed`); handle temporary occlusions.
- **Input:** `DetectionBatch` from M1 + current frame metadata.
- **Output:** `TrackedBatch`: List of active tracks `[track_id, class_id, [x1, y1, x2, y2], velocity_vector, track_state]`.
- **Dependencies:** ByteTrack or BoT-SORT implementation (via `ultralytics.track` or `supervision`), NumPy, SciPy (Kalman Filter).
- **Owner Candidate:** Module 2.
- **Integration Boundary:** Internal to M2; provides tracked bounding boxes to the Track History Buffer.

### 5.5 Track History Buffer
- **Responsibility:** Maintain a rolling temporal window (e.g., last $K = 90$ frames, representing 3 seconds at 30 FPS) of trajectory coordinates, bounding box centroid history, and bounding box scale for each active `track_id`. Automatically purges terminated tracks.
- **Input:** `TrackedBatch` on each frame cycle.
- **Output:** Historical trajectory arrays: `TrajectoryHistory(track_id, points=[(x, y, t_ms), ...], smoothed_velocity: float)`.
- **Dependencies:** Python collections (`deque`), NumPy.
- **Owner Candidate:** Module 2.
- **Integration Boundary:** Internal to M2; exposes query functions to Spatial, Temporal, and Association modules.

### 5.6 Object Association Module
- **Responsibility:** Compute relational associations between distinct tracked object classes:
  - *Person-Phone Association:* Determines whether a detected `phone` bounding box is spatially contained within or overlapping the upper torso/hand region of a specific `person` track.
  - *Rider-Vehicle-Helmet Association:* Correlates a `person` track sitting atop a `motorcycle` track and evaluates whether an associated `helmet` bounding box exists within the head region of the person track.
- **Input:** Active `TrackedBatch` and current spatial bounding boxes.
- **Output:** `AssociationGraph`: Mappings of parent-child entity relations: `AssociatedEntity(parent_track_id, child_class, child_bbox, relative_offset)`.
- **Dependencies:** Geometric intersection calculations (IoU, centroid distance).
- **Owner Candidate:** Module 2.
- **Integration Boundary:** Internal to M2; feeds associated composite entities into the Spatial Analysis Module.

### 5.7 Spatial Analysis Module
- **Responsibility:** Evaluate geometric relationships between entity trajectories and configured campus boundaries:
  - *Point-in-Polygon:* Tests if a track's base/centroid `(x, y)` lies within an arbitrary $N$-point polygon defining a restricted area.
  - *Tripwire Line Intersection:* Tests if a track's historical trajectory vector intersects a defined 2D virtual line segment, and verifies the crossing vector direction against the restricted normal.
  - *Proximity & Clustering:* Measures pairwise Euclidean distances between person tracks to compute local spatial density.
- **Input:** `TrackHistory`, `AssociationGraph`, and active `ZoneConfiguration` (polygons/tripwires).
- **Output:** Spatial condition flags: `SpatialState(track_id, in_zone=[zone_id, ...], crossed_lines=[line_id, ...], neighbor_count: int)`.
- **Dependencies:** OpenCV (`pointPolygonTest`) or `Shapely`, NumPy.
- **Owner Candidate:** Module 2.
- **Integration Boundary:** Internal to M2; passes spatial states to the Temporal Analysis Module.

### 5.8 Temporal Analysis Module
- **Responsibility:** Apply temporal filtering and persistence logic to prevent instantaneous false alarms:
  - Tracks the continuous or windowed duration ($T_{\text{dwell}}$) that an entity remains inside a restricted zone.
  - Verifies that a rule condition is satisfied in at least $M$ of the last $N$ frames (e.g., phone detected in hand across 15 of 20 frames).
  - Evaluates trajectory velocity over time to distinguish steady walking from sudden high-speed sprinting/running.
- **Input:** Frame-by-frame `SpatialState` and frame timestamps.
- **Output:** Filtered, persistent states: `TemporalEvaluation(track_id, rule_type, sustained_duration_sec, confidence_weight)`.
- **Dependencies:** Python internal state dictionaries, sliding window queues.
- **Owner Candidate:** Module 2.
- **Integration Boundary:** Internal to M2; triggers rule evaluation in the Rule Engine.

### 5.9 Behavior & Feature Analysis Module
> [!NOTE]
> *Concrete Behavioral Modeling:* In this architecture, "behavior analysis" is **not** an unexplained black-box AI model. It consists of explicit, verifiable feature extractors built directly from trajectory kinematics and object association graphs:
> 1. **Kinematic Velocity Calculation:** Computes $\Delta \text{centroid} / \Delta t$ over a calibrated sliding window, smoothed via a Savitzky-Golay or moving-average filter, comparing current velocity against normal walking speed distributions to flag anomalous high-speed running.
> 2. **Contextual Association State Machine:** Evaluates composite states: a `phone` object maintained continuously in the upper bounding-box third of a seated or moving `person` track for $>2.0\text{ seconds}$ constitutes a behavioral phone-usage state.
> 3. **Persistent Crowd Density Accumulation:** Aggregates track centroids within bounded convex hulls; if the number of simultaneous active person tracks within a $10\text{m}^2$ area exceeds $K=5$ for $>10\text{ seconds}$, a crowd-formation state is triggered.

- **Responsibility:** Formulate explicit, auditable behavioral metrics from kinematic and associative data.
- **Input:** `TemporalEvaluation`, `AssociationGraph`, and calibrated camera scale parameters.
- **Output:** Structured behavior states: `BehaviorFeature(track_id, metric_name, computed_value, threshold, is_anomalous: bool)`.
- **Dependencies:** NumPy, SciPy.
- **Owner Candidate:** Module 2.
- **Integration Boundary:** Internal to M2; feeds the Rule Engine.

### 5.10 Rule Engine
- **Responsibility:** The centralized decision-making engine that matches incoming `BehaviorFeature` and `TemporalEvaluation` payloads against loaded institutional rule definitions. Maintains rule cooldown timers to prevent duplicate alerts for the same track within a specified timeframe.
- **Input:** Evaluated behavioral features, spatial states, active rule configuration parameters.
- **Output:** Actionable signal to trigger a violation: `RuleMatchSignal(rule_id, rule_type, primary_track_id, camera_id, timestamp)`.
- **Dependencies:** Internal rule registry and state machines.
- **Owner Candidate:** Module 2.
- **Integration Boundary:** Internal to M2; triggers the Potential Violation Event Generator.

### 5.11 Potential Violation Event Generation
- **Responsibility:** Assemble the complete metadata packet describing the detected incident: assigns a unique UUID, attaches the camera ID, rule category, involved track IDs, bounding boxes, spatial coordinates, detection confidence, and exact trigger timestamp.
- **Input:** `RuleMatchSignal` + contextual bounding boxes and trajectory history from M2.
- **Output:** Validated `PotentialViolationPayload` (Pydantic schema).
- **Dependencies:** Pydantic v2, Python `uuid`, `datetime`.
- **Owner Candidate:** Module 2.
- **Integration Boundary:** **Primary Contract Boundary (M2 $\rightarrow$ M4).** Dispatched to Module 4 via an asynchronous thread-safe queue (`asyncio.Queue` / `queue.Queue`).

### 5.12 Evidence Generation Subsystem
- **Responsibility:** Compile verifiable visual proof corresponding to a `PotentialViolationPayload`:
  - *Keyframe Capture:* Extracts the exact frame at peak violation, renders clean bounding boxes, track vectors, and zone overlays onto a visual copy, and saves it as an image (`.jpg`).
  - *Contextual Video Clip Capture:* Extracts a rolling buffer of frames spanning $T_{\text{pre}}$ seconds prior to the incident to $T_{\text{post}}$ seconds after the incident (default: 3s pre + 5s post = 8s clip).
  - *Web-Compatible Encoding:* Transcodes the extracted video clip using `FFmpeg` with the `H.264 (libx264)` codec to ensure native, plugin-free playback in HTML5 browser `<video>` elements.
- **Input:** `PotentialViolationPayload` and raw frame buffer history.
- **Output:** File artifacts written to disk: `storage/keyframes/KEY_<event_id>.jpg` and `storage/clips/CLIP_<event_id>.mp4`, returning media URI paths.
- **Dependencies:** OpenCV (`cv2.imwrite`), FFmpeg CLI or `ffmpeg-python`, OS filesystem.
- **Owner Candidate:** Module 4 (with M2 coordination on frame buffer access).
- **Integration Boundary:** Writes physical files to storage; passes URI paths to the Backend Database Service.

### 5.13 Backend / API Service
- **Responsibility:** Expose a secure, robust RESTful API and WebSocket broadcast hub. Manages data validation, database persistence, static media delivery, and user authentication.
- **Input:** HTTP client requests from M3, internal event payloads from M2/Evidence Generator.
- **Output:** JSON REST responses, binary static image/video streams, and WebSocket JSON broadcasts.
- **Dependencies:** FastAPI, Uvicorn, Pydantic, Starlette.
- **Owner Candidate:** Module 4.
- **Integration Boundary:** **Primary Contract Boundary (M4 $\rightarrow$ M3).** Interfaces with the Web Dashboard.

### 5.14 Database Service
- **Responsibility:** Manage persistent, ACID-compliant storage of structured system entities: user accounts, cameras, virtual zones, active rules, potential violation incident records, evidence file references, and administrator review audit logs.
- **Input:** ORM entity instances from FastAPI routes and internal event listeners.
- **Output:** Query result sets, persisted records, relational joins.
- **Dependencies:** SQLAlchemy ORM, SQLite driver (development/prototype baseline) with zero-code PostgreSQL migration capability via connection string.
- **Owner Candidate:** Module 4.
- **Integration Boundary:** Internal to M4; encapsulated behind repository/service classes.

### 5.15 Alert Service & WebSocket Manager
- **Responsibility:** Maintain active client WebSocket connections with connected web browsers; broadcast incoming `PotentialViolationPayload` events instantly when an incident is written to the database; manage connection heartbeats and reconnection events.
- **Input:** Database-persisted incident records.
- **Output:** Outbound WebSocket frames: `{"event": "NEW_VIOLATION", "data": {...}}`.
- **Dependencies:** FastAPI WebSockets (`starlette.websockets`).
- **Owner Candidate:** Module 4.
- **Integration Boundary:** Network boundary to M3 Web Dashboard.

### 5.16 Frontend Dashboard Application
- **Responsibility:** Provide an administrative single-page application (SPA):
  - Surfaces real-time incident notifications and badge counters without requiring page refreshes.
  - Presents a searchable, filterable incident history table.
  - Displays interactive camera status cards.
- **Input:** REST API JSON payloads, WebSocket event push stream.
- **Output:** Rendered interactive DOM components, user action dispatches.
- **Dependencies:** Web standards (HTML5, CSS3, JS/TS), UI framework (React + Vite recommended).
- **Owner Candidate:** Module 3.
- **Integration Boundary:** Client-side interface for campus personnel; consumes M4 endpoints.

### 5.17 Administrator Review & Evidence Viewer
- **Responsibility:** Specialized interface module within the frontend dedicated to human-in-the-loop review:
  - Side-by-side synchronized display of annotated keyframe and embedded HTML5 video player for evidence clip playback.
  - Details incident telemetry: Camera location, timestamp, violation rule category, confidence metric, and track ID.
  - Human review action form: Buttons to update status (`Confirmed Violation`, `Dismissed / False Positive`, `Under Investigation`) and a text area for mandatory/optional administrative review notes.
- **Input:** Selected incident details and media URIs.
- **Output:** Review update requests sent via `PATCH /api/v1/incidents/{incident_id}/review`.
- **Dependencies:** HTML5 `<video>`, UI components.
- **Owner Candidate:** Module 3.
- **Integration Boundary:** Consumes and updates M4 database records.

---

## 6. Configuration Subsystems

### 6.1 Configuration System Architecture
The configuration architecture is centralized and divided into three distinct scopes:
1. **System Environment Config:** Stored in `.env` (database path, storage directory paths, secret keys for JWT, debug flags).
2. **Camera Configuration:** Stored in the database and loaded at pipeline initialization (camera ID, location name, video source path, calibrated FPS, resolution).
3. **Rule & Zone Configuration:** Stored in the database and serialized as JSON schemas defining spatial polygons, tripwires, and threshold constants.

### 6.2 Camera Configuration Schema
Each monitored location is represented by a camera record:
```json
{
  "camera_id": "CAM_CORRIDOR_01",
  "name": "Academic Block A - Floor 2 Corridor",
  "source_type": "FILE",
  "source_uri": "data/videos/corridor_test_01.mp4",
  "native_fps": 30.0,
  "resolution": {"width": 1920, "height": 1080},
  "is_active": true
}
```

### 6.3 Rule & Zone Configuration Schema
Rules are bound to specific cameras and zone geometries:
```json
{
  "rule_config_id": "RC_RESTRICTED_SERVER_01",
  "camera_id": "CAM_CORRIDOR_01",
  "rule_type": "RESTRICTED_AREA_ENTRY",
  "target_class": "person",
  "geometry": {
    "type": "POLYGON",
    "coordinates": [[320, 240], [580, 240], [580, 720], [320, 720]]
  },
  "parameters": {
    "dwell_time_threshold_seconds": 2.5,
    "cooldown_seconds": 30.0
  },
  "is_enabled": true
}
```

---

## 7. End-to-End Data & Event Flows

### 7.1 Video-to-Violation Data Flow (Sequential Steps)

```mermaid
sequenceDiagram
    autonumber
    participant Video as Video Decoder (M1)
    participant YOLO as YOLO Detector (M1)
    participant Track as Tracker & History (M2)
    participant Rules as Rule Engine (M2)
    participant Evid as Evidence Subsystem (M4)
    participant DB as Backend & DB (M4)
    participant UI as Web Dashboard (M3)
    participant Admin as Administrator (M3)

    Video->>YOLO: FramePacket(frame_idx, raw_frame)
    YOLO->>Track: DetectionBatch([bboxes, class_ids, confs])
    Track->>Rules: TrackedBatch([track_ids, trajectories, associations])
    Note over Rules: Evaluates Spatial Containment & Temporal Persistence
    Rules->>Evid: PotentialViolationPayload(event_id, rule_type, track_id)
    Evid->>Evid: Render Keyframe (.jpg) & Transcode Buffer Clip (.mp4 via FFmpeg)
    Evid->>DB: Store Incident Record(event_id, metadata, media_uris)
    DB->>UI: WebSocket Broadcast: NEW_VIOLATION(payload)
    UI->>UI: Increment Alert Badge & Render Alert Card
    Admin->>UI: Clicks Alert Card, Opens Evidence Viewer
    UI->>DB: GET /api/v1/incidents/{id} & Stream Video Clip
    Admin->>UI: Submits Triage Decision (Status: Confirmed, Note: "Verified")
    UI->>DB: PATCH /api/v1/incidents/{id}/review
    DB-->>UI: 200 OK (Audit Log Saved)
```

### 7.2 Configuration Flow
1. Administrator uses the M3 frontend to draw a polygon over a reference frame of a camera.
2. M3 submits `POST /api/v1/cameras/{id}/zones` with polygon coordinate vertices.
3. M4 validates vertex bounds, saves the record to the database, and publishes a configuration reload event.
4. M2 reloads the active zone registry into its Spatial Analysis module without restarting the application.

---

## 8. Error Handling & Failure Paths

| Failure Scenario | Affected Layer | Detection & Containment Strategy | System Recovery Action |
|---|---|---|---|
| **Corrupted Video Frame / File EOF** | Video Input (M1) | `cv2.VideoCapture.read()` returns `False` or raises decoding exception. | Log end of stream; flush rolling frame buffers; mark processing run as completed; do not crash pipeline. |
| **Detector Drop / Missed Detection** | Detection (M1) | Single-frame detection loss for an ongoing track. | M2 Tracker uses Kalman filter motion prediction to extrapolate bounding box across up to $K_{\text{lost}} = 30$ frames before terminating track. |
| **Tracking ID Switch** | Tracking (M2) | Occlusion causes entity ID swap. | Rule engine evaluates spatial zone status rather than strict track ID alone where possible; temporary track loss requires temporal re-verification before firing alert. |
| **FFmpeg Encoding Failure** | Evidence Gen (M4) | External FFmpeg process non-zero exit code or codec missing. | Fallback to saving raw keyframe image with bounding box; log error; create incident record with clip URI marked as `NULL` so dashboard can still display keyframe. |
| **WebSocket Client Disconnect** | Alert Service (M4) | Client closes browser or network drops. | FastAPI WebSocket manager silently unregisters dead socket; incoming alerts remain persisted in database; client retrieves missed alerts upon HTTP reconnect. |
| **Database Lock / Timeout** | Database (M4) | Concurrent write collision during batch ingestion. | SQLite configured with Write-Ahead Logging (`PRAGMA journal_mode=WAL;`) and exponential retry backoff in SQLAlchemy session handler. |

---

## 9. System Boundaries & Team Work Allocations

The architecture is divided into four distinct modules designed for concurrent development:

```
┌──────────────────────────────────────────────────────────┐
│                   Module 1: AI Detection                  │
│  - Dataset & Annotations                                 │
│  - YOLO Fine-Tuning & Quantization                       │
│  - Frame Ingestion & Inference Adapter                   │
└────────────────────────────┬─────────────────────────────┘
                             │ DetectionBatch (Pydantic)
                             ▼
┌──────────────────────────────────────────────────────────┐
│            Module 2: Tracking & Rule Engine               │
│  - Multi-Object Tracking (ByteTrack/BoT-SORT)            │
│  - Track History & Kinematics                            │
│  - Spatial Polygon & Tripwire Testing                    │
│  - Entity Association (Person-Phone, Rider-Helmet)       │
│  - Rule Engine & Potential Violation Event Generation    │
└────────────────────────────┬─────────────────────────────┘
                             │ PotentialViolationPayload
                             ▼
┌──────────────────────────────────────────────────────────┐
│            Module 4: Integration & Backend (Vaibhav)      │
│  - Thread-Safe Event Ingestion & Dispatch                │
│  - Evidence Packaging (Keyframe & FFmpeg H.264 Clips)    │
│  - FastAPI REST & WebSocket Routing                      │
│  - SQLAlchemy Database Schema & Audit Persistence        │
│  - End-to-End System Packaging & Mock Integration Test   │
└────────────────────────────┬─────────────────────────────┘
                             │ REST JSON & WebSockets
                             ▼
┌──────────────────────────────────────────────────────────┐
│               Module 3: Frontend Dashboard                │
│  - Web Application Architecture (React + Vite)           │
│  - Real-Time Alert Notification Feed                     │
│  - Incident Triage & Evidence Playback Viewer            │
│  - Zone/Tripwire Interactive Drawing Canvas              │
│  - Administrative Review Action Submission               │
└──────────────────────────────────────────────────────────┘
```

---

## 10. Privacy & Security Architecture

1. **Ephemeral Anonymous Identifier Architecture:** Multi-object tracking IDs are integers generated per video session (reset upon new video ingestion). They are never linked to student identity directories.
2. **Exclusion of Facial Biometrics:** No facial landmark detection, facial alignment, or biometric embeddings are computed or stored in any layer of the architecture.
3. **Evidence Access Control:** Static video evidence files stored in `storage/` are not publicly browsable. They are served via authenticated FastAPI routes verifying valid administrative session credentials.
4. **Immutable Human Audit Trail:** Every status change on a potential violation creates an immutable `ReviewAuditLog` record storing `admin_id`, `previous_status`, `new_status`, `review_timestamp`, and `notes`.

---

## 11. Scalability Considerations for Academic Scope

To maintain high engineering standards without unnecessary enterprise complexity:
- **Frame Processing Stride:** Configurable frame skipping (e.g., process every 2nd or 3rd frame for YOLO detection while interpolating tracker state) ensures real-time playback speed on consumer GPUs.
- **In-Memory Frame Buffer:** A fixed-size rolling circular buffer (`collections.deque(maxlen=300)`) holds recent raw frames for instant evidence clip extraction without constant disk thrashing.
- **Zero-Broker Concurrency:** Asynchronous execution within Python's native `asyncio` and `threading` libraries provides sufficient throughput for recorded multi-video feeds, entirely avoiding external broker (RabbitMQ/Redis) overhead.

---

## 12. MVP Architecture ("Walking Skeleton")

The MVP architecture implements the smallest possible subset that touches every layer of the system:
- **Video Source:** Single recorded video file (`corridor_restricted_test.mp4`).
- **Detection (M1):** Single class: `person`.
- **Tracking (M2):** ByteTrack assigning persistent track IDs.
- **Rule (M2):** **RULE-01 (Restricted Area Entry)** — single pre-configured polygon zone with a 2-second dwell threshold.
- **Violation (M2):** Emits event with keyframe snapshot.
- **Backend (M4):** FastAPI receiving event, writing record to SQLite database, saving keyframe image to local folder.
- **Frontend (M3):** Basic dashboard displaying the incident card with the keyframe image, and a button to mark status as `Reviewed`.

*Significance:* Validates all three inter-module interfaces (`M1 $\rightarrow$ M2`, `M2 $\rightarrow$ M4`, `M4 $\rightarrow$ M3`) within the first milestone before complex rules are added.

---

## 13. Advanced Architecture Extensions (Optional / Future)

The following architectural hooks are preserved for future expansion:
- **Pose Estimation Keypoint Tap:** A modular plug-in between M1 and M2 that injects 17 COCO body keypoints into the `DetectionBatch` for enriched posture validation (e.g., distinguishing phone-to-ear holding from waving).
- **RTSP Ingestion Stream Worker:** Replacing the file reader with an OpenCV/GStreamer RTSP background thread with automatic reconnection logic.
- **Dynamic Face-Blurring Filter:** An OpenCV pre-pass applied during evidence video clip generation that blurs detected face regions on non-flagged individuals prior to saving to disk.

---

## 14. Baseline Architectural Decisions & Concurrency Model

The architectural baseline decisions have been formalized as follows:

1. **Pipeline Execution & Concurrency Model:**  
   - *Baseline Decision:* **Single-Process Architecture with Threaded Pipeline Runner.**  
   - *Implementation:* M4's `PipelineRunner` coordinates the OpenCV video ingestion, M1 YOLOv8 inference, and M2 ByteTrack/Rule evaluation within a dedicated background thread, dispatching `PotentialViolationPayload` events via thread-safe `asyncio.Queue` directly into FastAPI.  
   - *Rationale:* Zero network serialization overhead, shared memory frame access for keyframe/clip extraction, and zero external daemon (Redis) requirements on local laptops.

2. **Evidence Clip Encoding Engine:**  
   - *Baseline Decision:* **Dual-Fallback FFmpeg Transcoding Strategy.**  
   - *Implementation:* The evidence service checks for the system `ffmpeg` binary in `PATH` via `shutil.which('ffmpeg')` and automatically falls back to Python's bundled `imageio-ffmpeg` binary if a host binary is not detected.  
   - *Rationale:* Eliminates environment configuration failures across Windows development laptops while ensuring standards-compliant H.264 MP4 video encoding for native HTML5 browser playback.

3. **Spatial Coordinate Normalization Standard:**  
   - *Baseline Decision:* **Hybrid Normalization Architecture.**  
   - *Implementation:* M1 outputs raw pixel coordinates `[x1, y1, x2, y2]` based on native frame resolution (simplifying native detector metrics and bounding box drawing). M2's Input Adapter immediately converts these into normalized floating-point coordinates $[0.0, 1.0]$ ($x_{\text{norm}} = x / W, y_{\text{norm}} = y / H$). All virtual zone polygons, tripwires, and downstream incident metadata transmitted to M4 and M3 operate strictly in normalized $[0.0, 1.0]$ space.  
   - *Rationale:* Decouples zone geometry and UI drawing from camera sensor resolution changes and canvas display scaling.
