# Phase 11: Optional Extension — Rapid Movement and Potential Running in Sensitive Zones

> [!NOTE]
> **Scope Notice:** High-Speed Movement (`HIGH_SPEED_MOVEMENT`) is a modular post-core extension (`ai-tracking-rules-spec.md` §4), not one of the 4 core violations.

## 1. Phase Title
**Phase 11: Rule 06 Implementation — Image-Space Motion Kinematics, Trajectory Smoothing, and Potential Rapid Movement Detection**

---

## 2. Purpose
The purpose of this phase is to construct the violation rule for **Rapid Movement / Possible Running (`RULE_RAPID_MOVEMENT`)** in high-risk indoor zones (narrow staircases, crowded cafeteria lines, chemical laboratory corridors). In video analytics, claiming real-world physical speed (e.g. "student running at $15\text{ km/h}$") from standard monocular surveillance without 3D camera calibration and ground-plane homography is mathematically unscientific and indefensible. This phase implements robust **image-space displacement rate estimation** ($\Delta s / \Delta t$ in normalized coordinates per second), temporal moving-average smoothing, and ethical, non-punitive event labeling ("Possible running / high movement event detected").

---

## 3. Objective
1. Implement `RapidMovementRule` evaluating smoothed image-space displacement rates across active `person` tracks.
2. Calculate displacement vectors using historical ground foot-points over a rolling window ($W = 15$ frames, ~0.5s).
3. Distinguish image-space motion from physical speed, explicitly acknowledging perspective foreshortening.
4. Enforce temporal persistence: the elevated displacement rate must persist for $\ge \tau_{\text{motion}}$ (default 1.0s / 30 frames) to avoid false triggers on momentary stumbles or gestures.
5. Emit canonical `PotentialViolationEvent` (`rule_type: "HIGH_SPEED_MOVEMENT"`, `severity: "LOW"`) with displacement metrics.

---

## 4. Prerequisites
- Phase 03 completed (`TrackHistoryBuffer` providing historical trajectory points).
- Phase 04 completed (`DwellTimeTracker` and `CooldownManager` operational).

---

## 5. Dependencies on Previous M2 Phases
- **M2 Phase 03 & 04:** Utilizing smoothed track histories and cooldown managers.

---

## 6. Dependencies on M1
- Stable `person` detections with low bounding box aspect-ratio jitter.

---

## 7. Dependencies on M4
- Ingestion of `"HIGH_SPEED_MOVEMENT"` event schema.

---

## 8. Tasks
- [ ] Task 11.1: Implement `RapidMovementRule` class in `services/tracking/src/rules/movement_rule.py`.
- [ ] Task 11.2: Implement trajectory window displacement calculation: $v_{\text{norm}} = \frac{\sqrt{(x_t - x_{t-W})^2 + (y_t - y_{t-W})^2}}{(t - t_{-W})}$.
- [ ] Task 11.3: Apply rolling exponential moving average (EMA) smoothing to filter bounding box detection noise.
- [ ] Task 11.4: Implement zone constraint: rule active only within designated zones (e.g. stairwells, wet lab corridors).
- [ ] Task 11.5: Enforce cooldown (15 seconds per track ID).
- [ ] Task 11.6: Author unit tests in `tests/test_movement_rule.py` covering normal walking ($v < 0.15$), rapid running ($v \ge 0.35$), momentary quick step ($< 0.5\text{s}$), and camera jitter robustness.

---

## 9. Detailed Implementation Activities

### 9.1 Perspective Foreshortening Disclaimer
> [!IMPORTANT]
> A person moving near the camera covers vastly more image pixels per second than a person moving at the identical physical speed far in the background. Therefore:
> 1. Movement thresholds are defined in **normalized units per second**, calibrated specifically for the targeted zone.
> 2. The system reports **"Potential rapid movement / possible running detected"**, strictly avoiding definitive physical speed assertions.

### 9.2 Rapid Movement Rule Implementation (`src/rules/movement_rule.py`)
```python
import uuid
import numpy as np
from typing import List, Dict, Any, Tuple
from src.schemas import PotentialViolationEvent, SpatialContext, BehaviorMetadata
from src.tracker.bytetrack import STrack
from src.history.track_buffer import TrackHistoryBuffer
from src.spatial.geometry import point_in_polygon
from src.spatial.temporal import CooldownManager
from src.rules.base_rule import BaseRule

class RapidMovementRule(BaseRule):
    RULE_TYPE = "HIGH_SPEED_MOVEMENT"
    
    def __init__(self, config: Dict[str, Any], history_buffer: TrackHistoryBuffer):
        super().__init__(config)
        self.rule_id = config.get("rule_id", "RC_MOVEMENT_STAIRS_01")
        self.zone_id = config.get("zone_id", "ZONE_STAIRWELL_CORRIDOR")
        self.polygon = [tuple(p) for p in config.get("polygon", [])]
        # Normalized displacement threshold per second (e.g. 0.25 screen width/sec)
        self.velocity_threshold_norm = config.get("velocity_threshold_norm", 0.25)
        self.min_persistence_seconds = config.get("min_persistence_seconds", 1.0)
        self.cooldown_seconds = config.get("cooldown_seconds", 15.0)
        self.severity = config.get("severity", "LOW")
        self.window_frames = config.get("window_frames", 15) # ~0.5s at 30fps
        
        self.history = history_buffer
        # Key: track_id -> (start_pts_ms, last_pts_ms)
        self.active_speeders: Dict[int, Tuple[float, float]] = {}
        self.cooldown_mgr = CooldownManager(default_cooldown_seconds=self.cooldown_seconds)

    def evaluate(
        self,
        active_tracks: List[STrack],
        raw_detections: Optional[List[ValidatedDetection]] = None,
        frame_index: int = 0,
        pts_timestamp_ms: float = 0.0,
        camera_id: str = "CAM_DEFAULT"
    ) -> List[PotentialViolationEvent]:
        events: List[PotentialViolationEvent] = []
        
        for track in active_tracks:
            if track.class_name != "person" or track.track_state != "TRACKED":
                continue
                
            if self.polygon and not point_in_polygon(track.centroid_normalized, self.polygon):
                self.active_speeders.pop(track.track_id, None)
                continue
                
            traj = self.history.get_trajectory(track.track_id)
            if len(traj) < self.window_frames:
                continue
                
            # Measure displacement over rolling window
            p_past = traj[-self.window_frames].centroid_normalized
            p_curr = traj[-1].centroid_normalized
            dt = (traj[-1].pts_timestamp_ms - traj[-self.window_frames].pts_timestamp_ms) / 1000.0
            
            if dt > 0:
                dist = np.hypot(p_curr[0] - p_past[0], p_curr[1] - p_past[1])
                vel_norm_per_sec = dist / dt
                
                if vel_norm_per_sec >= self.velocity_threshold_norm:
                    if track.track_id not in self.active_speeders:
                        self.active_speeders[track.track_id] = (pts_timestamp_ms, pts_timestamp_ms)
                    else:
                        start_ms, _ = self.active_speeders[track.track_id]
                        self.active_speeders[track.track_id] = (start_ms, pts_timestamp_ms)
                        dur_s = (pts_timestamp_ms - start_ms) / 1000.0
                        
                        if dur_s >= self.min_persistence_seconds:
                            if not self.cooldown_mgr.is_cooling_down(track.track_id, self.RULE_TYPE, pts_timestamp_ms):
                                event = PotentialViolationEvent(
                                    schema_version="1.0.0",
                                    violation_id=f"viol_{uuid.uuid4()}",
                                    camera_id=camera_id,
                                    rule_id=self.rule_id,
                                    rule_type=self.RULE_TYPE,
                                    severity=self.severity,
                                    review_status="PENDING_REVIEW",
                                    trigger_frame_index=frame_index,
                                    trigger_pts_ms=round(pts_timestamp_ms, 2),
                                    primary_track_id=track.track_id,
                                    confidence_score=round(track.confidence, 4),
                                    spatial_context=SpatialContext(
                                        zone_id=self.zone_id,
                                        trigger_point_normalized=[round(p_curr[0], 4), round(p_curr[1], 4)],
                                        bounding_box_normalized=[round(x, 4) for x in track.bbox_normalized]
                                    ),
                                    behavior_metadata=BehaviorMetadata(
                                        dwell_time_seconds=round(dur_s, 2),
                                        associated_class="person",
                                        associated_track_ids=[track.track_id],
                                        notes=f"Unusually high image-space movement detected ({vel_norm_per_sec:.2f} norm/s) persisting for {dur_s:.1f}s in '{self.zone_id}'"
                                    )
                                )
                                events.append(event)
                                self.cooldown_mgr.trigger_cooldown(track.track_id, self.RULE_TYPE, pts_timestamp_ms, self.cooldown_seconds)
                else:
                    self.active_speeders.pop(track.track_id, None)
                    
        return events
```

---

## 10. Expected Technical Outputs
- `services/tracking/src/rules/movement_rule.py` implementing Rule 06.
- Unit test suite verifying walking speed rejection and sustained running triggers.

---

## 11. Inputs
- Active tracks, `TrackHistoryBuffer`, zone geometry, velocity threshold, timestamps.

---

## 12. Outputs
- `PotentialViolationEvent` payloads with `rule_type: "HIGH_SPEED_MOVEMENT"`.

---

## 13. Files / Modules / Artifacts Expected to be Created
- `services/tracking/src/rules/movement_rule.py`
- `services/tracking/tests/test_movement_rule.py`

---

## 14. Interface / Handoff Information
- Dispatches events to M4 backend ingestion service.

---

## 15. Acceptance Criteria
- [ ] Normal walking speed ($v_{\text{norm}} \approx 0.08$) generates **0** alerts.
- [ ] Rapid transit ($v_{\text{norm}} \ge 0.25$) persisting for $\ge 1.0\text{s}$ generates **exactly 1** alert.
- [ ] Momentary quick turn or stumble ($< 0.5\text{s}$) is suppressed.
- [ ] Events explicitly use non-punitive, non-physical phrasing.

---

## 16. Tests
```bash
pytest services/tracking/tests/test_movement_rule.py -v
```

---

## 17. Metrics to Measure
- **False Alarm Rejection:** 100% rejection on normal campus walking speeds.
- **Rule Latency:** Overhead $< 0.8\text{ms}$ per frame.

---

## 18. Parallel Work Possible for M1 / M3 / M4
- **M1:** Validating TensorRT/ONNX export latency gains.
- **M3:** Testing human-review workflow and audit modal interactions.
- **M4:** Conducting load tests on alert ingestion pipeline.

---

## 19. What This Phase Unblocks
- **Completes Optional Extension Rules:** Extends the 4 core surveillance rules with modular kinematics analysis.

---

## 20. Potential Blockers
- **Camera Vibration or Jitter:** Physical pole shake causing artificial displacement spikes.
  - *Mitigation:* The rolling 15-frame window and 1.0s persistence filter effectively smooth out high-frequency camera oscillations.

---

## 21. Fallback Strategy
- If perspective variation across the frame is extreme, segment the zone into near and far sub-zones with distinct velocity thresholds.

---

## 22. Documentation Required
- Document perspective foreshortening and velocity normalization in `docs/02_TECHNICAL_SPECIFICATIONS/ai-tracking-rules-spec.md`.

---

## 23. Definition of Done
Phase 11 is complete when `test_movement_rule.py` passes all unit tests, confirming accurate discrimination between normal pedestrian walking and sustained high-speed motion.
