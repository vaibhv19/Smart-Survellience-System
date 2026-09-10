# Phase 03: Track History Management and Spatial Object Association

## 1. Phase Title
**Phase 03: Temporal Trajectory History Window, Relative Motion Kinematics, and Cross-Entity Spatial Association**

---

## 2. Purpose
The purpose of this phase is to construct the historical memory buffer and multi-entity association engine required for behavioral rules. Single-frame positions are insufficient for surveillance rules; rules need to know where an object came from, how long it has existed, and how primary subjects relate to nearby secondary objects (e.g. is a phone being held by a student; is a motorcycle rider wearing a helmet). This phase establishes bounded rolling trajectory buffers and hierarchical spatial association adhering to `MODULE_INTERFACE_CONTRACT.md` Contract 3 and Contract 4.

---

## 3. Objective
1. Implement `TrackHistoryBuffer` maintaining a memory-bounded rolling FIFO deque of $K = 90$ frames (~3.0s at 30 FPS) for each active track.
2. Store timestamped ground foot-points, centroids, bounding boxes, and velocity-like image-space motion vectors.
3. Explicitly distinguish **image-space displacement** (normalized pixels per second) from **real-world physical speed** (requiring camera perspective homography).
4. Implement `ObjectAssociationEngine` computing spatial parent-child bonds (`PERSON_PHONE`, `RIDER_MOTORCYCLE_HELMET`).
5. Ensure association uses geometric containment and upper-body head/hand heuristics rather than naive nearest-neighbor matching.

---

## 4. Prerequisites
- Phase 02 completed (`ByteTracker` emitting `TrackingBatch`).
- Review of [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md) Sections 5 and 6.

---

## 5. Dependencies on Previous M2 Phases
- **M2 Phase 02:** Consuming persistent `track_id` values and Kalman-smoothed centroids.

---

## 6. Dependencies on M1
- None (operates on tracked bounding boxes).

---

## 7. Dependencies on M4
- None.

---

## 8. Tasks
- [ ] Task 3.1: Author `TrajectoryPoint` and `TrackHistory` dataclasses in `services/tracking/src/history/track_buffer.py`.
- [ ] Task 3.2: Implement `TrackHistoryBuffer` with automated eviction of stale tracks ($> 60$ frames inactive).
- [ ] Task 3.3: Calculate rolling average image-space displacement vector $(\Delta x / \Delta t, \Delta y / \Delta t)$.
- [ ] Task 3.4: Author `ObjectAssociationEngine` in `services/tracking/src/history/association.py` computing IoU overlap, containment ratio, and upper-body anchoring.
- [ ] Task 3.5: Implement person-phone association heuristic (phone centroid inside person upper $60\%$ bounding box).
- [ ] Task 3.6: Implement rider-motorcycle-helmet association heuristic (person lower body overlapping motorcycle upper frame; helmet inside person upper $30\%$ head zone).
- [ ] Task 3.7: Author unit tests in `tests/test_association.py` verifying correct parent-child binding on synthetic test frames.

---

## 9. Detailed Implementation Activities

### 9.1 Spatial Association Heuristics
```
     PERSON BOUNDING BOX                       MOTORCYCLE + RIDER + HELMET
┌───────────────────────────┐                 ┌───────────────────────────┐
│ HEAD ZONE (Top 30%)       │                 │ HELMET ZONE (Top 25%)     │
│ [Look for HELMET here]    │                 ├───────────────────────────┤
├───────────────────────────┤                 │ RIDER TORSO               │
│ UPPER BODY (30% - 70%)    │                 ├───────────────────────────┤
│ [Look for PHONE here]     │                 │ RIDER LEGS / BIKE SEAT    │
├───────────────────────────┤                 │ [IoU Overlap >= 0.35]     │
│ LOWER BODY / FEET         │                 ├───────────────────────────┤
│ [Bottom-center Footpoint] │                 │ MOTORCYCLE WHEELS / BASE  │
└───────────────────────────┘                 └───────────────────────────┘
```

### 9.2 Track History Buffer Implementation (`src/history/track_buffer.py`)
```python
from collections import deque
from typing import Dict, List, Tuple
from pydantic import BaseModel

class TrajectoryPoint(BaseModel):
    frame_index: int
    pts_timestamp_ms: float
    centroid_normalized: Tuple[float, float] # [(x1+x2)/2, y2]
    bbox_normalized: List[float]

class TrackHistoryBuffer:
    '''
    Maintains a rolling bounded FIFO history buffer (default K=90 frames)
    for each active track. Automatically evicts stale tracks to prevent memory leaks.
    '''
    def __init__(self, max_history_len: int = 90):
        self.max_len = max_history_len
        self.buffer: Dict[int, deque] = {}

    def update(self, track_id: int, frame_index: int, pts_timestamp_ms: float, centroid: Tuple[float, float], bbox: List[float]):
        if track_id not in self.buffer:
            self.buffer[track_id] = deque(maxlen=self.max_len)
        self.buffer[track_id].append(
            TrajectoryPoint(
                frame_index=frame_index,
                pts_timestamp_ms=pts_timestamp_ms,
                centroid_normalized=centroid,
                bbox_normalized=bbox
            )
        )

    def get_trajectory(self, track_id: int) -> List[TrajectoryPoint]:
        if track_id in self.buffer:
            return list(self.buffer[track_id])
        return []

    def evict_stale_tracks(self, active_track_ids: set):
        stale = [tid for tid in self.buffer if tid not in active_track_ids]
        for tid in stale:
            del self.buffer[tid]
```

### 9.3 Association Engine Skeleton (`src/history/association.py`)
```python
from typing import List, Dict, Optional, Tuple
from src.schemas import AssociationItem, AssociationBatch
from src.tracker.bytetrack import STrack
from src.adapter import ValidatedDetection

class ObjectAssociationEngine:
    @staticmethod
    def associate_person_phone(
        person_tracks: List[STrack], 
        phone_detections: List[ValidatedDetection]
    ) -> List[Dict[str, Any]]:
        '''
        Binds phones to persons if the phone centroid resides within the
        upper 60% of the person's bounding box and persists.
        '''
        associations = []
        for person in person_tracks:
            px1, py1, px2, py2 = person.bbox_norm
            # Upper body region: top to 60% down
            upper_y2 = py1 + 0.60 * (py2 - py1)
            
            for phone in phone_detections:
                ph_cx, ph_cy = phone.centroid_norm
                if (px1 <= ph_cx <= px2) and (py1 <= ph_cy <= upper_y2):
                    associations.append({
                        "association_type": "PERSON_PHONE",
                        "primary_track_id": person.track_id,
                        "secondary_class": "phone",
                        "spatial_relation": "UPPER_BODY_OVERLAP",
                        "phone_bbox": phone.bbox_norm,
                        "confidence": min(person.confidence, phone.confidence)
                    })
        return associations

    @staticmethod
    def associate_rider_motorcycle_helmet(
        person_tracks: List[STrack],
        motorcycle_tracks: List[STrack],
        helmet_detections: List[ValidatedDetection]
    ) -> List[Dict[str, Any]]:
        '''
        Associates motorcycle with rider, then checks for helmet presence
        in the rider's top 25% head zone.
        '''
        results = []
        for bike in motorcycle_tracks:
            bx1, by1, bx2, by2 = bike.bbox_norm
            best_rider: Optional[STrack] = None
            max_overlap = 0.0
            
            # Find person overlapping motorcycle seat
            for person in person_tracks:
                px1, py1, px2, py2 = person.bbox_norm
                # Compute vertical containment / overlap
                inter_x = max(0.0, min(px2, bx2) - max(px1, bx1))
                inter_y = max(0.0, min(py2, by2) - max(py1, by1))
                overlap_area = inter_x * inter_y
                if overlap_area > max_overlap and py2 >= by1:
                    max_overlap = overlap_area
                    best_rider = person
                    
            if best_rider is not None:
                # Inspect rider's head zone (top 25% of rider box)
                rx1, ry1, rx2, ry2 = best_rider.bbox_norm
                head_y2 = ry1 + 0.25 * (ry2 - ry1)
                
                helmet_found = False
                matched_helmet = None
                for helmet in helmet_detections:
                    hx, hy = helmet.centroid_norm
                    if (rx1 <= hx <= rx2) and (ry1 <= hy <= head_y2):
                        helmet_found = True
                        matched_helmet = helmet
                        break
                        
                results.append({
                    "motorcycle_track_id": bike.track_id,
                    "rider_track_id": best_rider.track_id,
                    "has_helmet": helmet_found,
                    "helmet_detection": matched_helmet
                })
        return results
```

---

## 10. Expected Technical Outputs
- `TrackHistoryBuffer` class managing rolling $K=90$ deque of `TrajectoryPoint`.
- `ObjectAssociationEngine` implementing `PERSON_PHONE` and `RIDER_MOTORCYCLE_HELMET` binders.
- Unit test suite verifying spatial association edge cases.

---

## 11. Inputs
- Active tracks from `ByteTracker` and secondary object detections (`phone`, `helmet`).

---

## 12. Outputs
- `AssociationBatch` conforming to Contract 4 and active trajectory records.

---

## 13. Files / Modules / Artifacts Expected to be Created
- `services/tracking/src/history/track_buffer.py`
- `services/tracking/src/history/association.py`
- `services/tracking/tests/test_association.py`

---

## 14. Interface / Handoff Information
- Hands off association structures to `PhoneUsageRule` (Phase 07) and `HelmetRule` (Phase 08).

---

## 15. Acceptance Criteria
- [ ] Track history buffer maintains strictly $\le 90$ points per active track, discarding points older than 90 frames.
- [ ] Phones located near legs or outside the torso boundary are **rejected** as valid phone usage associations.
- [ ] Helmets resting on motorcycle handlebars (below seat level) are **rejected** as rider headgear protection.
- [ ] Eviction logic frees memory for terminated tracks, preventing memory leakage.

---

## 16. Tests
```bash
pytest services/tracking/tests/test_association.py -v
```

---

## 17. Metrics to Measure
- **Association Matching Latency:** Target $< 1.5\text{ms}$ for 10 persons and 5 secondary objects.
- **Memory Footprint:** Buffer consumes $< 15\text{MB}$ RAM for 100 concurrent tracks.

---

## 18. Parallel Work Possible for M1 / M3 / M4
- **M1:** Validating detection inference pipeline coordinate scaling.
- **M3:** Building violation incident history table and pagination.
- **M4:** Implementing violation event ingestion endpoint.

---

## 19. What This Phase Unblocks
- **Unblocks M2 Phase 07 (Phone Usage Rule):** Person-phone binding is available.
- **Unblocks M2 Phase 08 (Helmet Rule):** Rider-motorcycle-helmet binding is available.
- **Unblocks M2 Phase 11 (Movement Rule):** Trajectory history buffer enables velocity extraction.

---

## 20. Potential Blockers
- **Severe Occlusion in Dense Crowds:** Multiple overlapping person boxes competing for a single phone.
  - *Mitigation:* Assign phone to the person box with the highest vertical containment ratio.

---

## 21. Fallback Strategy
- If hierarchical box containment fails on high-angle cameras, use simple Euclidean distance threshold between phone center and person center ($d < 0.15$ normalized units).

---

## 22. Documentation Required
- Document spatial bounding box partitioning ratios (Head: $25\%$, Upper Body: $60\%$) in `docs/02_TECHNICAL_SPECIFICATIONS/AI_TRACKING_RULES_SPEC.md`.

---

## 23. Definition of Done
Phase 03 is complete when unit tests verify correct parent-child association and bounded trajectory history maintenance.
