# Phase 10: Optional Extension — Boundary Intrusion and Directional Line Crossing

> [!NOTE]
> **Scope Notice:** Directional Line Crossing (`LINE_CROSSING`) is a modular post-core extension (`ai-tracking-rules-spec.md` §4), not one of the 4 core violations.

## 1. Phase Title
**Phase 10: Rule 05 Implementation — Virtual Tripwire Line Crossing, Directional Vector Analysis, and Boundary Intrusion**

---

## 2. Purpose
The purpose of this phase is to construct the violation rule for **Directional Line Crossing (`RULE_LINE_CROSSING`)** across virtual tripwire boundaries (campus perimeter walls, one-way exit turnstiles, library exit gates, restricted hallway dividers). Unlike zone containment (which evaluates whether a subject is inside a region), line crossing evaluates transition vectors: did a track's trajectory segment cross from Side A to Side B? This phase implements cross-product orientation line intersection, directional filtering, and single-shot trigger debouncing.

---

## 3. Objective
1. Implement `LineCrossingRule` evaluating consecutive trajectory segments against virtual tripwires.
2. Calculate line-segment intersection between consecutive track positions $(P_{t-1}, P_t)$ and tripwire $(Q_1, Q_2)$.
3. Determine crossing direction (+1 left-to-right, -1 right-to-left) using vector cross-products.
4. Support directional filtering: trigger alerts only for specified violation directions (e.g. entering through an exit-only portal).
5. Implement single-shot trigger: emit exactly one event per physical crossing, with a 10-second debounce preventing repeat triggers.

---

## 4. Prerequisites
- Phase 03 completed (`TrackHistoryBuffer` providing consecutive trajectory points).
- Phase 04 completed (`line_segments_intersect` implemented).

---

## 5. Dependencies on Previous M2 Phases
- **M2 Phase 03 & 04:** Utilizing historical trajectory points and line intersection math.

---

## 6. Dependencies on M1
- Continuous `person` tracks without identity switches across the boundary.

---

## 7. Dependencies on M4
- Ingestion of `"LINE_CROSSING"` event schema.

---

## 8. Tasks
- [ ] Task 10.1: Implement `LineCrossingRule` class in `services/tracking/src/rules/line_crossing.py`.
- [ ] Task 10.2: Extract consecutive trajectory points $(P_{t-1}, P_t)$ from `TrackHistoryBuffer`.
- [ ] Task 10.3: Execute line-segment intersection and directional sign evaluation.
- [ ] Task 10.4: Implement crossing debounce (10 seconds per track ID).
- [ ] Task 10.5: Author unit tests in `tests/test_line_crossing.py` covering valid crossing, wrong-direction crossing (permitted), parallel walking (no intersection), and stationary lingering near the line.

---

## 9. Detailed Implementation Activities

### 9.1 Directional Line Crossing Mathematics
Let the virtual tripwire be defined by endpoints $A(x_{A}, y_{A})$ and $B(x_{B}, y_{B})$.
Let the subject's foot-point move from $P(x_{P}, y_{P})$ at frame $t-1$ to $Q(x_{Q}, y_{Q})$ at frame $t$.
1. **Intersection Test:** Segments $AB$ and $PQ$ intersect if and only if points $A, B$ straddle the line containing $PQ$, and points $P, Q$ straddle the line containing $AB$:
   $$\text{ccw}(P, A, B) \neq \text{ccw}(Q, A, B) \quad \text{and} \quad \text{ccw}(P, Q, A) \neq \text{ccw}(P, Q, B)$$
2. **Direction Determination:** Vector cross-product of $\vec{AB} \times \vec{PQ}$:
   $$\text{Cross} = (B_x - A_x)(Q_y - P_y) - (B_y - A_y)(Q_x - P_x)$$
   - $\text{Cross} > 0$: Trajectory crosses from Left to Right relative to vector $\vec{AB}$.
   - $\text{Cross} < 0$: Trajectory crosses from Right to Left relative to vector $\vec{AB}$.

### 9.2 Line Crossing Rule Implementation (`src/rules/line_crossing.py`)
```python
import uuid
from typing import List, Dict, Any, Tuple
from src.schemas import PotentialViolationEvent, SpatialContext, BehaviorMetadata
from src.tracker.bytetrack import STrack
from src.history.track_buffer import TrackHistoryBuffer
from src.spatial.geometry import line_segments_intersect
from src.spatial.temporal import CooldownManager
from src.rules.base_rule import BaseRule

class LineCrossingRule(BaseRule):
    RULE_TYPE = "LINE_CROSSING"
    
    def __init__(self, config: Dict[str, Any], history_buffer: TrackHistoryBuffer):
        super().__init__(config)
        self.rule_id = config.get("rule_id", "RC_LINE_PERIMETER_01")
        self.line_id = config.get("line_id", "LINE_EXIT_TURNSTILE")
        # Tripwire endpoints: [[x1, y1], [x2, y2]]
        pts = config.get("line_points", [[0.2, 0.5], [0.8, 0.5]])
        self.q1 = tuple(pts[0])
        self.q2 = tuple(pts[1])
        # Allowed direction: 'BOTH', 'LEFT_TO_RIGHT' (+1), 'RIGHT_TO_LEFT' (-1)
        self.target_direction = config.get("target_direction", "BOTH")
        self.cooldown_seconds = config.get("cooldown_seconds", 10.0)
        self.severity = config.get("severity", "HIGH")
        
        self.history = history_buffer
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
                
            traj = self.history.get_trajectory(track.track_id)
            if len(traj) < 2:
                continue
                
            # Previous position (t-1) and current position (t)
            p1 = traj[-2].centroid_normalized # bottom_center
            p2 = traj[-1].centroid_normalized
            
            intersects, direction = line_segments_intersect(p1, p2, self.q1, self.q2)
            
            if intersects:
                # Check direction constraint
                direction_match = False
                if self.target_direction == "BOTH":
                    direction_match = True
                elif self.target_direction == "LEFT_TO_RIGHT" and direction == 1:
                    direction_match = True
                elif self.target_direction == "RIGHT_TO_LEFT" and direction == -1:
                    direction_match = True
                    
                if direction_match:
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
                                zone_id=self.line_id,
                                trigger_point_normalized=[round(p2[0], 4), round(p2[1], 4)],
                                bounding_box_normalized=[round(x, 4) for x in track.bbox_normalized]
                            ),
                            behavior_metadata=BehaviorMetadata(
                                dwell_time_seconds=0.0,
                                associated_class="person",
                                associated_track_ids=[track.track_id],
                                notes=f"Directional boundary line crossing detected across '{self.line_id}' (direction: {direction})"
                            )
                        )
                        events.append(event)
                        self.cooldown_mgr.trigger_cooldown(track.track_id, self.RULE_TYPE, pts_timestamp_ms, self.cooldown_seconds)
                        
        return events
```

---

## 10. Expected Technical Outputs
- `services/tracking/src/rules/line_crossing.py` implementing Rule 05.
- Unit test suite verifying directional intersection and non-crossing trajectories.

---

## 11. Inputs
- Active tracks, `TrackHistoryBuffer`, tripwire line coordinates, direction parameters.

---

## 12. Outputs
- `PotentialViolationEvent` payloads with `rule_type: "LINE_CROSSING"`.

---

## 13. Files / Modules / Artifacts Expected to be Created
- `services/tracking/src/rules/line_crossing.py`
- `services/tracking/tests/test_line_crossing.py`

---

## 14. Interface / Handoff Information
- Dispatches events to M4 backend ingestion service.

---

## 15. Acceptance Criteria
- [ ] Person crossing from Left to Right triggers an alert when target direction is `LEFT_TO_RIGHT`.
- [ ] Person crossing in the opposite direction generates **0** alerts when filtered.
- [ ] Person walking parallel to the line without crossing generates **0** alerts.
- [ ] Exactly 1 alert is emitted at the transition frame; lingering near the line does not generate duplicate alerts.

---

## 16. Tests
```bash
pytest services/tracking/tests/test_line_crossing.py -v
```

---

## 17. Metrics to Measure
- **Intersection Timing Precision:** Triggered on the exact frame of intersection ($0$ frame latency).
- **Directional Classification Accuracy:** 100% on synthetic test vectors.

---

## 18. Parallel Work Possible for M1 / M3 / M4
- **M1:** Finalizing model packaging and metadata manifests.
- **M3:** Building dynamic rule threshold slider controls.
- **M4:** Implementing rule configuration endpoints with validation.

---

## 19. What This Phase Unblocks
- **Unblocks Secondary Rule Expansion:** Provides perimeter and turnstile monitoring capabilities.

---

## 20. Potential Blockers
- **Kalman Prediction Overshoot Crossing Line:** Large Kalman jumps crossing the tripwire during track re-identification.
  - *Mitigation:* Require line intersection to be confirmed using actual detection centroids rather than purely predicted states.

---

## 21. Fallback Strategy
- If line crossing proves overly sensitive to foot-point jitter, convert tripwire to a thin rectangular corridor zone (depth 0.05).

---

## 22. Documentation Required
- Document line vector orientation conventions (+1 vs -1) in `docs/02_TECHNICAL_SPECIFICATIONS/ai-tracking-rules-spec.md`.

---

## 23. Definition of Done
Phase 10 is complete when `test_line_crossing.py` passes all unit tests, verifying precise single-shot directional boundary crossing detection.
