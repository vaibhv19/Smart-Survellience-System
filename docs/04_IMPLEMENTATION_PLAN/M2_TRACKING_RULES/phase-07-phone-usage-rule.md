# Phase 07: Optional Extension — Unauthorized Mobile Phone Usage in Academic Areas

> [!NOTE]
> **Scope Notice:** Mobile-phone usage has been decommissioned from the authoritative 4 core violations and is preserved here strictly as an optional, modular future extension. The authoritative Core Rule 2 is [Phase 07 — Helmet Violation Rule](./phase-07-helmet-rule.md).

## 1. Phase Title
**Phase 07 (Modular Extension): Mobile Phone Usage Detection, Spatial Binding, and Temporal Persistence**

---

## 2. Purpose
The purpose of this phase is to construct the behavioral rule for **Unauthorized Mobile Phone Usage (`RULE_PHONE_USAGE`)** in designated academic environments (examination halls, silent study libraries, laboratory test benches). In computer vision surveillance, simply detecting a smartphone bounding box does NOT constitute a violation: phones may be resting on desks, held in hands while walking in approved zones, or intermittently occluded. This phase integrates spatial person-phone upper-body binding, zone constraints, and continuous temporal persistence ($\ge 3.0\text{s}$) to detect potential phone usage while strictly avoiding punitive automated guilt declarations.

---

## 3. Objective
1. Implement `PhoneUsageRule` evaluating co-located `person` tracks and `phone` detections.
2. Require spatial binding: phone center must lie within the upper $60\%$ of the student's bounding box (head/torso/lap region).
3. Enforce temporal persistence: the association must persist for $\ge \tau_{\text{phone}}$ (default 3.0s / 90 frames) within an active monitoring zone.
4. Distinguish between momentary object visibility and sustained interaction.
5. Emit canonical `PotentialViolationEvent` (`rule_type: "PHONE_USAGE"`, `severity: "MEDIUM"`) with associated track ID and bounding boxes.

---

## 4. Prerequisites
- Phase 03 completed (`ObjectAssociationEngine` available).
- Phase 04 completed (`DwellTimeTracker` and `CooldownManager` operational).
- Review of [AI Tracking Rules Specification (`ai-tracking-rules-spec.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/ai-tracking-rules-spec.md).

---

## 5. Dependencies on Previous M2 Phases
- **M2 Phase 03 & 04:** Utilizing person-phone spatial binding and temporal accumulation.

---

## 6. Dependencies on M1
- Detection of classes `"person"` and `"phone"`.

---

## 7. Dependencies on M4
- Ingestion of `"PHONE_USAGE"` event schema.

---

## 8. Tasks
- [ ] Task 7.1: Implement `PhoneUsageRule` class in `services/tracking/src/rules/phone_usage.py`.
- [ ] Task 7.2: Implement spatial containment filter (phone inside student upper $60\%$ bounding box).
- [ ] Task 7.3: Implement temporal persistence tracker accumulating continuous association duration per student track.
- [ ] Task 7.4: Implement zone gating (rule active only within defined exam hall / classroom zones).
- [ ] Task 7.5: Implement cooldown logic (60-second cooldown per student track to prevent repeat alerts during an exam).
- [ ] Task 7.6: Author unit tests in `tests/test_phone_usage.py` covering passing phone, momentary glimpse ($< 2.0\text{s}$), sustained usage ($\ge 3.0\text{s}$), and cooldown re-triggers.

---

## 9. Detailed Implementation Activities

### 9.1 Phone Usage State Machine
```
 Phone Detected Near Student
             │
             ▼
 Phone Centroid inside Upper 60% of Student Box?
             │
      ┌──────┴──────┐
      ▼             ▼
     NO            YES
      │             │
      ▼             ▼
 Reset Timer   Accumulate Association Duration
                    │
      ┌─────────────┴─────────────┐
      ▼                           ▼
 Duration < 3.0s             Duration >= 3.0s
      │                           │
      ▼                           ▼
 Continue Tracking           Cooldown Active for Student?
                                  │
                   ┌──────────────┴──────────────┐
                   ▼                             ▼
                  YES                           NO
                   │                             │
                   ▼                             ▼
             Suppress Alert                Emit PotentialViolationEvent
                                           Activate 60s Cooldown
```

### 9.2 Phone Usage Rule Implementation (`src/rules/phone_usage.py`)
```python
import uuid
from typing import List, Dict, Any
from src.schemas import PotentialViolationEvent, SpatialContext, BehaviorMetadata
from src.tracker.bytetrack import STrack
from src.adapter import ValidatedDetection
from src.spatial.geometry import point_in_polygon
from src.spatial.temporal import CooldownManager
from src.rules.base_rule import BaseRule

class PhoneUsageRule(BaseRule):
    RULE_TYPE = "PHONE_USAGE"
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.rule_id = config.get("rule_id", "RC_PHONE_DEFAULT")
        self.zone_polygon = [tuple(p) for p in config.get("polygon", [])]
        self.min_persistence_seconds = config.get("min_persistence_seconds", 3.0)
        self.cooldown_seconds = config.get("cooldown_seconds", 60.0)
        self.severity = config.get("severity", "MEDIUM")
        
        # Key: track_id -> (start_pts_ms, last_pts_ms)
        self.active_associations: Dict[int, Tuple[float, float]] = {}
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
        if not raw_detections:
            return events
        phone_dets = [d for d in raw_detections if d.class_name == "phone"]
        person_tracks = [t for t in active_tracks if t.class_name == "person" and t.track_state == "TRACKED"]
        
        currently_associated_tracks = set()
        
        for person in person_tracks:
            # If a monitoring zone is configured, ensure student is within zone
            if self.zone_polygon and not point_in_polygon(person.centroid_normalized, self.zone_polygon):
                continue
                
            px1, py1, px2, py2 = person.bbox_normalized
            upper_y2 = py1 + 0.60 * (py2 - py1)
            
            matched_phone = None
            for phone in phone_dets:
                cx, cy = phone.centroid_norm
                if (px1 <= cx <= px2) and (py1 <= cy <= upper_y2):
                    matched_phone = phone
                    break
                    
            if matched_phone is not None:
                currently_associated_tracks.add(person.track_id)
                if person.track_id not in self.active_associations:
                    self.active_associations[person.track_id] = (pts_timestamp_ms, pts_timestamp_ms)
                else:
                    start_ms, _ = self.active_associations[person.track_id]
                    self.active_associations[person.track_id] = (start_ms, pts_timestamp_ms)
                    duration_s = (pts_timestamp_ms - start_ms) / 1000.0
                    
                    if duration_s >= self.min_persistence_seconds:
                        if not self.cooldown_mgr.is_cooling_down(person.track_id, self.RULE_TYPE, pts_timestamp_ms):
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
                                primary_track_id=person.track_id,
                                confidence_score=round(min(person.confidence, matched_phone.confidence), 4),
                                spatial_context=SpatialContext(
                                    zone_id="EXAM_HALL_ZONE",
                                    trigger_point_normalized=[round(matched_phone.centroid_norm[0], 4), round(matched_phone.centroid_norm[1], 4)],
                                    bounding_box_normalized=[round(x, 4) for x in person.bbox_normalized]
                                ),
                                behavior_metadata=BehaviorMetadata(
                                    dwell_time_seconds=round(duration_s, 2),
                                    associated_class="phone",
                                    associated_track_ids=[person.track_id],
                                    notes=f"Sustained mobile phone usage detected for {duration_s:.1f}s near student track {person.track_id}"
                                )
                            )
                            events.append(event)
                            self.cooldown_mgr.trigger_cooldown(person.track_id, self.RULE_TYPE, pts_timestamp_ms, self.cooldown_seconds)
                            
        # Clean up tracks no longer holding phones
        stale = [tid for tid in self.active_associations if tid not in currently_associated_tracks]
        for tid in stale:
            del self.active_associations[tid]
            
        return events
```

---

## 10. Expected Technical Outputs
- `services/tracking/src/rules/phone_usage.py` implementing Rule 02.
- Unit test suite verifying sustained phone interaction vs. momentary detection noise.

---

## 11. Inputs
- Confirmed `person` tracks, raw `phone` detections, timestamps, zone configurations.

---

## 12. Outputs
- `PotentialViolationEvent` payloads with `rule_type: "PHONE_USAGE"`.

---

## 13. Files / Modules / Artifacts Expected to be Created
- `services/tracking/src/rules/phone_usage.py`
- `services/tracking/tests/test_phone_usage.py`

---

## 14. Interface / Handoff Information
- Dispatches events to M4 backend ingestion service.

---

## 15. Acceptance Criteria
- [ ] Phone visible for 1.5s then put away generates **0** events.
- [ ] Phone held continuously for $\ge 3.0\text{s}$ generates **exactly 1** event.
- [ ] Phone held outside student torso boundary (e.g. by passing proctor) does **not** trigger on the seated student.
- [ ] 60-second cooldown blocks repeat alerts for the same student.

---

## 16. Tests
```bash
pytest services/tracking/tests/test_phone_usage.py -v
```

---

## 17. Metrics to Measure
- **False Positive Rejection:** 100% rejection of momentary (< 2.0s) phone detections.
- **Rule Latency:** Evaluation takes $< 1.0\text{ms}$ per frame.

---

## 18. Parallel Work Possible for M1 / M3 / M4
- **M1:** Hardening helmet and small-object detection weights.
- **M3:** Building incident filter by rule type (`PHONE_USAGE`).
- **M4:** Testing WebSocket notification delivery under load.

---

## 19. What This Phase Unblocks
- **Unblocks Secondary Rule Rollout:** Demonstrates multi-class object-to-person association in production.

---

## 20. Potential Blockers
- **Small Phone Bounding Boxes Dropped by Detector:** Detection dropouts resetting persistence timer.
  - *Mitigation:* Allow a grace tolerance of up to 5 missing frames (~160ms) before terminating active association.

---

## 21. Fallback Strategy
- If phone detector recall is low, reduce persistence threshold to 2.0s and document camera mounting distance requirements ($\le 5\text{m}$).

---

## 22. Documentation Required
- Document camera height and distance limitations for exam hall monitoring in `docs/02_TECHNICAL_SPECIFICATIONS/ai-tracking-rules-spec.md`.

---

## 23. Definition of Done
Phase 07 is complete when `test_phone_usage.py` passes all unit tests and proves robust discrimination between transient flashes and sustained device usage.
