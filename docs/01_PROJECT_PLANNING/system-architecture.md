# System Architecture

> [!NOTE]
> Solo demo build, see [DEMO_SCOPE.md](../DEMO_SCOPE.md). Sections below describe the full-scope design; deferred items are marked [DEFERRED].

**Project:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions
**Integration Lead:** Vaibhav — M4: Integration / Backend / System Engineer
**Parent:** [project-context.md](../project-context.md), [prd.md](prd.md), [tech-stack.md](tech-stack.md)

---

## 1. Architecture Goals

1. **Decoupled modules** — All 4 team members can develop, test, and benchmark independently using mock interfaces before integration.
2. **Deterministic pipeline** — Strictly sequential, auditable data flow from raw video frames to human-reviewable evidence.
3. **Noise rejection** — Stateful spatial and temporal reasoning prevents transient detector flicker from causing false alarms.
4. **Vision / Web separation** — Computationally heavy vision loops (GPU/CPU frame decoding, tensor ops, tracking) run separately from web request handling (FastAPI, DB, WebSockets).
5. **Ethical triage** — The system produces *potential violation events* with immutable evidence. Final authority always rests with human administrators.

---

## 2. Architecture Principles

- **Principle 1 (Human-in-the-Loop):** The pipeline outputs evidential incident packets. It has zero authority to issue penalties.
- **Principle 2 (Contract-First):** All data exchange across module boundaries uses statically typed, validated Pydantic schemas.
- **Principle 3 (No Single-Frame Triggers):** Every violation requires temporal persistence and/or spatial trajectory context.
- **Principle 4 (Anonymous by Default):** Subjects are identified only by ephemeral numeric session track IDs (`Track #104`). No facial recognition or biometric linkage.
- **Principle 5 (Walking Skeleton First):** The architecture supports an end-to-end MVP slice (Video → M1 → M2 → M4 → M3) before multi-rule concurrency.

---

## 3. High-Level Architecture (Presentation View)

```mermaid
flowchart LR
    subgraph S1["1. Ingestion & Vision Layer"]
        A["Campus Video<br/>(Recorded MP4/AVI)"] --> B["Video Ingestion &<br/>Preprocessing"]
        B --> C["YOLO Object Detector<br/>(person, helmet, motorcycle, vehicle, smoking cue)"]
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

## 4. Detailed Technical Architecture (Engineering View)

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
        ASSOC --> SPATIAL["Spatial Analysis Module: Point-in-Polygon & Dwell Logic"]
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
        REVIEW_ACT -->|"PATCH /api/v1/violations/{id}/review"| API
        DASH --> ZONE_UI["Zone / Polygon Drawing Tool: Canvas Polygon Editor"]
        ZONE_UI -->|"POST /api/v1/rules/zones"| API
    end
```

---

## 5. Component Details

### 5.1 Video Input Layer
- **Job:** Read video files into memory and provide a sequential frame stream with metadata (resolution, FPS, duration).
- **Input:** File path to `.mp4` / `.avi`.
- **Output:** `FramePacket(frame_index, timestamp_ms, frame_data: np.ndarray)`.
- **Deps:** OpenCV (`cv2.VideoCapture`).
- **Owner:** M1. Delivers `FramePacket` to preprocessing via Python generator or thread-safe iterator.

### 5.2 Frame Processing Layer
- **Job:** Standardize frames for inference — color conversion (BGR→RGB), letterboxing, normalization, optional frame skipping.
- **Input:** Raw `FramePacket`.
- **Output:** Standardized tensor `(1, 3, 640, 640)` for YOLO + cloned BGR frame buffer for visualization/keyframes.
- **Owner:** M1 (internal).

### 5.3 YOLO Detection Layer
- **Job:** Run deep learning inference to detect, classify, and localize target objects with bounding boxes and confidence scores.
- **Input:** Standardized image tensor `(1, 3, 640, 640)`.
- **Output:** `DetectionPayload`: List of `[x1, y1, x2, y2, confidence, class_id]` where `class_id` ∈ {person, helmet, motorcycle, vehicle, smoking_cue}.
- **Deps:** PyTorch, Ultralytics YOLO, CUDA (GPU) with CPU fallback.
- **Owner:** M1. **Primary contract boundary (M1 → M2):** Emits validated Pydantic `DetectionBatch`.

### 5.4 Multi-Object Tracking Layer
- **Job:** Associate detections across frames to maintain consistent identities. Assign persistent `track_id` values. Manage states (New, Tracked, Lost, Removed). Handle occlusions.
- **Input:** `DetectionBatch` from M1 + frame metadata.
- **Output:** `TrackedBatch`: `[track_id, class_name, track_state, confidence, bbox_normalized, centroid_normalized, velocity_norm_per_sec]`.
- **Deps:** ByteTrack/BoT-SORT, NumPy, SciPy (Kalman Filter).
- **Owner:** M2 (internal).

### 5.5 Track History Buffer
- **Job:** Maintain a rolling temporal window (last $K = 90$ frames ≈ 3 seconds at 30 FPS) of trajectory coordinates, centroid history, and bounding box scale per active track. Auto-purges terminated tracks.
- **Input:** `TrackedBatch` each frame.
- **Output:** `TrackHistory(track_id, class_name, first_seen_ms, last_seen_ms, total_frames_active, trajectory)`.
- **Owner:** M2 (internal). Exposes queries to Spatial/Temporal/Association modules.

### 5.6 Object Association Module
- **Job:** Link related tracked objects:
  - **Person ↔ Smoking Cue:** Correlates smoking evidence with person's upper-body region across frames.
  - **Rider ↔ Vehicle ↔ Helmet:** Correlates person on motorcycle, checks for associated helmet on head region.
  - **Vehicle ↔ Parking Zone:** Correlates vehicle/motorcycle tracks with configured no-parking polygons.
- **Input:** Active `TrackedBatch` and current bounding boxes.
- **Output:** `AssociationGraph`: parent-child entity mappings.
- **Owner:** M2 (internal). Feeds associated entities into Spatial Analysis.

### 5.7 Spatial Analysis Module
- **Job:** Evaluate geometric relationships between tracks and campus boundaries:
  - **Point-in-Polygon** (Restricted Area & No-Parking): Tests if track centroid is inside a configured polygon.
  - **Vehicle Containment:** Measures bounding box overlap with no-parking zones.
  - **Line Crossing** (extension): Tests if trajectory crosses a virtual tripwire.
- **Input:** `TrackHistory`, `AssociationGraph`, and active `ZoneConfiguration`.
- **Output:** `SpatialState(track_id, in_zone=[zone_id, ...], crossed_lines=[...], neighbor_count)`.
- **Deps:** OpenCV (`pointPolygonTest`) or Shapely, NumPy.
- **Owner:** M2 (internal).

### 5.8 Temporal Analysis Module
- **Job:** Apply temporal filtering to prevent instant false alarms:
  - Restricted zone dwell ≥2.0s
  - Smoking evidence persistence ≥3.0s
  - Helmet absence persistence ≥1.0s
  - No-parking stationary dwell ≥5.0s
- **Input:** Frame-by-frame `SpatialState` and timestamps.
- **Output:** `TemporalEvaluation(track_id, rule_type, sustained_duration_sec, confidence_weight)`.
- **Owner:** M2 (internal). Triggers rule evaluation.

### 5.9 Behavior & Feature Analysis Module
> [!NOTE]
> "Behavior analysis" here is **not** a black-box AI model. It consists of explicit, verifiable feature extractors built from trajectory kinematics, spatial containment, and object association:
> 1. **Smoking State Machine** `[DEFERRED]`**:** Smoking evidence associated with person track for ≥3.0s → potential smoking violation.
> 2. **Helmet Evaluator** `[DEFERRED / OPTIONAL]`**:** Person on motorcycle without helmet for ≥1.0s → potential helmet violation.
> 3. **Parking Dwell Accumulator:** Vehicle in no-parking polygon with near-zero displacement for ≥5.0s → potential no-parking violation.
> 4. **Zone Trespass Accumulator:** Person centroid inside restricted polygon for >2.0s → potential zone violation.

- **Input:** `TemporalEvaluation`, `AssociationGraph`, camera scale parameters.
- **Output:** `BehaviorFeature(track_id, metric_name, computed_value, threshold, is_anomalous)`.
- **Owner:** M2 (internal). Feeds the Rule Engine.

### 5.10 Rule Engine
- **Job:** Match incoming `BehaviorFeature` and `TemporalEvaluation` payloads against loaded rule definitions. Maintains cooldown timers to prevent duplicate alerts for the same track.
- **Input:** Behavioral features, spatial states, active rule config.
- **Output:** `RuleMatchSignal(rule_id, rule_type, primary_track_id, camera_id, timestamp)`.
- **Owner:** M2 (internal). Triggers Violation Event Generator.

### 5.11 Potential Violation Event Generation
- **Job:** Assemble the complete incident metadata packet — unique UUID, camera ID, rule category, track IDs, bounding boxes, spatial coordinates, confidence, and trigger timestamp.
- **Input:** `RuleMatchSignal` + contextual data from M2.
- **Output:** Validated `PotentialViolationEvent` (Pydantic schema).
- **Owner:** M2. **Primary contract boundary (M2 → M4):** Dispatched via thread-safe `asyncio.Queue`.

### 5.12 Evidence Generation Subsystem
- **Job:** Compile visual proof for each violation:
  - **Keyframe:** Extract trigger frame, render bounding boxes and zone overlays, save as `.jpg`.
  - **Video Clip:** Extract rolling frame buffer (default: 3s pre + 5s post = 8s clip).
  - **Encoding:** Transcode via FFmpeg with H.264 for native HTML5 `<video>` playback.
- **Input:** `PotentialViolationEvent` + raw frame buffer.
- **Output:** `storage/keyframes/KEY_<id>.jpg` and `storage/clips/CLIP_<id>.mp4` + URI paths.
- **Deps:** OpenCV (`cv2.imwrite`), FFmpeg.
- **Owner:** M4 (with M2 coordination on frame buffer access).

### 5.13 Backend / API Service
- **Job:** RESTful API and WebSocket broadcast hub. Handles data validation, database persistence, static media delivery, and authentication.
- **Input:** HTTP requests from M3, internal event payloads from M2/Evidence.
- **Output:** JSON REST responses, binary media streams, WebSocket JSON broadcasts.
- **Deps:** FastAPI, Uvicorn, Pydantic, Starlette.
- **Owner:** M4. **Primary contract boundary (M4 → M3).**

### 5.14 Database Service
- **Job:** ACID-compliant storage for users, cameras, zones, rules, violations, evidence references, and review audit logs.
- **Strategy:** SQLAlchemy ORM + SQLite WAL (demo default) with PostgreSQL migration `[DEFERRED]` via connection string.
- **Owner:** M4 (internal). Encapsulated behind repository/service classes.

### 5.15 WebSocket Alert Manager
- **Job:** Maintain active WebSocket connections with browsers. Broadcast `NEW_VIOLATION` events instantly when incidents are written. Handle heartbeats and reconnections.
- **Output:** `{"event": "NEW_VIOLATION", "data": {...}}`.
- **Owner:** M4.

### 5.16 Frontend Dashboard
- **Job:** Administrative SPA showing real-time notifications, searchable/filterable incident history, and camera status cards.
- **Deps:** React + Vite, HTML5, CSS3, TypeScript.
- **Owner:** M3. Consumes M4 endpoints.

### 5.17 Admin Review & Evidence Viewer
- **Job:** Human-in-the-loop review interface:
  - Side-by-side keyframe + embedded HTML5 video player.
  - Incident details: camera, timestamp, rule type, confidence, track ID.
  - Review actions: update status (Confirmed / Dismissed / Under Investigation) + review notes.
- **Output:** `PATCH /api/v1/violations/{id}/review`.
- **Owner:** M3.

---

## 6. Configuration System

### 6.1 Three Configuration Scopes
1. **System Environment** (`.env`) — DB path, storage directories, JWT secret, debug flags.
2. **Camera Config** (database) — Loaded at pipeline start: camera ID, location, source path, FPS, resolution.
3. **Rule & Zone Config** (database) — JSON schemas defining spatial polygons, tripwires, and threshold constants.

### 6.2 Camera Configuration Example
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

### 6.3 Rule & Zone Configuration Example
```json
{
  "rule_config_id": "RC_RESTRICTED_SERVER_01",
  "camera_id": "CAM_CORRIDOR_01",
  "rule_type": "RESTRICTED_AREA",
  "target_class": "person",
  "geometry": {
    "geometry_type": "POLYGON",
    "vertices_normalized": [[0.25, 0.30], [0.45, 0.30], [0.45, 0.75], [0.25, 0.75]]
  },
  "parameters": {
    "dwell_time_seconds": 2.0,
    "cooldown_seconds": 30.0
  },
  "is_enabled": true
}
```

---

## 7. End-to-End Data Flow

### 7.1 Video-to-Violation Sequence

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
    Rules->>Evid: PotentialViolationEvent(violation_id, rule_type, track_id)
    Evid->>Evid: Render Keyframe (.jpg) & Transcode Buffer Clip (.mp4 via FFmpeg)
    Evid->>DB: Store Incident Record(violation_id, metadata, media_uris)
    DB->>UI: WebSocket Broadcast: NEW_INCIDENT(payload)
    UI->>UI: Increment Alert Badge & Render Alert Card
    Admin->>UI: Clicks Alert Card, Opens Evidence Viewer
    UI->>DB: GET /api/v1/violations/{id} & Stream Video Clip
    Admin->>UI: Submits Triage Decision (Status: Confirmed, Note: "Verified")
    UI->>DB: PATCH /api/v1/violations/{id}/review
    DB-->>UI: 200 OK (Audit Log Saved)
```

### 7.2 Configuration Flow `[DEFERRED — Demo uses config/rules.yaml]`
1. Admin draws a polygon over a camera reference frame in the M3 frontend.
2. M3 sends `POST /api/v1/rules/zones` with polygon vertices.
3. M4 validates vertex bounds, saves to DB, and publishes a config reload event.
4. M2 reloads the zone registry into its Spatial Analysis module without restarting.

---

## 8. Error Handling

| Failure | Layer | Detection | Recovery |
|---|---|---|---|
| Corrupted frame / EOF | Video (M1) | `cv2.VideoCapture.read()` returns `False` | Log end of stream; flush buffers; mark run complete; don't crash |
| Missed detection | Detection (M1) | Single-frame loss for ongoing track | M2 Kalman filter extrapolates up to $K_{\text{lost}} = 30$ frames |
| Track ID switch | Tracking (M2) | Occlusion causes ID swap | Rule engine uses spatial zone status + temporal re-verification |
| FFmpeg failure | Evidence (M4) | Non-zero exit code | Fall back to keyframe-only; set clip URI to `NULL`; log error |
| WebSocket disconnect | Alerts (M4) | Client closes browser / network drop | Unregister dead socket; alerts stay in DB; client catches up on reconnect |
| Database lock | Database (M4) | Concurrent write collision | SQLite WAL mode + exponential retry backoff in SQLAlchemy session |

---

## 9. System Boundaries & Module Ownership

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
│  - Spatial Polygon & Dwell Zone Testing                  │
│  - Entity Association (Person-Smoking, Rider-Helmet)     │
│  - Rule Engine & Potential Violation Event Generation    │
└────────────────────────────┬─────────────────────────────┘
                             │ PotentialViolationEvent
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
│  - Zone/Polygon Interactive Drawing Canvas               │
│  - Administrative Review Action Submission               │
└──────────────────────────────────────────────────────────┘
```

---

## 10. Privacy & Security Architecture

1. **Ephemeral IDs:** Tracking IDs are integers generated per video session, never linked to student identity.
2. **No Facial Biometrics:** No facial landmark detection, alignment, or embeddings computed or stored.
3. **Evidence Access Control:** Media files in `storage/` are served via authenticated FastAPI routes only.
4. **Immutable Audit Trail:** Every status change creates a `ReviewAuditLog` record with `admin_id`, `previous_status`, `new_status`, `review_timestamp`, and `notes`.

---

## 11. Scalability (Academic Scope)

- **Frame Processing Stride:** Configurable frame skipping (e.g., every 2nd or 3rd frame for YOLO while interpolating tracker state) for real-time speed on consumer GPUs.
- **In-Memory Frame Buffer:** Fixed-size circular buffer (`collections.deque(maxlen=240)`) holds recent frames (8s at 30 FPS) for instant evidence clip extraction without disk thrashing.
- **Zero-Broker Concurrency:** Python's native `asyncio` + `threading` provides sufficient throughput for recorded multi-video feeds without external broker (RabbitMQ/Redis) overhead.

---

## 12. MVP Architecture ("Walking Skeleton")

The MVP touches every layer with the smallest possible subset:

- **Video:** Single recorded file (`corridor_restricted_test.mp4`)
- **Detection (M1):** Single class: `person`
- **Tracking (M2):** ByteTrack with persistent track IDs
- **Rule (M2):** Restricted-Area Entry — one polygon, 2-second dwell threshold
- **Violation (M2):** Emits event with keyframe snapshot
- **Backend (M4):** FastAPI receives event, writes to SQLite, saves keyframe
- **Frontend (M3):** Basic dashboard showing incident card + keyframe + "Reviewed" button

This validates all three contract boundaries (M1→M2, M2→M4, M4→M3) in the first milestone before complex rules are added.

---

## 13. Future Architecture Extensions (Optional) `[DEFERRED]`

- **Pose Estimation Tap:** Plugin between M1 and M2 injecting 17 COCO body keypoints for posture validation.
- **RTSP Stream Worker:** Replace file reader with OpenCV/GStreamer RTSP thread with auto-reconnection.
- **Dynamic Face Blurring:** OpenCV pre-pass during evidence clip generation that blurs non-flagged face regions.

---

## 14. Baseline Architectural Decisions

1. **Pipeline Execution Model:**
   - *Decision:* Single-process architecture with threaded pipeline runner.
   - *How:* M4's `PipelineRunner` coordinates OpenCV ingestion, M1 YOLO inference, and M2 tracking/rules in a background thread. Events dispatched via thread-safe `asyncio.Queue` to FastAPI.
   - *Why:* Zero network serialization overhead, shared memory frame access for evidence, no external daemon (Redis) needed on laptops.

2. **Evidence Clip Encoding:**
   - *Decision:* Dual-fallback FFmpeg transcoding.
   - *How:* Checks for system `ffmpeg` via `shutil.which('ffmpeg')`; falls back to Python's bundled `imageio-ffmpeg`.
   - *Why:* Eliminates FFmpeg install failures across Windows dev laptops while ensuring H.264 MP4 for HTML5 playback.

3. **Coordinate Normalization:**
   - *Decision:* Normalized $[0.0, 1.0]$ contract boundary.
   - *How:* M1 converts detections to normalized $[0.0, 1.0]$ space ($x_{\text{norm}} = x / W$) in its Contract 1 output adapter, and M2 validates bounds. All zone polygons, tripwires, and downstream metadata operate in normalized space.
   - *Why:* Decouples zone geometry and UI drawing from camera resolution changes and display scaling.
