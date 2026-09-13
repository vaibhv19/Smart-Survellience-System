# Phase 02: Multi-Object Tracking Engine Integration (ByteTrack)

## 1. Phase Title
**Phase 02: Multi-Object Tracking Engine, Kalman Filter Kinematics, and Persistent Anonymous Track ID Management**

---

## 2. Purpose
The purpose of this phase is to implement the multi-object tracking engine using ByteTrack. In institutional video surveillance, single-frame detections fluctuate, disappear momentarily behind pillars, and swap locations. Tracking maintains temporal consistency by associating detections across consecutive frames, filtering noise via Kalman state estimation, and assigning a persistent, session-level integer `track_id`. Crucially, this phase guarantees strict ethical anonymity: **track IDs are ephemeral sequence numbers, never biometric or personal identities**.

---

## 3. Objective
1. Implement the ByteTrack tracking algorithm utilizing two-stage bipartite matching (high-confidence and low-confidence detection association).
2. Integrate an 8-state Kalman Filter estimating $[x, y, a, h, \dot{x}, \dot{y}, \dot{a}, \dot{h}]$ (bounding box center, aspect ratio, height, and their temporal velocities).
3. Implement track lifecycle states: `NEW` (tentative), `TRACKED` (confirmed), `LOST` (temporarily occluded), and `REMOVED` (terminated).
4. Enforce confirmation thresholds: promote a tentative track to `TRACKED` only after matching $\ge 3$ consecutive frames.
5. Provide output payloads conforming strictly to `MODULE_INTERFACE_CONTRACT.md` Contract 2 (`TrackingBatch`).

---

## 4. Prerequisites
- Phase 01 completed (`DetectionInputAdapter` operational).
- Review of [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md) Section 4.

---

## 5. Dependencies on Previous M2 Phases
- **M2 Phase 01:** Utilizing sanitized `ValidatedDetection` objects.

---

## 6. Dependencies on M1
- **Detection Stability:** High-confidence detections for initial track seeding.

---

## 7. Dependencies on M4
- None.

---

## 8. Tasks
- [ ] Task 2.1: Author Kalman Filter state estimation class in `services/tracking/src/tracker/kalman.py`.
- [ ] Task 2.2: Implement Hungarian association cost matrix using IoU in `services/tracking/src/tracker/matching.py`.
- [ ] Task 2.3: Implement `ByteTracker` class in `services/tracking/src/tracker/bytetrack.py` with two-stage association.
- [ ] Task 2.4: Implement track lifecycle transitions (`NEW` $\to$ `TRACKED` $\to$ `LOST` $\to$ `REMOVED`).
- [ ] Task 2.5: Format output into Contract 2 `TrackingBatch` Pydantic models.
- [ ] Task 2.6: Author test suite in `tests/test_bytetrack.py` verifying track ID persistence through synthetic 10-frame occlusions.

---

## 9. Detailed Implementation Activities

### 9.1 ByteTrack Association Workflow
```
Incoming Detections
       │
       ├───────────────────────────────┬───────────────────────────────┐
       ▼                                                               ▼
High Confidence (conf >= 0.50)                          Low Confidence (0.20 <= conf < 0.50)
       │                                                               │
       ▼                                                               │
Stage 1: Match with Active Tracks via IoU                              │
       │                                                               │
       ├───────────────────────────────┐                               │
       ▼                               ▼                               │
  Matched Tracks                Unmatched Tracks ◄─────────────────────┘
 (Update Kalman)                       │
                                       ▼
                         Stage 2: Match Unmatched Tracks
                         with Low-Confidence Detections via IoU
                                       │
                       ┌───────────────┴───────────────┐
                       ▼                               ▼
                 Matched Tracks                 Still Unmatched
                (Recover Occluded)              (Mark as LOST)
```

### 9.2 Core ByteTrack Engine Skeleton (`src/tracker/bytetrack.py`)
```python
from typing import List, Dict, Tuple
import numpy as np
from src.schemas import TrackingBatch, TrackItem, NativeResolution
from src.adapter import ValidatedDetection
from src.tracker.kalman import KalmanFilterTracker
from src.tracker.matching import iou_distance, linear_assignment

class STrack:
    '''Single Object Track state machine'''
    count = 0
    
    def __init__(self, detection: ValidatedDetection, frame_id: int):
        STrack.count += 1
        self.track_id = STrack.count
        self.class_name = detection.class_name
        self.kalman = KalmanFilterTracker(detection.bbox_norm)
        self.state = "NEW" # NEW -> TRACKED -> LOST -> REMOVED
        self.frame_id = frame_id
        self.start_frame = frame_id
        self.tracklet_len = 1
        self.confidence = detection.confidence
        self.bbox_norm = detection.bbox_norm
        self.centroid_norm = detection.bottom_center
        self.velocity_norm_per_sec = 0.0

    def predict(self):
        self.kalman.predict()
        self.bbox_norm = self.kalman.get_rect()
        self.centroid_norm = ((self.bbox_norm[0] + self.bbox_norm[2])/2.0, self.bbox_norm[3])

    def update(self, detection: ValidatedDetection, frame_id: int, dt: float):
        self.frame_id = frame_id
        self.tracklet_len += 1
        prev_centroid = self.centroid_norm
        self.kalman.update(detection.bbox_norm)
        self.bbox_norm = self.kalman.get_rect()
        self.centroid_norm = ((self.bbox_norm[0] + self.bbox_norm[2])/2.0, self.bbox_norm[3])
        self.confidence = detection.confidence
        
        # Calculate instant image-space velocity (normalized units per second)
        if dt > 0:
            dist = np.hypot(self.centroid_norm[0] - prev_centroid[0], self.centroid_norm[1] - prev_centroid[1])
            self.velocity_norm_per_sec = dist / dt
            
        if self.state == "NEW" and self.tracklet_len >= 3:
            self.state = "TRACKED"
        elif self.state == "LOST":
            self.state = "TRACKED"

    def mark_lost(self):
        self.state = "LOST"

    def mark_removed(self):
        self.state = "REMOVED"
```

---

## 10. Expected Technical Outputs
- `services/tracking/src/tracker/bytetrack.py` implementing ByteTrack.
- `services/tracking/src/tracker/kalman.py` 8-state kinematic filter.
- `services/tracking/src/tracker/matching.py` Hungarian cost matrix solver.
- Unit test suite verifying track ID stability across 300 benchmark frames.

---

## 11. Inputs
- `List[ValidatedDetection]` per frame, `frame_index`, `pts_timestamp_ms`, `camera_id`.

---

## 12. Outputs
- `TrackingBatch` payloads conforming to Contract 2 (`active_tracks` list with persistent integer `track_id`, `track_state`, `centroid_normalized`, and `velocity_norm_per_sec`).

---

## 13. Files / Modules / Artifacts Expected to be Created
- `services/tracking/src/tracker/kalman.py`
- `services/tracking/src/tracker/matching.py`
- `services/tracking/src/tracker/bytetrack.py`
- `services/tracking/tests/test_bytetrack.py`

---

## 14. Interface / Handoff Information
- Output `TrackingBatch` is passed directly to M2 Phase 03 (`TrackHistory`) and spatial rule engines.

---

## 15. Acceptance Criteria
- [ ] A person walking continuously across 100 frames maintains the **identical** integer `track_id`.
- [ ] Tentative tracks (`NEW`) require $\ge 3$ consecutive frames before promotion to `TRACKED`.
- [ ] Tracks survive temporary occlusion of $\le 15$ frames without generating a new `track_id`.
- [ ] Stale tracks missing for $> 30$ frames are cleanly transitioned to `REMOVED`.
- [ ] Tracker throughput exceeds $60\text{ FPS}$ on standard CPU (pure math, no neural nets).

---

## 16. Tests
```bash
pytest services/tracking/tests/test_bytetrack.py -v
```

---

## 17. Metrics to Measure
- **Track Fragmentation Rate:** Target $< 3$ ID switches per 300-frame benchmark clip.
- **Tracker Execution Latency:** Target $< 5.0\text{ms}$ per frame on 15 concurrent tracks.

---

## 18. Parallel Work Possible for M1 / M3 / M4
- **M1:** Executing custom fine-tuning runs (YOLOv8 transfer learning).
- **M3:** Implementing camera management UI and polygon zone drawing tool.
- **M4:** Implementing JWT auth and role-based access control endpoints.

---

## 19. What This Phase Unblocks
- **Unblocks M2 Phase 03 (Track History & Association):** Trajectory queues can now record continuous positions keyed by `track_id`.
- **Unblocks M2 Phase 05 (Restricted Zone Rule):** Point-in-polygon logic can now evaluate tracked individuals over time.

---

## 20. Potential Blockers
- **Kalman Divergence on Irregular Motion:** Abrupt directional changes causing covariance explosion.
  - *Mitigation:* Clamp maximum Kalman state innovation error and cap position predictions.

---

## 21. Fallback Strategy
- If ByteTrack two-stage matching encounters edge-case bugs, fall back to standard Sort (single-stage Hungarian IoU matching at conf 0.35) while tuning Kalman parameters.

---

## 22. Documentation Required
- Document ByteTrack parameters (`track_thresh`, `match_thresh`, `max_lost_frames`) in `services/tracking/configs/tracker_params.yaml`.

---

## 23. Definition of Done
Phase 02 is complete when `test_bytetrack.py` verifies continuous track ID assignment without fragmentation on benchmark walking sequences.
