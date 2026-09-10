# Module Interface Contract Specification

**Project Title:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Document ID:** `MODULE_INTERFACE_CONTRACT.md`  
**Status:** Authoritative Interface Contract  
**Version:** 1.0.0  
**Target Audience:** Engineering Team (M1, M2, M3, M4)  
**Parent Context References:** [Project Context (`PROJECT_CONTEXT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/PROJECT_CONTEXT.md), [Product Requirements Document (`PRD.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/01_PROJECT_PLANNING/PRD.md), [Technology Stack Specification (`TECH_STACK.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/01_PROJECT_PLANNING/TECH_STACK.md), [System Architecture Specification (`SYSTEM_ARCHITECTURE.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/01_PROJECT_PLANNING/SYSTEM_ARCHITECTURE.md)  

---

## 1. Document Purpose & Parallel Development Mandate

The primary purpose of this document is to eliminate inter-module development dependencies so that all four team members can write, test, and benchmark their respective subsystems in parallel from Day 1.

```
       ┌─────────────────────────────────────────────────────────────┐
       │                   Module 1: AI Detection                     │
       └──────────────────────────────┬──────────────────────────────┘
                                      │ Contract 1: DetectionBatch
                                      ▼
       ┌─────────────────────────────────────────────────────────────┐
       │             Module 2: Tracking & Rule Engine                 │
       └──────────────────────────────┬──────────────────────────────┘
                                      │ Contract 5: PotentialViolationEvent
                                      ▼
       ┌─────────────────────────────────────────────────────────────┐
       │       Module 4: Integration & Backend (Vaibhav)              │
       └──────────────────────────────┬──────────────────────────────┘
                                      │ Contract 7: REST / WebSockets
                                      ▼
       ┌─────────────────────────────────────────────────────────────┐
       │                Module 3: Frontend Dashboard                  │
       └─────────────────────────────────────────────────────────────┘
```

By adhering strictly to these statically typed, validated data contracts, **no team member needs to wait for another module to be finished**. Each engineer can construct their unit tests and features against deterministic mock generators.

### 1.1 What Each Module Must Not Depend On

To maintain strict boundary isolation:
- **Module 1 (AI Detection) must NOT depend on:**
  - Multi-object tracking state or Kalman filters (M2).
  - Zone polygon geometry, tripwire logic, or campus rules (M2).
  - Database drivers, SQL schemas, or FastAPI endpoints (M4).
  - Web UI components or browser runtime (M3).
- **Module 2 (Tracking & Rules) must NOT depend on:**
  - YOLO training weights, PyTorch training loss, or CUDA tensor memory (M1).
  - Relational database connections or SQL queries (M4).
  - Video clip disk file writing or FFmpeg subprocesses (M4).
  - Frontend canvas rendering or UI state management (M3).
- **Module 3 (Frontend Dashboard) must NOT depend on:**
  - Python runtime, OpenCV, PyTorch, or deep learning libraries.
  - Direct database queries or filesystem paths.
  - Local GPU availability or camera video decoding.
  - Must depend *only* on standardized HTTP REST and WebSocket APIs provided by M4.
- **Module 4 (Integration & Backend — Vaibhav) must NOT depend on:**
  - Model training scripts or dataset annotation pipelines (M1).
  - Frontend UI build frameworks or CSS styling (M3).
  - Manual camera frame-by-frame polygon intersection algorithms (M2).

---

## 2. Global Contract Conventions

1. **Coordinate Normalization Standard:** All bounding box coordinates `[x1, y1, x2, y2]`, polygon vertices `[x, y]`, and tripwire points are represented as **normalized floating-point numbers between `0.0` and `1.0`**, relative to frame width and height:
   $$x_{\text{norm}} = \frac{x_{\text{pixel}}}{\text{width}}, \quad y_{\text{norm}} = \frac{y_{\text{pixel}}}{\text{height}}$$
   *Rationale:* Decouples coordinate logic from video resolution changes, display scaling, and frame letterboxing.
2. **Temporal Standard:** Video time is strictly derived from **Presentation Timestamps (PTS)**:
   $$\text{timestamp\_ms} = \frac{\text{frame\_index}}{\text{native\_fps}} \times 1000$$
   Wall-clock system time (`time.time()`) is prohibited in video processing loops to guarantee deterministic behavior regardless of processing speed.
3. **Serialization & Validation Standard:** All Python payloads are defined using **Pydantic v2** models (`BaseModel`).
4. **Schema Versioning:** Every top-level schema includes a `schema_version: "1.0.0"` field. Backward-incompatible modifications require a major version bump.

---

## 3. Contract 1: Detection Output Contract (M1 $\rightarrow$ M2)

- **Producer:** Module 1 (AI Detection)
- **Consumer:** Module 2 (Tracking & Rule Engine)
- **Role:** Delivers single-frame object localizations from the YOLO inference model to the multi-object tracker.

### Schema Definition
```json
{
  "schema_version": "1.0.0",
  "camera_id": "string",
  "frame_index": "integer",
  "pts_timestamp_ms": "number",
  "native_resolution": {
    "width": "integer",
    "height": "integer"
  },
  "detections": [
    {
      "detection_id": "string",
      "class_name": "string",
      "confidence": "number",
      "bbox_normalized": [
        "number",
        "number",
        "number",
        "number"
      ]
    }
  ]
}
```

### Required Fields
- `camera_id`: Unique identifier of the video source camera.
- `frame_index`: Monotonically increasing zero-indexed frame integer.
- `pts_timestamp_ms`: Video presentation timestamp in milliseconds.
- `detections[].class_name`: Must strictly match one of: `"person"`, `"phone"`, `"helmet"`, `"motorcycle"`.
- `detections[].confidence`: Detection probability score between `0.0` and `1.0`.
- `detections[].bbox_normalized`: Coordinates formatted as `[x1, y1, x2, y2]` where `0.0 <= x1 < x2 <= 1.0` and `0.0 <= y1 < y2 <= 1.0`.

### Optional Fields
- `detections[].detection_id`: Ephemeral UUID per detection (defaults to empty string if omitted).

### Example Payload
```json
{
  "schema_version": "1.0.0",
  "camera_id": "CAM_CORRIDOR_01",
  "frame_index": 142,
  "pts_timestamp_ms": 4733.33,
  "native_resolution": {"width": 1920, "height": 1080},
  "detections": [
    {
      "detection_id": "det_142_01",
      "class_name": "person",
      "confidence": 0.894,
      "bbox_normalized": [0.342, 0.215, 0.418, 0.680]
    },
    {
      "detection_id": "det_142_02",
      "class_name": "phone",
      "confidence": 0.742,
      "bbox_normalized": [0.385, 0.310, 0.405, 0.355]
    }
  ]
}
```

### Error Conditions
- `INVALID_COORDINATES`: Emitted if any bounding box coordinate is outside `[0.0, 1.0]` or $x_2 \le x_1$. M2 discards invalid boxes and logs a warning.
- `UNKNOWN_CLASS`: Emitted if an unapproved class (e.g., `"backpack"`) is included. M2 filters out the detection.

### Mock & Stub Strategy for M2
M2 does not need M1's YOLO model to be trained or running. M2 can use a mock detection generator:
```python
# M2 can run against this mock generator immediately
def mock_detection_generator(num_frames=300):
    for i in range(num_frames):
        yield DetectionBatch(
            camera_id="MOCK_CAM",
            frame_index=i,
            pts_timestamp_ms=(i / 30.0) * 1000,
            native_resolution={"width": 1920, "height": 1080},
            detections=[
                Detection(class_name="person", confidence=0.9, bbox_normalized=[0.3 + (i * 0.001), 0.4, 0.38 + (i * 0.001), 0.85])
            ]
        )
```

---

## 4. Contract 2: Tracking Output Contract (M2 Internal / Logging)

- **Producer:** M2 Tracker Submodule (ByteTrack / BoT-SORT)
- **Consumer:** M2 Rule Engine Submodule
- **Role:** Associates detected objects across frames and assigns persistent session-level integer `track_id` values.

### Schema Definition
```json
{
  "schema_version": "1.0.0",
  "camera_id": "string",
  "frame_index": "integer",
  "pts_timestamp_ms": "number",
  "active_tracks": [
    {
      "track_id": "integer",
      "class_name": "string",
      "track_state": "string",
      "confidence": "number",
      "bbox_normalized": [
        "number",
        "number",
        "number",
        "number"
      ],
      "centroid_normalized": [
        "number",
        "number"
      ],
      "velocity_norm_per_sec": "number"
    }
  ]
}
```

### Required Fields
- `active_tracks[].track_id`: Persistent positive integer uniquely identifying the tracked entity across frames.
- `active_tracks[].track_state`: Tracking lifecycle status: `"NEW"`, `"TRACKED"`, `"LOST"`.
- `active_tracks[].centroid_normalized`: Center-bottom coordinate `[(x1 + x2)/2, y2]` (ideal for ground-plane containment).

### Example Payload
```json
{
  "schema_version": "1.0.0",
  "camera_id": "CAM_CORRIDOR_01",
  "frame_index": 142,
  "pts_timestamp_ms": 4733.33,
  "active_tracks": [
    {
      "track_id": 104,
      "class_name": "person",
      "track_state": "TRACKED",
      "confidence": 0.894,
      "bbox_normalized": [0.342, 0.215, 0.418, 0.680],
      "centroid_normalized": [0.380, 0.680],
      "velocity_norm_per_sec": 0.045
    }
  ]
}
```

---

## 5. Contract 3: Track History Representation (M2 Internal)

- **Producer:** M2 Track History Buffer
- **Consumer:** M2 Spatial & Kinematic Analyzers
- **Role:** Maintains a temporal memory queue of historical positions for each active track over a rolling window ($K = 90$ frames).

### Data Structure Representation
```python
from pydantic import BaseModel
from typing import List, Tuple

class TrajectoryPoint(BaseModel):
    frame_index: int
    pts_timestamp_ms: float
    centroid_normalized: Tuple[float, float]
    bbox_normalized: Tuple[float, float, float, float]

class TrackHistory(BaseModel):
    track_id: int
    class_name: str
    first_seen_ms: float
    last_seen_ms: float
    total_frames_active: int
    trajectory: List[TrajectoryPoint] # bounded by maxlen deque
```

---

## 6. Contract 4: Object Association Representation (M2 Internal)

- **Producer:** M2 Association Engine
- **Consumer:** M2 Rule Evaluators (Phone & Helmet Rules)
- **Role:** Represents parent-child relational bonds between primary subjects (persons, motorcycles) and secondary objects (phones, helmets).

### Schema Definition
```json
{
  "schema_version": "1.0.0",
  "camera_id": "string",
  "frame_index": "integer",
  "associations": [
    {
      "association_type": "PERSON_PHONE",
      "primary_track_id": 104,
      "secondary_class": "phone",
      "spatial_relation": "UPPER_BODY_OVERLAP",
      "overlap_iou": 0.42,
      "persistence_frame_count": 18
    },
    {
      "association_type": "RIDER_MOTORCYCLE_HELMET",
      "primary_track_id": 112,
      "secondary_class": "helmet",
      "spatial_relation": "HEAD_ZONE_ABSENT",
      "overlap_iou": 0.0,
      "persistence_frame_count": 25
    }
  ]
}
```

---

## 7. Contract 5: Potential Violation Event Schema (M2 $\rightarrow$ M4)

- **Producer:** Module 2 (Rule Engine)
- **Consumer:** Module 4 (Backend / Integration Service — Vaibhav)
- **Role:** Dispatches a structured, unconfirmed incident signal from the vision pipeline to the backend persistence and alerting layer.

### Schema Definition
```json
{
  "schema_version": "1.0.0",
  "violation_id": "string",
  "camera_id": "string",
  "rule_id": "string",
  "rule_type": "string",
  "severity": "string",
  "review_status": "string",
  "trigger_frame_index": "integer",
  "trigger_pts_ms": "number",
  "primary_track_id": "integer",
  "confidence_score": "number",
  "spatial_context": {
    "zone_id": "string",
    "trigger_point_normalized": ["number", "number"],
    "bounding_box_normalized": ["number", "number", "number", "number"]
  },
  "behavior_metadata": {
    "dwell_time_seconds": "number",
    "associated_class": "string",
    "associated_track_ids": ["integer"],
    "notes": "string"
  }
}
```

### Required Fields
- `violation_id`: Unique UUIDv4 string generated at trigger moment (serves as canonical database PK).
- `rule_type`: One of: `"RESTRICTED_AREA"`, `"PHONE_USAGE"`, `"HELMET_VIOLATION"`, `"CROWD_DENSITY"`, `"LINE_CROSSING"`, `"HIGH_SPEED_MOVEMENT"`.
- `severity`: Standard triage level: `"LOW"`, `"MEDIUM"`, `"HIGH"`.
- `review_status`: Initialized to `"PENDING_REVIEW"`.
- `trigger_pts_ms`: Video presentation timestamp (in ms) when the persistence threshold was officially breached.

### Example Payload
```json
{
  "schema_version": "1.0.0",
  "violation_id": "viol_b8c73d9e-5e32-4d2b-98cf-3c22b10934ef",
  "camera_id": "CAM_CORRIDOR_01",
  "rule_id": "RC_RESTRICTED_SERVER_01",
  "rule_type": "RESTRICTED_AREA",
  "severity": "HIGH",
  "review_status": "PENDING_REVIEW",
  "trigger_frame_index": 210,
  "trigger_pts_ms": 7000.0,
  "primary_track_id": 104,
  "confidence_score": 0.912,
  "spatial_context": {
    "zone_id": "ZONE_SERVER_ROOM",
    "trigger_point_normalized": [0.412, 0.655],
    "bounding_box_normalized": [0.380, 0.310, 0.444, 0.670]
  },
  "behavior_metadata": {
    "dwell_time_seconds": 2.5,
    "associated_class": "none",
    "associated_track_ids": [],
    "notes": "Entity remained in restricted zone exceeding threshold (2.0s)."
  }
}
```

### Mock & Stub Strategy for M4
M4 can develop all database persistence, WebSocket dispatch, and evidence compilation services using mock events:
```python
# M4 can test backend ingestion with this generator without M2
import uuid

def generate_mock_violation(rule_type="RESTRICTED_AREA"):
    return PotentialViolationEvent(
        event_id=str(uuid.uuid4()),
        camera_id="TEST_CAM_01",
        rule_id="TEST_RULE_01",
        rule_type=rule_type,
        severity="HIGH",
        trigger_frame_index=150,
        trigger_pts_ms=5000.0,
        primary_track_id=42,
        confidence_score=0.88,
        spatial_context={"zone_id": "Z1", "trigger_point_normalized": [0.5, 0.5], "bounding_box_normalized": [0.4, 0.2, 0.6, 0.8]},
        behavior_metadata={"dwell_time_seconds": 3.0, "associated_class": "none", "notes": "Mock event"}
    )
```

---

## 8. Contract 6: Evidence Metadata Schema (M4 Internal & M4 $\rightarrow$ M3)

- **Producer:** Module 4 Evidence Compiler (Vaibhav)
- **Consumer:** Module 4 Database (Vaibhav) & Module 3 Evidence Viewer
- **Role:** Associates physical media artifacts (keyframes, H.264 video clips) with an incident event.

### Schema Definition
```json
{
  "schema_version": "1.0.0",
  "violation_id": "string",
  "keyframe_url": "string",
  "clip_url": "string",
  "clip_status": "string",
  "clip_metadata": {
    "duration_seconds": "number",
    "codec": "string",
    "resolution": {
      "width": "integer",
      "height": "integer"
    },
    "start_pts_ms": "number",
    "end_pts_ms": "number"
  }
}
```

### Required Fields
- `clip_status`: Lifecycle indicator resolving the post-buffering paradox:
  - `"PENDING"`: Keyframe is available; video clip is currently buffering/transcoding.
  - `"READY"`: H.264 video clip is completely encoded and ready for browser streaming.
  - `"FAILED"`: Video encoding encountered an unrecoverable error (keyframe fallback active).

### Example Payload
```json
{
  "schema_version": "1.0.0",
  "violation_id": "viol_b8c73d9e-5e32-4d2b-98cf-3c22b10934ef",
  "keyframe_url": "/api/v1/evidence/keyframes/KEY_b8c73d9e.jpg",
  "clip_url": "/api/v1/evidence/clips/CLIP_b8c73d9e.mp4",
  "clip_status": "READY",
  "clip_metadata": {
    "duration_seconds": 8.0,
    "codec": "h264",
    "resolution": {"width": 1920, "height": 1080},
    "start_pts_ms": 4000.0,
    "end_pts_ms": 12000.0
  }
}
```

---

## 9. Contract 7: Backend API $\leftrightarrow$ Frontend Contract (M4 $\leftrightarrow$ M3)

### 7.1 WebSocket Real-Time Alert Broadcast (`ws://<host>:<port>/ws/alerts`)
- **Direction:** Server (M4) $\rightarrow$ Client (M3)
- **Trigger:** Emitted immediately upon database persistence of an incident.

#### WebSocket Event Payload (`NEW_INCIDENT`)
```json
{
  "event_type": "NEW_INCIDENT",
  "timestamp": "2026-09-10T14:32:00Z",
  "data": {
    "violation_id": "viol_b8c73d9e-5e32-4d2b-98cf-3c22b10934ef",
    "camera_id": "CAM_CORRIDOR_01",
    "camera_name": "Academic Block A - Floor 2",
    "rule_type": "RESTRICTED_AREA",
    "severity": "HIGH",
    "review_status": "PENDING_REVIEW",
    "trigger_timestamp": "2026-09-10T14:31:55Z",
    "keyframe_url": "/api/v1/evidence/keyframes/KEY_b8c73d9e.jpg",
    "clip_status": "PENDING"
  }
}
```

#### WebSocket Clip Status Update (`CLIP_READY`)
```json
{
  "event_type": "CLIP_READY",
  "timestamp": "2026-09-10T14:32:05Z",
  "data": {
    "violation_id": "viol_b8c73d9e-5e32-4d2b-98cf-3c22b10934ef",
    "clip_url": "/api/v1/evidence/clips/CLIP_b8c73d9e.mp4",
    "duration_seconds": 8.0
  }
}
```

### 7.2 REST API Specification (M4 $\leftrightarrow$ M3)

| Method | Endpoint | Description | Request Body | Response Body |
|---|---|---|---|---|
| `GET` | `/api/v1/violations` | Query historical violations with pagination & filters | Query Params (`rule_type`, `status`, `page`, `limit`) | Paginated List of Violations (JSON) |
| `GET` | `/api/v1/violations/{id}` | Fetch complete violation details & evidence URIs | None | Detailed Violation Object (JSON) |
| `PATCH` | `/api/v1/violations/{id}/review` | Submit human administrator review triage | `ReviewActionRequest` (JSON) | Updated Violation Record (JSON) |
| `GET` | `/api/v1/cameras` | List all configured camera streams & health | None | List of Camera Objects (JSON) |
| `GET` | `/api/v1/cameras/{id}/snapshot` | Fetch latest frozen reference frame for zone editor | None | Binary image (`image/jpeg`) |
| `POST` | `/api/v1/rules/zones` | Create or update virtual zone polygon | `ZoneConfigRequest` (JSON) | Created Zone Object (JSON) |

#### Administrator Review Action Request (`PATCH /api/v1/violations/{id}/review`)
```json
{
  "review_status": "CONFIRMED",
  "review_notes": "Student verified entering restricted server facility during non-lab hours."
}
```
*Valid `review_status` options:* `"PENDING_REVIEW"`, `"CONFIRMED"`, `"DISMISSED"`, `"UNDER_INVESTIGATION"`.

---

## 10. Contract 8: Rule Configuration Contract (M3 $\rightarrow$ M4 $\rightarrow$ M2)

- **Producer:** M3 (Zone Drawing Canvas UI)
- **Consumer:** M4 (Database) & M2 (Spatial Analysis Registry)
- **Role:** Persists and reloads virtual zone boundaries and tripwires without restarting the application.

### Schema Definition
```json
{
  "schema_version": "1.0.0",
  "rule_id": "RC_RESTRICTED_SERVER_01",
  "camera_id": "CAM_CORRIDOR_01",
  "rule_type": "RESTRICTED_AREA",
  "is_enabled": true,
  "geometry": {
    "geometry_type": "POLYGON",
    "vertices_normalized": [
      [0.25, 0.30],
      [0.45, 0.30],
      [0.45, 0.75],
      [0.25, 0.75]
    ]
  },
  "parameters": {
    "dwell_time_seconds": 2.0,
    "cooldown_seconds": 30.0,
    "severity": "HIGH"
  }
}
```

---

## 11. Contract 9: Camera Configuration Contract (M3 $\rightarrow$ M4 $\rightarrow$ M1)

- **Producer:** M3 / System Administrator
- **Consumer:** M4 (Database) & M1 (Video Ingestion Layer)
- **Role:** Registers recorded video files and physical camera specifications into the system.

### Schema Definition
```json
{
  "schema_version": "1.0.0",
  "camera_id": "CAM_CORRIDOR_01",
  "display_name": "Academic Block A - Floor 2 Corridor",
  "source_type": "RECORDED_FILE",
  "source_path": "data/videos/corridor_test_01.mp4",
  "native_fps": 30.0,
  "resolution": {
    "width": 1920,
    "height": 1080
  },
  "is_active": true
}
```

---

## 12. Contract 10: Authentication & User Session Boundaries (M3 $\leftrightarrow$ M4)

- **Producer:** M3 (Login View)
- **Consumer:** M4 (OAuth2 / JWT Handler)
- **Role:** Enforces secure administrative access to evidence files and review actions.

### 12.1 Login Request (`POST /api/v1/auth/login`)
```json
{
  "username": "chief_proctor",
  "password": "SecurePassword123!"
}
```

### 12.2 Login Response (`200 OK`)
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in_seconds": 28800,
  "user_profile": {
    "user_id": "usr_001",
    "username": "chief_proctor",
    "full_name": "Prof. R. K. Sharma",
    "role": "ADMINISTRATOR"
  }
}
```

---

## 13. Integration Testing & Mocking Strategy

To verify compliance against these contracts before merging, each module must pass isolated mock verification tests:

| Module | What It Tests | Mock Utilized | Acceptance Test |
|---|---|---|---|
| **M1 (AI)** | Inference output formatting | Recorded MP4 video input | Verify `DetectionBatch` conforms to Contract 1 schema with zero validation errors. |
| **M2 (Rules)** | Tracking & rule trigger logic | `mock_detection_generator()` (Contract 1) | Verify M2 processes 300 mock frames and emits `PotentialViolationEvent` (Contract 5) exactly when dwell time exceeds 2.0s. |
| **M3 (Frontend)** | Dashboard & review workflow | Mock WebSocket server & mock REST API | Verify UI displays alert cards, renders keyframe, streams video clip, and sends `PATCH /review` payload (Contract 7). |
| **M4 (Backend)** | Ingestion, storage, alerts, & DB | `generate_mock_violation()` (Contract 5) | Verify incident is written to SQLite, keyframe is indexed, WebSocket pushes alert, and REST queries return paginated incidents. |

---

## 14. Baseline Interface Standards & Data Representation

The inter-module interface representations have been formalized into Pydantic codebase contracts as follows:

1. **Bounding Box Representation:**  
   - *Confirmed Standard:* `[x1, y1, x2, y2]` (top-left $x_1, y_1$, bottom-right $x_2, y_2$).  
   - *Rationale:* Simplifies polygon containment tests and IoU overlap matrices in M2 and aligns natively with OpenCV drawing routines.
2. **Multiple Track Spatial Associations:**  
   - *Confirmed Standard:* Greedy nearest-centroid association above IoU overlap threshold of `0.25` for baseline entity pairing (phone-to-person, rider-to-motorcycle).  
   - *Rationale:* Provides deterministic, high-speed execution ($\le 1\text{ms}$) without the latency and memory overhead of multi-candidate bipartite graphs.
3. **Keyframe Bounding Box Rendering:**  
   - *Confirmed Standard:* M4 burns bounding box annotations directly into the saved JPEG keyframe image at peak violation, while preserving clean, unannotated MP4 video clips.  
   - *Rationale:* Keyframe snapshot acts as an immutable, tamper-evident audit artifact viewable outside the dashboard UI, while clean video allows unhindered temporal inspection.
