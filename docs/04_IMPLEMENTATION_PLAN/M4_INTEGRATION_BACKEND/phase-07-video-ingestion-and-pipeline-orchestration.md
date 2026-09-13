# Phase 07 — Video Ingestion and Pipeline Orchestration

**Document ID:** `M4-PHASE-07`  
**Track:** M4 — Integration / Backend / System Engineer (Vaibhav)
**Estimated Duration:** Days 22–25 (Stage 5 Master Timeline)  
**Deliverables:** Multi-camera video ingestion worker, pipeline runner process, frame rate pacing control, lifecycle supervisor, and modular pipeline orchestrator.

---

## 1. Phase Objective
Construct the video ingestion and pipeline orchestration subsystem (`app/pipeline/orchestrator.py`). This subsystem coordinates the continuous extraction of video frames from camera sources, adapts them for M1 detection inference, channels detections to M2 tracking and rule evaluation, and forwards generated violation events to backend storage. It enforces frame rate pacing, manages camera worker lifecycles, and recovers gracefully from stream disruptions without reimplementing core AI algorithms.

---

## 2. Why This Phase Exists
M1 (AI Detection) and M2 (Tracking & Rules) are independent computational modules. Without an orchestrator, there is no mechanism to open video streams, extract sequential frames, synchronize timestamps, or distribute data between modules. Phase 07 guarantees:
- Clear separation of responsibilities: M4 manages video ingestion and multi-threading/async lifecycles, while M1 and M2 focus purely on computer vision and behavioral algorithms.
- Pacing control: When running recorded prototype video files, the orchestrator meters playback to native video speed (e.g. 30 FPS) rather than reading frames at maximum disk speed.
- Fault tolerance: If a camera stream drops, the worker attempts automatic reconnection with exponential backoff without crashing the FastAPI backend.

---

## 3. Prerequisites
- Completion of Phase 06 (Camera Configuration & Management).
- Pipeline interface contracts in [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md).

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** M1 `DetectionPipeline` / `InferenceEngine` interface.
- **M2 Dependency (Tracking & Rule Engine):** M2 `PipelineIntegration` / `TrackingEngine` interface.
- **M3 Dependency (Frontend / Dashboard):** None directly.
- **External & System Dependencies:** OpenCV (`cv2`), `asyncio`, Python `threading`.

---

## 5. Inputs
- Camera configuration records from `cameras` table (`camera_id`, `source_type`, `source_uri`, `native_fps`).
- Raw video frames: BGR numpy arrays (`np.ndarray`) of shape `(H, W, 3)`.

---

## 6. Detailed Implementation Tasks

### 6.1 Camera Worker Thread Architecture
Create `app/pipeline/camera_worker.py`:
- Each registered active camera runs inside a dedicated background worker thread (`CameraWorker`):
  - Opens video stream using `cv2.VideoCapture(source_uri)`.
  - Maintains frame sequence counter and Presentation Timestamp (PTS in milliseconds):
    $$\text{PTS}_{\text{ms}} = \frac{\text{frame\_index}}{\text{native\_fps}} \times 1000.0$$
  - Pacing Regulator: For `RECORDED_FILE` sources, measures elapsed processing time and sleeps:
    $$\Delta t_{\text{sleep}} = \max\left(0, \frac{1.0}{\text{native\_fps}} - \Delta t_{\text{elapsed}}\right)$$
  - Implements circular frame buffer retaining the last 300 frames ($\approx 10$ seconds at 30 FPS) in memory for immediate evidence clipping.

### 6.2 Pipeline Orchestrator (`app/pipeline/orchestrator.py`)
Implement the central pipeline coordinator:
```python
import threading
import time
from typing import Dict
from app.core.logging import logger
from app.pipeline.camera_worker import CameraWorker

class PipelineOrchestrator:
    def __init__(self):
        self.workers: Dict[str, CameraWorker] = {}
        self.is_running: bool = False

    def start_camera(self, camera_id: str, source_uri: str, source_type: str, native_fps: float):
        if camera_id in self.workers and self.workers[camera_id].is_alive():
            logger.warning(f"Camera worker {camera_id} already running.")
            return
        worker = CameraWorker(camera_id, source_uri, source_type, native_fps)
        self.workers[camera_id] = worker
        worker.start()
        logger.info(f"Started pipeline worker for camera {camera_id}")

    def stop_camera(self, camera_id: str):
        if camera_id in self.workers:
            self.workers[camera_id].stop()
            self.workers[camera_id].join(timeout=2.0)
            del self.workers[camera_id]
            logger.info(f"Stopped pipeline worker for camera {camera_id}")

    def shutdown(self):
        logger.info("Shutting down all pipeline workers...")
        for camera_id in list(self.workers.keys()):
            self.stop_camera(camera_id)

orchestrator = PipelineOrchestrator()
```

### 6.3 FastAPI Lifespan Event Integration
In `app/main.py`, connect orchestrator lifecycle to application startup and shutdown events:
- On Startup: Query active cameras from database and start pipeline workers.
- On Shutdown: Gracefully stop all camera workers and release OpenCV video captures.

---

## 7. Expected Technical Outputs
1. Multi-threaded `CameraWorker` with frame rate pacing and circular frame buffer.
2. `PipelineOrchestrator` managing start, stop, and status monitoring across camera streams.
3. Clean FastAPI lifespan hooks starting video ingestion automatically.
4. Frame buffer retaining 10 seconds of raw video for rapid evidence clipping.

---

## 8. Files, Modules, and Components Created or Modified
- `backend/app/pipeline/camera_worker.py`
- `backend/app/pipeline/orchestrator.py`
- `backend/app/main.py`
- `backend/tests/unit/test_orchestrator.py`

---

## 9. Data and API Requirements
- Consumes `cameras` table from database.
- Internal thread communication via thread-safe queues.

---

## 10. Integration Points
- Upstream: Consumes camera records from Phase 06.
- Downstream: Feeds raw frames into M1 detection adapter and M2 tracking adapter in Phase 12.

---

## 11. Acceptance Criteria
- [ ] Pipeline worker successfully opens local test MP4 file (`data/videos/corridor_test_01.mp4`).
- [ ] Pacing regulator maintains playback rate within $\pm 2$ FPS of native video rate (e.g. $28\text{--}32\text{ FPS}$ for a 30 FPS video).
- [ ] Circular frame buffer holds 300 frames without memory leaks or unbounded growth.
- [ ] Calling `orchestrator.shutdown()` releases all video capture handles cleanly within 2 seconds.

---

## 12. Tests and Verification
- Unit test in `tests/unit/test_orchestrator.py` verifying worker start, frame ingestion, and clean shutdown.
- Memory leak test verifying that heap consumption remains constant over 1,000 decoded frames.

---

## 13. Parallel Work Possible with Other Members
- M1 optimizes YOLO inference batching.
- M2 tests rule evaluation algorithms on pre-recorded frame sequences.
- M4 prepares event ingestion in Phase 08.

---

## 14. What This Phase Unblocks
- Unblocks Phase 08 (Violation Event Integration) and Phase 12 (M1+M2 Backend Integration).

---

## 15. Potential Blockers and Failure Modes
- High CPU usage when decoding multiple 1080p streams simultaneously (Mitigation: Option to resize frames to $1280 \times 720$ or skip every 2nd frame if CPU load $>85\%$).

---

## 16. Fallback Approach If Dependencies Are Unavailable
If real RTSP streams are unavailable, the worker loops recorded MP4 video files continuously, resetting frame index to 0 upon reaching EOF.

---

## 17. Documentation Requirements
- Document pipeline threading architecture, pacing algorithms, and buffer sizing in `backend/README.md`.
