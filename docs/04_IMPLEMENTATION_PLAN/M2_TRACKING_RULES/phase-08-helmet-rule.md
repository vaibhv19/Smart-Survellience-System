# Phase 08: Rule 03 (Alternative Numbering) — Campus Two-Wheeler No-Helmet Violation

> [!NOTE]
> **Scope Notice:** In the authoritative 4 core violations scope, Helmet Violation is implemented under [Phase 07 — Helmet Violation Rule](./phase-07-helmet-rule.md), and Phase 08 is [Phase 08 — Smoking Violation Rule](./phase-08-smoking-rule.md).

## 1. Phase Title
**Phase 08: Helmet Violation Implementation — Campus Entrance Two-Wheeler No-Helmet Detection**

---

## 2. Purpose
The purpose of this phase is to construct the violation rule for **Campus Two-Wheeler No-Helmet Violation (`RULE_HELMET_VIOLATION`)** at institutional vehicular entry gates. In safety surveillance, a system cannot simply trigger whenever a helmet is absent, because pedestrians also do not wear helmets. A violation requires relational reasoning: a person must be associated with an active motorcycle, and the rider's upper head zone must lack a protective helmet detection for a sustained duration ($\ge 1.0\text{s}$). This phase implements multi-entity binding (`person` + `motorcycle` - `helmet`) and temporal persistence to eliminate false alerts.

---

## 3. Objective
1. Implement `HelmetViolationRule` associating motorcycle tracks with rider tracks.
2. Require primary entity association: rider lower body must overlap the motorcycle frame ($\text{IoU} \ge 0.35$).
3. Inspect the rider's top $25\%$ head region for helmet detection presence.
4. If helmet detection is absent in $\ge 80\%$ of frames for $\ge \tau_{\text{helmet}}$ (default 1.0s / 30 frames) while moving through the gate zone, declare a potential violation.
5. Emit canonical `PotentialViolationEvent` (`rule_type: "HELMET_VIOLATION"`, `severity: "HIGH"`) with motorcycle track ID and rider bounding box.

---

## 4. Prerequisites
- Phase 03 completed (`associate_rider_motorcycle_helmet` implemented).
- Phase 04 completed (`DwellTimeTracker` and `CooldownManager` operational).

---

## 5. Dependencies on Previous M2 Phases
- **M2 Phase 03:** Sourcing relational binding between riders, motorcycles, and helmets.

---

## 6. Dependencies on M1
- Detection of classes `"person"`, `"motorcycle"`, and `"helmet"`.

---

## 7. Dependencies on M4
- Ingestion of `"HELMET_VIOLATION"` event schema.

---

## 8. Tasks
- [ ] Task 8.1: Implement `HelmetViolationRule` class in `services/tracking/src/rules/helmet_rule.py`.
- [ ] Task 8.2: Implement rider-motorcycle spatial binding filter.
- [ ] Task 8.3: Implement head-region helmet absence detector with missing-frame tolerance.
- [ ] Task 8.4: Implement gate zone filter (evaluating vehicles passing through entrance roadway).
- [ ] Task 8.5: Enforce cooldown period (30 seconds per vehicle track).
- [ ] Task 8.6: Author unit tests in `tests/test_helmet_rule.py` covering helmeted rider (compliant), unhelmeted rider (violation), pedestrian walking past gate (ignored), and stationary parked bike (ignored).

---

## 9. Detailed Implementation Activities

### 9.1 Relational Architecture & Absence Logic
```
          Rider Person Track + Motorcycle Track
                            │
                            ▼
              Seat Overlap IoU >= 0.30?
                            │
              ┌─────────────┴─────────────┐
              ▼                           ▼
             NO                          YES
              │                           │
              ▼                           ▼
          Pedestrian                Motorcyclist
        (Ignore Rule)                     │
                                          ▼
                         Inspect Top 25% Head Zone
                                          │
                        ┌─────────────────┴─────────────────┐
                        ▼                                   ▼
                  Helmet Found                       Helmet Absent
                        │                                   │
                        ▼                                   ▼
                    COMPLIANT                      Accumulate Persistence
                  (Reset Timer)                             │
                                            ┌───────────────┴───────────────┐
                                            ▼                               ▼
                                       Time < 1.0s                     Time >= 1.0s
                                            │                               │
                                            ▼                               ▼
                                       Wait / Smooth             Emit HELMET_VIOLATION Event
```

### 9.2 Helmet Rule Implementation (`src/rules/helmet_rule.py`)
```python
import uuid
from typing import List, Dict, Any, Tuple
from src.schemas import PotentialViolationEvent, SpatialContext, BehaviorMetadata
from src.tracker.bytetrack import STrack
from src.adapter import ValidatedDetection
from src.spatial.geometry import point_in_polygon
from src.spatial.temporal import CooldownManager
from src.rules.base_rule import BaseRule

class HelmetViolationRule(BaseRule):
    RULE_TYPE = "HELMET_VIOLATION"
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.rule_id = config.get("rule_id", "RC_HELMET_GATE_01")
        self.gate_zone = [tuple(p) for p in config.get("polygon", [])]
        self.min_absence_seconds = config.get("min_absence_seconds", 1.0)
        self.cooldown_seconds = config.get("cooldown_seconds", 30.0)
        self.severity = config.get("severity", "HIGH")
        
        # Key: (bike_track_id, rider_track_id) -> (first_unhelmeted_ms, last_seen_ms)
        self.unhelmeted_tracker: Dict[Tuple[int, int], Tuple[float, float]] = {}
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
        bikes = [t for t in active_tracks if t.class_name == "motorcycle" and t.track_state == "TRACKED"]
        persons = [t for t in active_tracks if t.class_name == "person" and t.track_state == "TRACKED"]
        helmets = [d for d in (raw_detections or []) if d.class_name == "helmet"]
        
        active_pairs = set()
        
        for bike in bikes:
            # Check if vehicle is in the gate roadway zone
            if self.gate_zone and not point_in_polygon(bike.centroid_normalized, self.gate_zone):
                continue
                
            bx1, by1, bx2, by2 = bike.bbox_normalized
            best_rider: Optional[STrack] = None
            best_overlap = 0.0
            
            for person in persons:
                px1, py1, px2, py2 = person.bbox_normalized
                inter_x = max(0.0, min(px2, bx2) - max(px1, bx1))
                inter_y = max(0.0, min(py2, by2) - max(py1, by1))
                overlap = inter_x * inter_y
                if overlap > best_overlap and py2 >= by1:
                    best_overlap = overlap
                    best_rider = person
                    
            if best_rider is not None and best_overlap > 0.05:
                pair_key = (bike.track_id, best_rider.track_id)
                active_pairs.add(pair_key)
                
                # Check rider head zone (top 25%)
                rx1, ry1, rx2, ry2 = best_rider.bbox_normalized
                head_y2 = ry1 + 0.25 * (ry2 - ry1)
                
                helmet_present = False
                for h in helmets:
                    hx, hy = h.centroid_norm
                    if (rx1 <= hx <= rx2) and (ry1 <= hy <= head_y2):
                        helmet_present = True
                        break
                        
                if helmet_present:
                    # Rider is compliant; reset unhelmeted persistence counter
                    self.unhelmeted_tracker.pop(pair_key, None)
                else:
                    if pair_key not in self.unhelmeted_tracker:
                        self.unhelmeted_tracker[pair_key] = (pts_timestamp_ms, pts_timestamp_ms)
                    else:
                        start_ms, _ = self.unhelmeted_tracker[pair_key]
                        self.unhelmeted_tracker[pair_key] = (start_ms, pts_timestamp_ms)
                        duration_s = (pts_timestamp_ms - start_ms) / 1000.0
                        
                        if duration_s >= self.min_absence_seconds:
                            if not self.cooldown_mgr.is_cooling_down(bike.track_id, self.RULE_TYPE, pts_timestamp_ms):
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
                                    primary_track_id=best_rider.track_id,
                                    confidence_score=round(min(bike.confidence, best_rider.confidence), 4),
                                    spatial_context=SpatialContext(
                                        zone_id="MAIN_GATE_ROADWAY",
                                        trigger_point_normalized=[round(best_rider.centroid_normalized[0], 4), round(best_rider.centroid_normalized[1], 4)],
                                        bounding_box_normalized=[round(x, 4) for x in best_rider.bbox_normalized]
                                    ),
                                    behavior_metadata=BehaviorMetadata(
                                        dwell_time_seconds=round(duration_s, 2),
                                        associated_class="motorcycle",
                                        associated_track_ids=[best_rider.track_id, bike.track_id],
                                        notes=f"Two-wheeler rider (Track {best_rider.track_id}) observed without safety helmet for {duration_s:.1f}s on motorcycle (Track {bike.track_id})"
                                    )
                                )
                                events.append(event)
                                self.cooldown_mgr.trigger_cooldown(bike.track_id, self.RULE_TYPE, pts_timestamp_ms, self.cooldown_seconds)
                                
        # Evict inactive pairs
        stale = [k for k in self.unhelmeted_tracker if k not in active_pairs]
        for k in stale:
            del self.unhelmeted_tracker[k]
            
        return events
```

---

## 10. Expected Technical Outputs
- `services/tracking/src/rules/helmet_rule.py` implementing Rule 03.
- Unit test suite verifying compliant riders vs. unhelmeted riders.

---

## 11. Inputs
- Active tracks (`motorcycle`, `person`), raw `helmet` detections, gate zone geometry, timestamps.

---

## 12. Outputs
- `PotentialViolationEvent` payloads with `rule_type: "HELMET_VIOLATION"`.

---

## 13. Files / Modules / Artifacts Expected to be Created
- `services/tracking/src/rules/helmet_rule.py`
- `services/tracking/tests/test_helmet_rule.py`

---

## 14. Interface / Handoff Information
- Delivers Milestone 2 (Primary Core Rule 2) deliverable to M4 backend ingestion.

---

## 15. Acceptance Criteria
- [ ] Rider wearing a helmet traversing the gate generates **0** events.
- [ ] Unhelmeted rider moving through the gate for $\ge 1.0\text{s}$ generates **exactly 1** event.
- [ ] Pedestrians walking through the gate without helmets generate **0** events (no motorcycle association).
- [ ] 30-second vehicle cooldown prevents duplicate alert generation.

---

## 16. Tests
```bash
pytest services/tracking/tests/test_helmet_rule.py -v
```

---

## 17. Metrics to Measure
- **Helmet False Positive Suppression:** 100% rejection on compliant helmeted riders.
- **Relational Binding Latency:** Overhead $< 1.5\text{ms}$ per frame.

---

## 18. Parallel Work Possible for M1 / M3 / M4
- **M1:** Retraining and hardening dataset error cases.
- **M3:** Implementing evidence viewer two-phase video playback.
- **M4:** Implementing WebSocket alert dispatcher.

---

## 19. What This Phase Unblocks
- **Unblocks Milestone 2 Checkpoint (End of Week 7):** Core two-wheeler safety compliance rule is complete.

---

## 20. Potential Blockers
- **Severe Glare or Backward Caps:** Headwear causing detector false positive for helmet.
  - *Mitigation:* Document optical limitation and rely on M1 hard negative dataset training.

---

## 21. Fallback Strategy
- If camera elevation is too steep ($> 60^\circ$) to clearly see headwear, restrict rule execution to front-facing gate cameras ($\le 30^\circ$ elevation).

---

## 22. Documentation Required
- Document camera perspective and elevation constraints in `docs/02_TECHNICAL_SPECIFICATIONS/ai-tracking-rules-spec.md`.

---

## 23. Definition of Done
Phase 08 (alternative numbering, superseded by Phase 07) is complete when `test_helmet_rule.py` passes all unit tests, confirming accurate discrimination between helmeted riders and unhelmeted riders.
