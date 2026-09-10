# Phase 04: Spatial and Temporal Feature Extraction Engine

## 1. Phase Title
**Phase 04: Spatial Geometry Engine, Polygonal Zone Math, Directional Line Intersections, and Temporal Debounce Buffers**

---

## 2. Purpose
The purpose of this phase is to construct a centralized, reusable spatial and temporal math library for all detection rules. Implementing custom geometry calculations inside individual rule classes leads to duplicated code, inconsistent epsilon thresholds, and divergent edge-case handling. This phase builds high-performance, vectorized spatial routines (Ray-Casting point-in-polygon containment, CCW line-segment intersection, IoU overlaps) and temporal state machines (dwell time counters, debouncers, cooldown timers) shared across all six campus violation rules.

---

## 3. Objective
1. Implement Ray-Casting algorithm for arbitrary non-convex polygonal zone containment in normalized $[0.0, 1.0]$ coordinate space.
2. Implement cross-product Orientation / CCW (Counter-Clockwise) line-segment intersection for directional tripwire crossings.
3. Implement `DwellTimeTracker` maintaining monotonic persistence durations ($\Delta t = t_{\text{current}} - t_{\text{entry}}$) for tracks inside defined spatial boundaries.
4. Implement `CooldownDebouncer` preventing duplicate violation emissions for the same track within a configurable cooldown window (e.g. 30 seconds).
5. Ensure spatial calculations utilize ground foot-points (`bottom_center`) for pedestrians and vehicle base points for motorcycles to eliminate perspective distortion errors.

---

## 4. Prerequisites
- Phase 01 completed (`schemas.py` and coordinate conventions locked).
- Review of [AI Tracking Rules Specification (`AI_TRACKING_RULES_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/AI_TRACKING_RULES_SPEC.md).

---

## 5. Dependencies on Previous M2 Phases
- **M2 Phase 01 & 02:** Consuming validated normalized coordinates and `track_id` keys.

---

## 6. Dependencies on M1
- None.

---

## 7. Dependencies on M4
- **Zone Representation:** Alignment on zone polygon vertex array format: `[[x1, y1], [x2, y2], ...]`.

---

## 8. Tasks
- [ ] Task 4.1: Author `point_in_polygon(point, polygon)` in `services/tracking/src/spatial/geometry.py` using Ray-Casting.
- [ ] Task 4.2: Author `line_segment_intersect(p1, p2, q1, q2)` with directional orientation determination.
- [ ] Task 4.3: Author `compute_iou(boxA, boxB)` and `compute_containment(box_child, box_parent)`.
- [ ] Task 4.4: Implement `DwellTimeTracker` in `services/tracking/src/spatial/temporal.py` tracking entry timestamps, current dwell time, and exit frames.
- [ ] Task 4.5: Implement `CooldownManager` tracking `(track_id, rule_type)` cooldown expiration timestamps.
- [ ] Task 4.6: Author comprehensive unit test suite in `tests/test_geometry_temporal.py` testing concave polygons, colinear points, and rapid boundary jitter.

---

## 9. Detailed Implementation Activities

### 9.1 Ray-Casting Point-in-Polygon Algorithm
For a point $P(x, y)$ and a polygon with vertices $V_0, V_1, \dots, V_{n-1}$:
A horizontal ray is cast from $(x, y)$ towards $+\infty$. For each edge $(V_i, V_{i+1})$:
An intersection occurs if:
$$((V_i.y > y) \neq (V_{i+1}.y > y)) \quad \text{and} \quad \left(x < \frac{V_{i+1}.x - V_i.x}{V_{i+1}.y - V_i.y} (y - V_i.y) + V_i.x\right)$$
If the total intersection count is odd, $P$ lies strictly **inside** the polygon.

### 9.2 Spatial Geometry Engine (`src/spatial/geometry.py`)
```python
from typing import List, Tuple
import numpy as np

def point_in_polygon(point: Tuple[float, float], polygon: List[Tuple[float, float]]) -> bool:
    '''
    Determines if point (x, y) is inside polygon using Ray-Casting algorithm.
    Works for convex and non-convex polygons. Coordinates are normalized [0.0, 1.0].
    '''
    x, y = point
    n = len(polygon)
    inside = False
    p1x, p1y = polygon[0]
    for i in range(n + 1):
        p2x, p2y = polygon[i % n]
        if y > min(p1y, p2y):
            if y <= max(p1y, p2y):
                if x <= max(p1x, p2x):
                    if p1y != p2y:
                        xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                    if p1x == p2x or x <= xinters:
                        inside = not inside
        p1x, p1y = p2x, p2y
    return inside

def ccw(A: Tuple[float, float], B: Tuple[float, float], C: Tuple[float, float]) -> bool:
    return (C[1] - A[1]) * (B[0] - A[0]) > (B[1] - A[1]) * (C[0] - A[0])

def line_segments_intersect(
    p1: Tuple[float, float], p2: Tuple[float, float],
    q1: Tuple[float, float], q2: Tuple[float, float]
) -> Tuple[bool, int]:
    '''
    Tests if trajectory segment p1->p2 intersects tripwire q1->q2.
    Returns (intersects, direction_sign). Direction: +1 (left-to-right), -1 (right-to-left).
    '''
    intersect = (ccw(p1, q1, q2) != ccw(p2, q1, q2)) and (ccw(p1, p2, q1) != ccw(p1, p2, q2))
    if not intersect:
        return False, 0
    # Determine crossing direction relative to tripwire vector q1->q2
    d = (p2[0] - p1[0]) * (q2[1] - q1[1]) - (p2[1] - p1[1]) * (q2[0] - q1[0])
    direction = 1 if d > 0 else -1
    return True, direction
```

### 9.3 Temporal Dwell & Cooldown Tracker (`src/spatial/temporal.py`)
```python
from typing import Dict, Tuple, Optional

class DwellTimeTracker:
    def __init__(self):
        # Key: (track_id, zone_id) -> (entry_pts_ms, last_seen_pts_ms, frame_count)
        self.dwell_records: Dict[Tuple[int, str], Tuple[float, float, int]] = {}

    def update(self, track_id: int, zone_id: str, is_inside: bool, pts_ms: float) -> float:
        '''
        Updates dwell time for a track. Returns continuous dwell duration in seconds.
        Resets when track leaves the zone.
        '''
        key = (track_id, zone_id)
        if is_inside:
            if key not in self.dwell_records:
                self.dwell_records[key] = (pts_ms, pts_ms, 1)
                return 0.0
            else:
                entry_ms, _, count = self.dwell_records[key]
                self.dwell_records[key] = (entry_ms, pts_ms, count + 1)
                return (pts_ms - entry_ms) / 1000.0
        else:
            self.dwell_records.pop(key, None)
            return 0.0

class CooldownManager:
    def __init__(self, default_cooldown_seconds: float = 30.0):
        self.default_cooldown = default_cooldown_seconds
        # Key: (track_id, rule_type) -> cooldown_expiration_pts_ms
        self.cooldowns: Dict[Tuple[int, str], float] = {}

    def is_cooling_down(self, track_id: int, rule_type: str, current_pts_ms: float) -> bool:
        key = (track_id, rule_type)
        if key in self.cooldowns:
            if current_pts_ms < self.cooldowns[key]:
                return True
            else:
                del self.cooldowns[key]
        return False

    def trigger_cooldown(self, track_id: int, rule_type: str, current_pts_ms: float, cooldown_s: Optional[float] = None):
        dur = (cooldown_s if cooldown_s is not None else self.default_cooldown) * 1000.0
        self.cooldowns[(track_id, rule_type)] = current_pts_ms + dur
```

---

## 10. Expected Technical Outputs
- `services/tracking/src/spatial/geometry.py` with point-in-polygon and tripwire intersection routines.
- `services/tracking/src/spatial/temporal.py` with `DwellTimeTracker` and `CooldownManager`.
- Comprehensive test suite validating edge and corner conditions.

---

## 11. Inputs
- Coordinates, polygon vertex arrays, track IDs, presentation timestamps (`pts_timestamp_ms`).

---

## 12. Outputs
- Boolean spatial containment, dwell time in seconds, tripwire crossing flags, cooldown guard states.

---

## 13. Files / Modules / Artifacts Expected to be Created
- `services/tracking/src/spatial/geometry.py`
- `services/tracking/src/spatial/temporal.py`
- `services/tracking/tests/test_geometry_temporal.py`

---

## 14. Interface / Handoff Information
- Internal utility library imported by all rule classes in `src/rules/`.

---

## 15. Acceptance Criteria
- [ ] Point-in-polygon correctly evaluates test points inside, outside, and along the perimeter of a 6-vertex polygon.
- [ ] Dwell time accumulates monotonically as long as the foot-point remains inside the zone.
- [ ] Exiting the zone resets dwell time to 0.0s immediately.
- [ ] `CooldownManager` blocks repeat triggers within 30 seconds for the same `(track_id, rule_type)`.
- [ ] 10,000 point-in-polygon evaluations execute in $< 5.0\text{ms}$.

---

## 16. Tests
```bash
pytest services/tracking/tests/test_geometry_temporal.py -v
```

---

## 17. Metrics to Measure
- **Geometry Execution Speed:** Target $< 5\mu\text{s}$ per point-in-polygon check.
- **Debounce Accuracy:** 0 duplicate alerts during cooldown period.

---

## 18. Parallel Work Possible for M1 / M3 / M4
- **M1:** Conducting baseline model evaluation and latency profiling.
- **M3:** Building live camera stream card and canvas layout.
- **M4:** Implementing database seeding script and camera CRUD API.

---

## 19. What This Phase Unblocks
- **Unblocks M2 Phase 05 (Restricted Zone Rule):** Zone containment and dwell time tracking are ready.
- **Unblocks M2 Phase 10 (Line Crossing Rule):** Tripwire segment intersection math is ready.

---

## 20. Potential Blockers
- **Polygon Self-Intersection in User Config:** User defines malformed polygon.
  - *Mitigation:* Validate polygon simplicity using Shapely or edge-intersection checks upon configuration load.

---

## 21. Fallback Strategy
- If custom Ray-Casting encounters numerical precision edge cases, delegate to `shapely.geometry.Polygon.contains(Point)` as a verified fallback.

---

## 22. Documentation Required
- Document normalized coordinate math and foot-point projection rationale in `services/tracking/README.md`.

---

## 23. Definition of Done
Phase 04 is complete when `test_geometry_temporal.py` passes all unit tests, confirming robust spatial math and temporal debounce behavior.
