# Phase 06 — Camera Configuration and Management

**Document ID:** `M4-PHASE-06`  
**Track:** M4 — Integration / Backend / System Engineer (Vaibhav)
**Estimated Duration:** Days 19–21 (Stage 4 Master Timeline)  
**Deliverables:** Camera management backend services, operational health monitoring, reference snapshot generation (`GET /cameras/{id}/snapshot`), stream credential sanitization, and dual source-type support (`RECORDED_FILE` vs. `RTSP_STREAM`).

---

## 1. Phase Objective
Implement the backend camera management layer and stream configuration services adhering to `DATABASE_SCHEMA.md` and `BACKEND_API_SPEC.md` Section 3. This phase provides endpoints to list registered campus surveillance cameras, report real-time operational health (active/inactive status, FPS, resolution), serve frozen JPEG reference snapshots for the M3 polygon zone editor, sanitize sensitive stream credentials from API responses, and provide a reliable recorded-video fallback mode.

---

## 2. Why This Phase Exists
A surveillance system relies on video input sources distributed across campus. If a camera loses network connectivity or fails to decode, the backend must detect the disruption and inform operators immediately. Phase 06 guarantees:
- Hardware visibility: Proctors can query camera resolution, native frame rate, and operational status.
- Privacy & security: Internal network passwords in RTSP URIs (`rtsp://admin:pass123@...`) are stripped before sending responses to client browsers.
- Development resilience: If live physical IP cameras are unavailable in the development laboratory, the backend seamlessly ingests pre-recorded MP4 files, maintaining identical downstream processing.

---

## 3. Prerequisites
- Completion of Phase 03 (Database Implementation) and Phase 04 (API Layer).
- Camera specifications from [Backend API Specification (`BACKEND_API_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md) Section 3.

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** Ingests frames decoded from configured cameras.
- **M2 Dependency (Tracking & Rule Engine):** Camera IDs associate tracks and rules.
- **M3 Dependency (Frontend / Dashboard):** Consumes `GET /cameras` and `GET /cameras/{id}/snapshot`.
- **External & System Dependencies:** OpenCV (`cv2`), SQLite3 / PostgreSQL.

---

## 5. Inputs
- Camera registration entity schema from `DATABASE_SCHEMA.md` Section 3.2:
  ```json
  {
    "camera_id": "CAM_CORRIDOR_01",
    "display_name": "Academic Block A - Floor 2",
    "source_type": "RECORDED_FILE",
    "source_uri": "data/videos/corridor_test_01.mp4",
    "native_fps": 30.0,
    "resolution": {"width": 1920, "height": 1080},
    "is_active": true
  }
  ```

---

## 6. Detailed Implementation Tasks

### 6.1 Stream Credential Sanitization Utility
Create `app/core/security.py` helper to sanitize camera URIs:
```python
import re

def sanitize_stream_uri(uri: str) -> str:
    # Masks username:password in RTSP or HTTP stream URIs.
    if not uri:
        return ""
    # Matches scheme://user:pass@host...
    return re.sub(r'(://)([^:]+):([^@]+)@', r'\1***:***@', uri)
```

### 6.2 Camera Service Implementation (`app/services/camera_service.py`)
Implement domain logic for camera operations:
- `get_all_cameras(db)`: Queries `cameras` table; maps models to `CameraResponse` schemas with masked `source_uri` and real-time operational status.
- `get_camera_by_id(db, camera_id)`: Retrieves single camera record.
- `extract_snapshot(db, camera_id)`:
  - Opens `source_uri` using `cv2.VideoCapture`.
  - Reads the first valid decoded frame.
  - Encodes frame to JPEG buffer: `_, buffer = cv2.imencode('.jpg', frame)`.
  - Caches JPEG on filesystem at `data/evidence/snapshots/{camera_id}_ref.jpg`.
  - Returns file path for HTTP transmission.

### 6.3 Snapshot Endpoint Handler (`app/api/v1/endpoints/cameras.py`)
Implement `GET /api/v1/cameras/{camera_id}/snapshot`:
- Checks if cached snapshot exists. If not, calls `camera_service.extract_snapshot()`.
- Returns binary stream with header `Content-Type: image/jpeg` and `Cache-Control: public, max-age=60`.
- If camera stream cannot be opened: raises `AppException("STREAM_UNAVAILABLE", "Could not decode frame from camera source", 404)`.

### 6.4 Operational Status vs. Configuration Separation
- **Configuration State:** Persisted in database (`camera_id`, `display_name`, `source_type`, `resolution`).
- **Operational Status:** Calculated dynamically in memory based on whether the pipeline worker has decoded a frame within the last 10 seconds (`is_streaming_healthy: bool`).

---

## 7. Expected Technical Outputs
1. Completed `CameraService` managing camera querying and snapshot generation.
2. Sanitized camera API responses preventing credential leakage.
3. Functional `GET /cameras` and `GET /cameras/{id}/snapshot` endpoints.
4. Robust fallback using local MP4 test videos when RTSP hardware is offline.

---

## 8. Files, Modules, and Components Created or Modified
- `backend/app/services/camera_service.py`
- `backend/app/api/v1/endpoints/cameras.py`
- `backend/app/schemas/camera.py`
- `backend/tests/api/test_cameras.py`

---

## 9. Data and API Requirements
- `GET /api/v1/cameras`
- `GET /api/v1/cameras/{camera_id}/snapshot`

---

## 10. Integration Points
- Upstream: Consumes `Camera` table from Phase 03.
- Downstream: Provides reference frames to M3 Canvas Zone Editor (Phase 10) and video inputs to Pipeline Orchestrator (Phase 07).

---

## 11. Acceptance Criteria
- [ ] `GET /api/v1/cameras` returns list of all registered campus cameras.
- [ ] Passwords in RTSP URIs are strictly masked (e.g. `rtsp://***:***@192.168.1.100/...`).
- [ ] `GET /api/v1/cameras/{camera_id}/snapshot` returns a valid JPEG image binary stream (`image/jpeg`).
- [ ] Requesting snapshot for a non-existent camera ID returns HTTP 404.
- [ ] System handles `RECORDED_FILE` source types seamlessly, extracting frames from local MP4 files.

---

## 12. Tests and Verification
- Execute `pytest tests/api/test_cameras.py` testing camera listing, URI sanitization, and snapshot extraction.
- Verify image decoding validity via `cv2.imdecode` on the returned snapshot bytes.

---

## 13. Parallel Work Possible with Other Members
- M3 can test the interactive Zone Canvas Editor (`/rules`) against live reference snapshots returned by `/cameras/{id}/snapshot`.
- M4 continues with pipeline orchestration in Phase 07.

---

## 14. What This Phase Unblocks
- Unblocks Phase 07 (Video Ingestion & Orchestration) and Phase 10 (Rule Configuration).

---

## 15. Potential Blockers and Failure Modes
- Slow snapshot generation if OpenCV attempts to connect to an unreachable RTSP stream with long socket timeout (Mitigation: Set `cv2.CAP_PROP_OPEN_TIMEOUT_MSEC = 2000`).

---

## 16. Fallback Approach If Dependencies Are Unavailable
If video decoding fails, `camera_service` serves a static fallback test pattern image (`data/videos/corridor_test_01.jpg`) to prevent blocking frontend development.

---

## 17. Documentation Requirements
- Document camera source configuration formats (`RECORDED_FILE` vs `RTSP_STREAM`) in `backend/README.md`.
