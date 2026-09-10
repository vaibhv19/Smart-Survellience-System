# Phase 06: Milestone 1 Core Integration — First End-to-End Rule Pipeline (Recorded Video to Potential Violation)

## 1. Phase Title
**Phase 06: Subsystem Integration Checkpoint — First Complete Rule Pipeline Integration (Milestone 1 Core)**

---

## 2. Purpose
The purpose of this phase is to execute the critical primary integration checkpoint for the entire project: **Milestone 1 / Vertical Slice 1 (Restricted-Zone Entry)**. Before implementing additional violation rules, the four engineering tracks must prove that the walking skeleton functions reliably: Recorded Video $\to$ M1 YOLO Detection $\to$ M2 ByteTrack $\to$ M2 Restricted-Zone Evaluation $\to$ M2 Potential Violation Emission $\to$ M4 Backend Ingestion. M2's objective is to wire its detection adapter, tracking engine, and restricted-zone rule into a cohesive pipeline runner that processes continuous video and dispatches validated events.

---

## 3. Objective
1. Wire M1's `DetectionAdapter` output directly into M2's `ByteTracker` and `RestrictedZoneRule` without intermediate file serialization.
2. Execute continuous tracking and rule evaluation on benchmark clip `campus_restricted_entry_01.mp4`.
3. Assert that a student entering the restricted server room zone triggers exactly one `PotentialViolationEvent` at trigger frame ($t \approx 7.0\text{s}$, after 2.0s dwell time).
4. Verify event payload conformance against M4's ingestion schema (`MODULE_INTERFACE_CONTRACT.md` Contract 5).
5. Measure combined vision-to-rule execution latency and establish end-to-end timing stability.

---

## 4. Prerequisites
- M1 Phase 07 completed (`DetectionAdapter` available with real or mock weights).
- M2 Phase 05 completed (`RestrictedZoneRule` operational).
- Benchmark video `campus_restricted_entry_01.mp4` available.

---

## 5. Dependencies on Previous M2 Phases
- **M2 Phases 01–05:** Full tracking and restricted-zone stack operational.

---

## 6. Dependencies on M1
- **Real/Mock Detection Stream:** Conforming to Contract 1 `DetectionBatch`.

---

## 7. Dependencies on M4
- **Ingestion Endpoint Handoff:** Confirmation of `ViolationIngestionService` interface.

---

## 8. Tasks
- [ ] Task 6.1: Author local pipeline integration runner `services/tracking/src/pipeline_runner.py`.
- [ ] Task 6.2: Wire frame-by-frame loop: `frame` $\to$ `DetectionAdapter` $\to$ `ByteTracker` $\to$ `RestrictedZoneRule`.
- [ ] Task 6.3: Implement event callback mechanism forwarding generated events to standard logger or HTTP mock client.
- [ ] Task 6.4: Execute end-to-end integration test on `campus_restricted_entry_01.mp4`.
- [ ] Task 6.5: Verify timing: event `trigger_pts_ms` matches exact frame when dwell time reaches $2.0\text{s}$.
- [ ] Task 6.6: Conduct formal Milestone 1 synchronization review with M1 and M4 leads.

---

## 9. Detailed Implementation Activities

### 9.1 Local Integration Pipeline Runner (`src/pipeline_runner.py`)
```python
import cv2
import time
from typing import Callable, Optional, List
from src.adapter import DetectionInputAdapter
from src.tracker.bytetrack import ByteTracker
from src.rules.restricted_zone import RestrictedZoneRule
from src.schemas import PotentialViolationEvent

class LocalPipelineRunner:
    '''
    Orchestrates the perception-to-rule evaluation pipeline for Milestone 1.
    Processes video frames sequentially and dispatches potential violation events.
    '''
    def __init__(
        self,
        detector_func: Callable, # Function returning DetectionBatch from M1
        zone_config: dict,
        event_callback: Optional[Callable[[PotentialViolationEvent], None]] = None
    ):
        self.detector = detector_func
        self.adapter = DetectionInputAdapter(min_confidence=0.25)
        self.tracker = ByteTracker(track_thresh=0.50, match_thresh=0.70)
        self.rule = RestrictedZoneRule(zone_config)
        self.event_callback = event_callback
        self.emitted_events: List[PotentialViolationEvent] = []

    def process_video(self, video_path: str, camera_id: str = "CAM_SERVER_ROOM"):
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise RuntimeError(f"Cannot open video: {video_path}")
            
        fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        frame_idx = 0
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
                
            pts_ms = (frame_idx / fps) * 1000.0
            
            # 1. Perception (M1)
            raw_batch = self.detector(frame, frame_idx, pts_ms, camera_id)
            
            # 2. Input Sanitization (M2 Adapter)
            valid_detections = self.adapter.sanitize_batch(raw_batch)
            
            # 3. Tracking (M2 Tracker)
            tracking_batch = self.tracker.update(valid_detections, frame_idx, pts_ms, camera_id)
            
            # 4. Rule Evaluation (M2 Rule Engine)
            events = self.rule.evaluate(
                self.tracker.active_tracks, 
                frame_idx, 
                pts_ms, 
                camera_id
            )
            
            for ev in events:
                self.emitted_events.append(ev)
                if self.event_callback:
                    self.event_callback(ev)
                    
            frame_idx += 1
            
        cap.release()
        return self.emitted_events
```

---

## 10. Expected Technical Outputs
- `services/tracking/src/pipeline_runner.py` local integration runner.
- End-to-end integration test suite `tests/test_milestone1_slice.py`.
- Formal Milestone 1 Integration Report.

---

## 11. Inputs
- Benchmark video file, detector function (live model or mock stream), zone polygon definition.

---

## 12. Outputs
- Dispatched `PotentialViolationEvent` objects verified in-memory and logged to JSON.

---

## 13. Files / Modules / Artifacts Expected to be Created
- `services/tracking/src/pipeline_runner.py`
- `services/tracking/tests/test_milestone1_slice.py`
- `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/MILESTONE_1_REPORT.md`

---

## 14. Interface / Handoff Information
- Handoff to M4: Emitted `PotentialViolationEvent` payloads are verified ready for direct ingestion by M4's FastAPI service.

---

## 15. Acceptance Criteria
- [ ] Pipeline runs continuously through 300 frames of benchmark video without memory leakage or crashes.
- [ ] Exactly 1 violation event is emitted for the restricted-zone trespasser.
- [ ] Event occurs within $\pm 3$ frames of expected theoretical dwell threshold timestamp.
- [ ] Zero duplicate events are emitted during the cooldown period.
- [ ] Processing throughput achieves $\ge 20\text{ FPS}$ on test hardware.

---

## 16. Tests
```bash
pytest services/tracking/tests/test_milestone1_slice.py -v
```

---

## 17. Metrics to Measure
- **End-to-End Pipeline Latency:** Time from frame ingestion to event emission ($< 45\text{ms}$).
- **Milestone 1 Precision:** Exactly 1 true positive, 0 false positives on benchmark clip.

---

## 18. Parallel Work Possible for M1 / M3 / M4
- **M1:** Annotating and curating secondary datasets (helmets, phones).
- **M3:** Building real-time alert ticker and connecting to M4 mock WebSocket.
- **M4:** Finalizing PostgreSQL database migrations and two-phase evidence storage.

---

## 19. What This Phase Unblocks
- **Unblocks Milestone 1 (Vertical Slice 1 Demonstration):** The entire system walking skeleton can now be demonstrated end-to-end.
- **Unblocks Development of Secondary Rules (Phases 07–11):** Secondary rules can now be built on top of a proven, stable foundation.

---

## 20. Potential Blockers
- **FPS Discrepancy between Video Metadata and OpenCV:** OpenCV reading incorrect FPS from variable framerate files.
  - *Mitigation:* Transcode benchmark videos to constant framerate (CFR, 30.0 FPS) using FFmpeg before testing.

---

## 21. Fallback Strategy
- If M1 detector is still training, execute integration test using `mock_detection_generator(scenario="restricted_person")` to prove pipeline stability ahead of weight delivery.

---

## 22. Documentation Required
- Publish `MILESTONE_1_REPORT.md` documenting test results, latency profiling, and handoff verification.

---

## 23. Definition of Done
Phase 06 is complete when the end-to-end integration test passes on real recorded video and the Milestone 1 sign-off is approved by all team members.
