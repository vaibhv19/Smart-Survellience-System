# Phase 05: Rule 01 — Restricted-Zone Entry Violation (Milestone 1 Core)

## 1. Phase Title
**Phase 05: Rule 01 Implementation — Restricted-Area Unauthorized Entry, Ground Foot-Point Analysis, and Event Generation**

---

## 2. Purpose
The purpose of this phase is to construct the first complete behavioral violation detection rule: **Restricted-Area Entry (`RULE_RESTRICTED_ZONE`)**. In institutional surveillance (e.g. server rooms, hazardous chemical storage, administrative records rooms), rule violations must not trigger instantaneously when a student simply brushes past a doorway. This phase integrates ground foot-point projection, polygon zone containment, minimum dwell-time persistence ($\ge 2.0\text{s}$ / 60 frames), and debounce cooldowns to generate authoritative, structured `PotentialViolationEvent` payloads conforming to `MODULE_INTERFACE_CONTRACT.md` Contract 5.

---

## 3. Objective
1. Implement the `RestrictedZoneRule` class inheriting from `BaseRule`.
2. Evaluate active person tracks against configured polygonal restricted zones using bottom-center foot-point coordinates.
3. Enforce the temporal persistence threshold: trigger an alert only when a track dwells inside the zone continuously for $\ge \tau_{\text{dwell}}$ (default 2.0s).
4. Construct and emit canonical `PotentialViolationEvent` with unique `violation_id` (UUIDv4), presentation timestamp, zone ID, and review status `'PENDING_REVIEW'`.
5. Implement duplicate prevention: enforce a 30-second cooldown per `(track_id, zone_id)` to prevent alert flooding.

---

## 4. Prerequisites
- Phase 02 completed (`ByteTracker` active).
- Phase 04 completed (`point_in_polygon`, `DwellTimeTracker`, `CooldownManager` operational).
- Review of [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md) Section 7.

---

## 5. Dependencies on Previous M2 Phases
- **M2 Phase 02 & 04:** Utilizing confirmed tracks, foot-point coordinates, and temporal trackers.

---

## 6. Dependencies on M1
- Detection of class `"person"` with bounding box enclosing legs/feet.

---

## 7. Dependencies on M4
- Exact adherence to Contract 5 JSON schema consumed by M4's `ViolationIngestionService`.

---

## 8. Tasks
- [ ] Task 5.1: Define abstract `BaseRule` class in `services/tracking/src/rules/base_rule.py`.
- [ ] Task 5.2: Implement `RestrictedZoneRule` in `services/tracking/src/rules/restricted_zone.py`.
- [ ] Task 5.3: Implement foot-point extraction and polygon containment check on active `person` tracks.
- [ ] Task 5.4: Implement dwell-time evaluation: accumulate duration and test against threshold ($\ge 2.0\text{s}$).
- [ ] Task 5.5: Format and return `PotentialViolationEvent` using UUIDv4 generation.
- [ ] Task 5.6: Author comprehensive unit test suite in `tests/test_restricted_zone.py` covering brief transit, persistent stay, zone exit, and cooldown suppression.

---

## 9. Detailed Implementation Activities

### 9.1 Rule State Machine
```
 Track Enters Zone
        │
        ▼
 Accumulate Dwell Time
        │
        ├─────────────────────────────┐
        ▼                             ▼
 Dwell < Threshold (e.g. 2.0s)   Dwell >= Threshold (e.g. 2.0s)
        │                             │
        ▼                             ▼
 Continue Monitoring            Check Cooldown Active?
                                      │
                       ┌──────────────┴──────────────┐
                       ▼                             ▼
                  Cooldown YES                  Cooldown NO
                       │                             │
                       ▼                             ▼
                 Suppress Alert                Emit PotentialViolationEvent
                                               Activate 30s Cooldown
```

### 9.2 Restricted Zone Rule Implementation (`src/rules/restricted_zone.py`)
```python
import uuid
from typing import List, Dict, Any, Optional
from src.schemas import PotentialViolationEvent, SpatialContext, BehaviorMetadata
from src.tracker.bytetrack import STrack
from src.spatial.geometry import point_in_polygon
from src.spatial.temporal import DwellTimeTracker, CooldownManager
from src.rules.base_rule import BaseRule

class RestrictedZoneRule(BaseRule):
    RULE_TYPE = "RESTRICTED_AREA"
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.rule_id = config.get("rule_id", "RC_RESTRICTED_DEFAULT")
        self.zone_id = config.get("zone_id", "ZONE_SERVER_ROOM")
        self.polygon = [tuple(p) for p in config.get("polygon", [])]
        self.min_dwell_seconds = config.get("min_dwell_seconds", 2.0)
        self.cooldown_seconds = config.get("cooldown_seconds", 30.0)
        self.severity = config.get("severity", "HIGH")
        
        self.dwell_tracker = DwellTimeTracker()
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
            # Restricted zone applies exclusively to person tracks
            if track.class_name != "person":
                continue
            # Tentative tracks are ignored until confirmed
            if track.state != "TRACKED":
                continue
                
            foot_point = track.centroid_norm # [(x1+x2)/2, y2]
            is_inside = point_in_polygon(foot_point, self.polygon)
            dwell_time = self.dwell_tracker.update(track.track_id, self.zone_id, is_inside, pts_timestamp_ms)
            
            if is_inside and dwell_time >= self.min_dwell_seconds:
                if not self.cooldown_mgr.is_cooling_down(track.track_id, self.RULE_TYPE, pts_timestamp_ms):
                    # Trigger Potential Violation Event!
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
                            trigger_point_normalized=[round(foot_point[0], 4), round(foot_point[1], 4)],
                            bounding_box_normalized=[round(x, 4) for x in track.bbox_norm]
                        ),
                        behavior_metadata=BehaviorMetadata(
                            dwell_time_seconds=round(dwell_time, 2),
                            associated_class="person",
                            associated_track_ids=[track.track_id],
                            notes=f"Person dwelt in restricted zone '{self.zone_id}' for {dwell_time:.1f}s (threshold: {self.min_dwell_seconds}s)"
                        )
                    )
                    events.append(event)
                    self.cooldown_mgr.trigger_cooldown(track.track_id, self.RULE_TYPE, pts_timestamp_ms, self.cooldown_seconds)
                    
        return events
```

---

## 10. Expected Technical Outputs
- `services/tracking/src/rules/base_rule.py` abstract rule interface.
- `services/tracking/src/rules/restricted_zone.py` production implementation of Rule 01.
- Unit test suite verifying event generation timing and threshold assertions.

---

## 11. Inputs
- Active confirmed tracks, frame index, PTS timestamp, camera ID, zone polygon configuration.

---

## 12. Outputs
- `List[PotentialViolationEvent]` strictly conforming to Contract 5.

---

## 13. Files / Modules / Artifacts Expected to be Created
- `services/tracking/src/rules/base_rule.py`
- `services/tracking/src/rules/restricted_zone.py`
- `services/tracking/tests/test_restricted_zone.py`

---

## 14. Interface / Handoff Information
- Output events are handed off to Phase 06 and M4's `ViolationIngestionService`.
- Core deliverable powering Milestone 1 (Vertical Slice 1).

---

## 15. Acceptance Criteria
- [ ] Person dwelling inside polygon for $< 2.0\text{s}$ generates **0** events (noise suppressed).
- [ ] Person dwelling inside polygon for $\ge 2.0\text{s}$ generates **exactly 1** event with status `'PENDING_REVIEW'`.
- [ ] Remaining inside the zone for an additional 10 seconds generates **0 additional events** (cooldown active).
- [ ] Generated `violation_id` is a valid UUIDv4 string.
- [ ] Generated event passes Pydantic schema validation.

---

## 16. Tests
```bash
pytest services/tracking/tests/test_restricted_zone.py -v
```

---

## 17. Metrics to Measure
- **Detection-to-Violation Latency:** Evaluation overhead $< 0.5\text{ms}$ per frame.
- **False Alert Suppression Rate:** 100% on simulated brief (< 1.5s) boundary brush events.

---

## 18. Parallel Work Possible for M1 / M3 / M4
- **M1:** Packaging fine-tuned model and conducting test split evaluation.
- **M3:** Building incident inspection modal and evidence playback UI.
- **M4:** Building violation ingestion service and two-phase evidence storage.

---

## 19. What This Phase Unblocks
- **Unblocks M2 Phase 06 (First End-to-End Rule Integration):** Milestone 1 core logic is ready for end-to-end wiring.

---

## 20. Potential Blockers
- **Foot-Point Ambiguity on Seated Persons:** Bottom-center coordinates shift when a person sits down.
  - *Mitigation:* Restricted zones are typically standing/walking corridors; document seated edge case for lecture hall rules.

---

## 21. Fallback Strategy
- If polygonal zones are difficult to calibrate on specific cameras, support an axis-aligned bounding box (AABB) zone fallback `[x1, y1, x2, y2]`.

---

## 22. Documentation Required
- Document `RestrictedZoneRule` parameters in `docs/02_TECHNICAL_SPECIFICATIONS/AI_TRACKING_RULES_SPEC.md`.

---

## 23. Definition of Done
Phase 05 is complete when `test_restricted_zone.py` passes all unit tests, verifying reliable event emission on simulated restricted-area entry.
