# Module Interface Contract Specification

**Project:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions
**Audience:** All team members (M1, M2, M3, M4)
**Parent:** [system-architecture.md](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/01_PROJECT_PLANNING/system-architecture.md)

---

## 1. Purpose: Parallel Development

This document eliminates inter-module dependencies so all 4 team members can write, test, and benchmark their subsystems in parallel from Day 1.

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

Each engineer builds against deterministic mock generators — **no team member needs to wait for another module**.

### 1.1 Module Boundary Rules

- **M1 must NOT depend on:** Tracking/Kalman (M2), zone polygons/rules (M2), database/API (M4), or UI (M3).
- **M2 must NOT depend on:** YOLO weights/training/CUDA tensors (M1), database/SQL (M4), FFmpeg/clip writing (M4), or frontend (M3).
- **M3 must NOT depend on:** Python/OpenCV/PyTorch, direct database queries, GPU availability. Must only consume M4's REST and WebSocket APIs.
- **M4 must NOT depend on:** Model training/annotation (M1), frontend CSS/build (M3), or frame-level polygon math (M2).

---

## 2. Global Conventions

1. **Coordinate Normalization:** All bounding boxes `[x1, y1, x2, y2]`, polygon vertices, and tripwire points use **normalized floats between 0.0 and 1.0**:
   $$x_{\text{norm}} = \frac{x_{\text{pixel}}}{\text{width}}, \quad y_{\text{norm}} = \frac{y_{\text{pixel}}}{\text{height}}$$

2. **Temporal Standard:** Video time uses **Presentation Timestamps (PTS)**:
   $$\text{timestamp\_ms} = \frac{\text{frame\_index}}{\text{native\_fps}} \times 1000$$
   Wall-clock `time.time()` is prohibited in video loops — guarantees deterministic behavior.

3. **Serialization:** All Python payloads use **Pydantic v2** models (`BaseModel`).

4. **Versioning:** Every schema includes `schema_version: "1.0.0"`. Breaking changes require a major version bump.

---

## 3. Contract 1: Detection Output (M1 → M2)

**Producer:** M1 (AI Detection) · **Consumer:** M2 (Tracking & Rules)
Delivers single-frame object localizations from YOLO to the tracker.

### Schema
```json
{
  "schema_version": "1.0.0",
  "camera_id": "string",
  "frame_index": "integer",
  "pts_timestamp_ms": "number",
  "native_resolution": {"width": "integer", "height": "integer"},
  "detections": [{
    "detection_id": "string",
    "class_name": "string",
    "confidence": "number",
    "bbox_normalized": ["number", "number", "number", "number"]
  }]
}
```

### Required Fields
- `camera_id`: Unique video source identifier.
- `frame_index`: Monotonically increasing zero-indexed integer.
- `pts_timestamp_ms`: Video presentation timestamp in milliseconds.
- `class_name`: Must be one of: `"person"`, `"helmet"`, `"motorcycle"`, `"vehicle"`, `"smoking_cue"`, `"cigarette"`.
- `confidence`: Detection probability 0.0–1.0.
- `bbox_normalized`: `[x1, y1, x2, y2]` where `0.0 <= x1 < x2 <= 1.0` and `0.0 <= y1 < y2 <= 1.0`.

### Optional Fields
- `detection_id`: Ephemeral UUID per detection (defaults to empty string).

### Example
```json
{
  "schema_version": "1.0.0",
  "camera_id": "CAM_CORRIDOR_01",
  "frame_index": 142,
  "pts_timestamp_ms": 4733.33,
  "native_resolution": {"width": 1920, "height": 1080},
  "detections": [
    {"detection_id": "det_142_01", "class_name": "person", "confidence": 0.894, "bbox_normalized": [0.342, 0.215, 0.418, 0.680]},
    {"detection_id": "det_142_02", "class_name": "smoking_cue", "confidence": 0.742, "bbox_normalized": [0.385, 0.310, 0.405, 0.355]}
  ]
}
```

### Error Handling
- `INVALID_COORDINATES`: Box coordinate outside [0.0, 1.0] or $x_2 \le x_1$. M2 discards invalid boxes and logs a warning.
- `UNKNOWN_CLASS`: Unapproved class (e.g., `"backpack"`). M2 filters it out.

### Mock Strategy for M2
M2 doesn't need M1's trained model. Use this mock generator:
```python
def mock_detection_generator(num_frames=300):
    for i in range(num_frames):
        yield DetectionBatch(
            schema_version="1.0.0",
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

## 4. Contract 2: Tracking Output (M2 Internal)

**Producer:** M2 Tracker (ByteTrack) · **Consumer:** M2 Rule Engine
Associates detections across frames and assigns persistent `track_id` values.

### Schema
```json
{
  "schema_version": "1.0.0",
  "camera_id": "string",
  "frame_index": "integer",
  "pts_timestamp_ms": "number",
  "active_tracks": [{
    "track_id": "integer",
    "class_name": "string",
    "track_state": "string",
    "confidence": "number",
    "bbox_normalized": ["number", "number", "number", "number"],
    "centroid_normalized": ["number", "number"],
    "velocity_norm_per_sec": "number"
  }]
}
```

### Required Fields
- `track_id`: Persistent positive integer unique across frames.
- `track_state`: `"NEW"`, `"TRACKED"`, or `"LOST"`.
- `centroid_normalized`: Center-bottom `[(x1+x2)/2, y2]` for ground-plane containment.

### Example
```json
{
  "schema_version": "1.0.0",
  "camera_id": "CAM_CORRIDOR_01",
  "frame_index": 142,
  "pts_timestamp_ms": 4733.33,
  "active_tracks": [{
    "track_id": 104,
    "class_name": "person",
    "track_state": "TRACKED",
    "confidence": 0.894,
    "bbox_normalized": [0.342, 0.215, 0.418, 0.680],
    "centroid_normalized": [0.380, 0.680],
    "velocity_norm_per_sec": 0.045
  }]
}
```

---

## 5. Contract 3: Track History (M2 Internal)

**Producer:** M2 Track History Buffer · **Consumer:** M2 Spatial & Kinematic Analyzers
Rolling temporal memory queue of historical positions per track ($K = 90$ frames).

### Data Structure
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
    trajectory: List[TrajectoryPoint]  # bounded by maxlen deque
```

---

## 6. Contract 4: Object Association (M2 Internal)

**Producer:** M2 Association Engine · **Consumer:** M2 Rule Evaluators (Smoking, Helmet, No-Parking)
Represents parent-child relational bonds between primary subjects and secondary objects/cues.

### Schema
```json
{
  "schema_version": "1.0.0",
  "camera_id": "string",
  "frame_index": "integer",
  "associations": [
    {
      "association_type": "PERSON_SMOKING_CUE",
      "primary_track_id": 104,
      "secondary_class": "smoking_cue",
      "spatial_relation": "UPPER_BODY_PROXIMITY",
      "overlap_iou": 0.35,
      "persistence_frame_count": 24
    },
    {
      "association_type": "RIDER_MOTORCYCLE_HELMET",
      "primary_track_id": 112,
      "secondary_class": "helmet",
      "spatial_relation": "HEAD_ZONE_ABSENT",
      "overlap_iou": 0.0,
      "persistence_frame_count": 25
    },
    {
      "association_type": "VEHICLE_PARKING_ZONE",
      "primary_track_id": 128,
      "secondary_class": "vehicle",
      "spatial_relation": "ZONE_CONTAINED_STATIONARY",
      "overlap_iou": 0.85,
      "persistence_frame_count": 90
    }
  ]
}
```

---

## 7. Contract 5: Potential Violation Event (M2 → M4)

**Producer:** M2 (Rule Engine) · **Consumer:** M4 (Backend — Vaibhav)
Dispatches an unconfirmed incident signal from the vision pipeline to the backend.

### Schema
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
- `violation_id`: Unique UUIDv4 string (serves as database PK).
- `rule_type`: `"SMOKING"`, `"HELMET_VIOLATION"`, `"RESTRICTED_AREA"`, `"NO_PARKING"` (or extensions `"LINE_CROSSING"`, `"HIGH_SPEED_MOVEMENT"`).
- `severity`: `"LOW"`, `"MEDIUM"`, or `"HIGH"`.
- `review_status`: Initialized to `"PENDING_REVIEW"`.
- `trigger_pts_ms`: Video PTS (ms) when the persistence threshold was breached.

### Example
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

### Mock Strategy for M4
M4 can develop all DB persistence, WebSocket dispatch, and evidence compilation using mock events:
```python
import uuid

def generate_mock_violation(rule_type="RESTRICTED_AREA"):
    return PotentialViolationEvent(
        schema_version="1.0.0",
        violation_id=f"viol_{uuid.uuid4()}",
        camera_id="TEST_CAM_01",
        rule_id="TEST_RULE_01",
        rule_type=rule_type,
        severity="HIGH",
        review_status="PENDING_REVIEW",
        trigger_frame_index=150,
        trigger_pts_ms=5000.0,
        primary_track_id=42,
        confidence_score=0.88,
        spatial_context={"zone_id": "Z1", "trigger_point_normalized": [0.5, 0.5], "bounding_box_normalized": [0.4, 0.2, 0.6, 0.8]},
        behavior_metadata={"dwell_time_seconds": 2.0, "associated_class": "none", "associated_track_ids": [], "notes": "Mock event"}
    )
```

---

## 8. Contract 6: Evidence Metadata (M4 Internal & M4 → M3)

**Producer:** M4 Evidence Compiler (Vaibhav) · **Consumer:** M4 Database & M3 Evidence Viewer
Associates physical media artifacts (keyframes, H.264 clips) with incidents.

### Schema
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
    "resolution": {"width": "integer", "height": "integer"},
    "start_pts_ms": "number",
    "end_pts_ms": "number"
  }
}
```

### `clip_status` Values
- `"PENDING"`: Keyframe available; clip is buffering/transcoding.
- `"READY"`: H.264 clip encoded and ready for streaming.
- `"FAILED"`: Encoding error (keyframe fallback active).

### Example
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

## 9. Contract 7: Backend ↔ Frontend (M4 ↔ M3)

### 7.1 WebSocket Alert Broadcast (`ws://<host>:<port>/ws/alerts`)

**Direction:** M4 → M3. Emitted immediately when an incident is persisted.

#### `NEW_INCIDENT` Event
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

#### `CLIP_READY` Event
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

### 7.2 REST API Summary

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/violations` | Query violations with pagination & filters |
| `GET` | `/api/v1/violations/{id}` | Full violation details + evidence URIs |
| `PATCH` | `/api/v1/violations/{id}/review` | Submit human review decision |
| `GET` | `/api/v1/cameras` | List all cameras and health status |
| `GET` | `/api/v1/cameras/{id}/snapshot` | Reference frame JPEG for zone editor |
| `POST` | `/api/v1/rules/zones` | Create or update virtual zone polygon |

#### Review Action (`PATCH /api/v1/violations/{id}/review`)
```json
{
  "review_status": "CONFIRMED",
  "review_notes": "Student verified entering restricted server facility during non-lab hours."
}
```
Valid statuses: `"PENDING_REVIEW"`, `"CONFIRMED"`, `"DISMISSED"`, `"UNDER_INVESTIGATION"`.

---

## 10. Contract 8: Rule Configuration (M3 → M4 → M2)

**Producer:** M3 (Zone Drawing Canvas) · **Consumer:** M4 (Database) & M2 (Spatial Analysis)
Persists and reloads virtual zone boundaries without restarting the application.

### Schema
```json
{
  "schema_version": "1.0.0",
  "rule_id": "RC_RESTRICTED_SERVER_01",
  "camera_id": "CAM_CORRIDOR_01",
  "rule_type": "RESTRICTED_AREA",
  "is_enabled": true,
  "geometry": {
    "geometry_type": "POLYGON",
    "vertices_normalized": [[0.25, 0.30], [0.45, 0.30], [0.45, 0.75], [0.25, 0.75]]
  },
  "parameters": {
    "dwell_time_seconds": 2.0,
    "cooldown_seconds": 30.0,
    "severity": "HIGH"
  }
}
```

---

## 11. Contract 9: Camera Configuration (M3 → M4 → M1)

**Producer:** M3 / System Admin · **Consumer:** M4 (Database) & M1 (Video Ingestion)
Registers recorded video files and camera specs.

### Schema
```json
{
  "schema_version": "1.0.0",
  "camera_id": "CAM_CORRIDOR_01",
  "display_name": "Academic Block A - Floor 2 Corridor",
  "source_type": "RECORDED_FILE",
  "source_uri": "data/videos/corridor_test_01.mp4",
  "native_fps": 30.0,
  "resolution": {"width": 1920, "height": 1080},
  "is_active": true
}
```

---

## 12. Contract 10: Authentication (M3 ↔ M4)

**Producer:** M3 (Login View) · **Consumer:** M4 (JWT Handler)
Enforces secure access to evidence files and review actions.

### Login Request (`POST /api/v1/auth/login`)
```json
{"username": "chief_proctor", "password": "SecurePassword123!"}
```

### Login Response (200)
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in_seconds": 28800,
  "user": {
    "user_id": "usr_001",
    "username": "chief_proctor",
    "full_name": "Prof. R. K. Sharma",
    "role": "ADMIN"
  }
}
```

---

## 13. Integration Testing & Mock Strategy

Each module must pass isolated mock verification tests before merging:

| Module | Tests | Mock Used | Acceptance Criteria |
|---|---|---|---|
| **M1** | Inference output formatting | Recorded MP4 input | `DetectionBatch` conforms to Contract 1 with zero validation errors |
| **M2** | Tracking & rule trigger logic | `mock_detection_generator()` | Emits `PotentialViolationEvent` exactly when dwell exceeds 2.0s |
| **M3** | Dashboard & review workflow | Mock WebSocket + REST | Displays alerts, renders keyframe, streams clip, sends `PATCH /review` |
| **M4** | Ingestion, storage, alerts | `generate_mock_violation()` | Incident in SQLite, keyframe indexed, WebSocket pushes alert, REST returns paginated results |

---

## 14. Baseline Interface Standards

1. **Bounding Box Format:** `[x1, y1, x2, y2]` (top-left, bottom-right). Simplifies polygon containment tests and aligns with OpenCV drawing routines.

2. **Track Association:** Greedy nearest-centroid association above IoU threshold of 0.25 for entity pairing (smoking-cue→person, rider→motorcycle, vehicle→parking-zone). Deterministic, ≤1ms execution.

3. **Keyframe Annotation:** M4 burns bounding boxes directly into the saved JPEG keyframe, while keeping MP4 video clips clean and unannotated. Keyframe is an immutable audit artifact; clean video allows unhindered temporal inspection.
