# Phase 14 — End-to-End Pipeline Integration

**Document ID:** `M4-PHASE-14`  
**Track:** M4 — Integration / Backend / System Engineer (Vaibhav)
**Estimated Duration:** Days 48–50 (Stage 8 Master Timeline)  
**Deliverables:** Milestone 1 complete vertical slice, multi-module pipeline execution (Video $\rightarrow$ M1 $\rightarrow$ M2 $\rightarrow$ M4 $\rightarrow$ M3), automated pipeline runner script, and telemetry instrumentation.

---

## 1. Phase Objective
Execute the primary engineering milestone of the project: the **End-to-End Vertical Slice**. This phase connects all four modules into a unified, operational surveillance pipeline: ingesting recorded corridor test video, extracting frames, executing M1 person detection, performing M2 ByteTrack tracking, evaluating the M2 Restricted-Area polygon rule, persisting the resulting violation in M4's database, generating keyframe and video evidence, pushing a real-time WebSocket alert to the M3 dashboard, and completing human proctor review.

---

## 2. Why This Phase Exists
A final-year engineering project cannot succeed by developing four isolated modules that are only tested together days before final evaluation. Attempting all six surveillance rules simultaneously introduces overwhelming diagnostic complexity. Phase 14 guarantees:
- Single vertical slice proof: Validates one rule (**Restricted-Area Entry**) completely through all architectural layers.
- Early bug detection: Identifies synchronization delays, coordinate scaling errors, and transaction race conditions weeks before final submission.
- Academic defensibility: Demonstrates a fully working, explainable system for committee checkpoints.

---

## 3. Prerequisites
- Completion of M1 Detector Pipeline (M1 Phase 04).
- Completion of M2 Tracking and Restricted-Area Rule (M2 Phase 03 & 04).
- Completion of M3 Dashboard and Evidence Workspace (M3 Phase 04 & 07).
- Completion of M4 Pipeline Integration (M4 Phase 07, 08, 09, 12, 13).

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** Person detection inference on video frames.
- **M2 Dependency (Tracking & Rule Engine):** ByteTrack track maintenance and polygon zone evaluation.
- **M3 Dependency (Frontend / Dashboard):** Real-time UI rendering and review action submission.
- **External & System Dependencies:** GPU / CPU compute, SQLite / PostgreSQL, FFmpeg.

---

## 5. Inputs
- Test video asset: `data/videos/corridor_test_01.mp4` (1080p, 30 FPS, containing a person walking into a designated restricted server room zone and remaining $>2$ seconds).
- Active restricted zone rule configuration in database: `RC_SERVER_ROOM_01`.

---

## 6. Detailed Implementation Tasks

### 6.1 The 10-Step Vertical Slice Execution Flow
```
[ Step 1: Video Ingestion ]
    └─ CameraWorker reads corridor_test_01.mp4 at 30 FPS.
[ Step 2: M1 Person Detection ]
    └─ M1 YOLO model detects person (bounding box, confidence = 0.91).
[ Step 3: M2 Object Tracking ]
    └─ M2 ByteTrack assigns Track #104, persisting across frames.
[ Step 4: M2 Rule Evaluation ]
    └─ Track #104 enters restricted zone polygon; dwell time exceeds 2.0s.
[ Step 5: Event Emission ]
    └─ M2 emits PotentialViolationPayload (Contract 5) to M4 ingestion queue.
[ Step 6: M4 Persistence & Evidence Generation ]
    └─ M4 saves incident in violations table; FFmpeg creates KEY_*.jpg and CLIP_*.mp4.
[ Step 7: Real-Time Alert Broadcast ]
    └─ WebSocket pushes NEW_INCIDENT alert to connected clients.
[ Step 8: M3 Dashboard Live Alert ]
    └─ Animated alert card appears on proctor dashboard with audible chime.
[ Step 9: Evidence Inspection ]
    └─ Proctor opens incident detail, inspects keyframe, and scrubs video clip.
[ Step 10: Human-in-the-Loop Review ]
    └─ Proctor submits "Confirm Incident" with notes; status updates to CONFIRMED.
```

### 6.2 End-to-End Orchestrator Runner (`scripts/run_pipeline.py`)
Create unified execution script:
```python
import asyncio
from app.db.session import SessionLocal
from app.pipeline.orchestrator import orchestrator
from app.models.camera import Camera
from app.core.logging import logger

def start_surveillance_pipeline():
    db = SessionLocal()
    try:
        active_cameras = db.query(Camera).filter(Camera.is_active == True).all()
        logger.info(f"Starting surveillance pipeline for {len(active_cameras)} active cameras...")
        for cam in active_cameras:
            orchestrator.start_camera(cam.camera_id, cam.source_uri, cam.source_type, cam.native_fps)
    finally:
        db.close()

if __name__ == "__main__":
    start_surveillance_pipeline()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        orchestrator.shutdown()
```

### 6.3 Telemetry & Diagnostic Logging
- Log latency across pipeline stages:
  - Detection Latency ($t_{\text{det}}$): $\approx 15\text{--}30\text{ms}$.
  - Tracking Latency ($t_{\text{track}}$): $\approx 3\text{--}5\text{ms}$.
  - Rule Evaluation Latency ($t_{\text{rule}}$): $\approx 1\text{ms}$.
  - Event-to-Database Latency ($t_{\text{persist}}$): $\approx 10\text{ms}$.
  - Evidence Generation Time ($t_{\text{clip}}$): $\approx 1.5\text{--}3.0\text{s}$.
  - Total latency from trigger to dashboard alert: $<500\text{ms}$.

---

## 7. Expected Technical Outputs
1. Fully functioning vertical slice demonstrated on recorded corridor video.
2. Persisted violation record in database with linked keyframe and playable video clip.
3. Live alert card dynamically appearing in M3 dashboard via WebSockets.
4. Authoritative review action changing status to `CONFIRMED` and creating audit trail.

---

## 8. Files, Modules, and Components Created or Modified
- `backend/scripts/run_pipeline.py`
- `backend/app/pipeline/orchestrator.py`
- `backend/tests/integration/test_end_to_end_vertical_slice.py`

---

## 9. Data and API Requirements
- Full integration across all module contracts (Contracts 1, 3, 5, and REST/WS APIs).

---

## 10. Integration Points
- Unifies M1, M2, M3, and M4 into a single coherent system.

---

## 11. Acceptance Criteria
- [ ] Running `run_pipeline.py` on `corridor_test_01.mp4` processes video without crashes.
- [ ] When the target person remains in the restricted server room zone $>2.0$ seconds, a violation event is generated.
- [ ] Database contains the new violation with `review_status="PENDING_REVIEW"`.
- [ ] Video evidence clip is playable and keyframe image shows annotated bounding box.
- [ ] M3 Dashboard renders the alert card within 1 second of occurrence.
- [ ] Submitting "Confirm Incident" in M3 successfully updates database status to `CONFIRMED`.

---

## 12. Tests and Verification
- Execute `pytest tests/integration/test_end_to_end_vertical_slice.py` running automated headless verification.
- Conduct live manual team rehearsal walkthrough.

---

## 13. Parallel Work Possible with Other Members
- Team members observe vertical slice and identify fine-tuning requirements (e.g. threshold adjustments or bounding box smoothing).

---

## 14. What This Phase Unblocks
- Unblocks Phase 15 (System Testing & Multi-Rule Expansion).

---

## 15. Potential Blockers and Failure Modes
- Pipeline worker starvation if video decoding thread blocks API event loop (Mitigation: Use separate OS threads for OpenCV decoding).

---

## 16. Fallback Approach If Dependencies Are Unavailable
If live detection stalls, use pre-recorded detection JSON sequence to verify tracking, persistence, and dashboard alert delivery.

---

## 17. Documentation Requirements
- Document vertical slice execution steps and diagnostic commands in `backend/README.md`.
