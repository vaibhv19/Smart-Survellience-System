# Phase 09: Optional Extension — Unauthorized Crowd Gathering and Overcrowding

> [!NOTE]
> **Scope Notice:** Crowd gathering / overcrowding has been decommissioned from the authoritative 4 core violations and is preserved here strictly as an optional, modular future extension. The authoritative Core Rule 4 is [Phase 09 — No-Parking Violation Rule](./phase-09-no-parking-rule.md).

## 1. Phase Title
**Phase 09 (Modular Extension): Unauthorized Crowd Gathering, Spatial Zone Occupancy, and Temporal Dwell Evaluation**

---

## 2. Purpose
The purpose of this phase is to construct the violation rule for **Unauthorized Crowd Gathering (`RULE_CROWD_GATHERING`)** in designated campus areas (narrow stairwells, fire exit lobbies, laboratories, cafeteria thresholds). In video surveillance, crowd counting must not be based on raw, noisy single-frame detections (which count passing strangers or flicker erratically). This phase implements active confirmed track filtering, spatial polygonal zone occupancy counting, duplicate suppression, and temporal persistence ($\ge 5.0\text{s}$) to detect genuine sustained gatherings.

---

## 3. Objective
1. Implement `CrowdDetectionRule` evaluating simultaneous occupancy in defined spatial zones.
2. Filter tracks: count strictly confirmed `person` tracks (`track_state == "TRACKED"`) whose ground foot-point lies within the zone.
3. Apply threshold trigger: evaluate whether active headcount $N \ge N_{\text{threshold}}$ (default 5 persons).
4. Enforce temporal persistence: the crowd density must persist continuously for $\ge \tau_{\text{crowd}}$ (default 5.0s / 150 frames).
5. Emit canonical `PotentialViolationEvent` (`rule_type: "CROWD_DENSITY"`, `severity: "MEDIUM"`) with crowd count and zone ID.

---

## 4. Prerequisites
- Phase 02 completed (`ByteTracker` providing confirmed tracks).
- Phase 04 completed (`point_in_polygon` and `CooldownManager` available).

---

## 5. Dependencies on Previous M2 Phases
- **M2 Phase 02 & 04:** Utilizing active tracks and spatial zone math.

---

## 6. Dependencies on M1
- Stable `person` detections in crowded scenes.

---

## 7. Dependencies on M4
- Ingestion of `"CROWD_DENSITY"` event schema.

---

## 8. Tasks
- [ ] Task 9.1: Implement `CrowdDetectionRule` in `services/tracking/src/rules/crowd_rule.py`.
- [ ] Task 9.2: Implement spatial occupancy counter iterating over active confirmed `person` tracks.
- [ ] Task 9.3: Implement temporal crowd persistence accumulator tracking how long $N \ge N_{\text{threshold}}$.
- [ ] Task 9.4: Implement zone-level cooldown manager (60 seconds per zone to avoid alert flooding).
- [ ] Task 9.5: Author unit tests in `tests/test_crowd_rule.py` covering passing rush ($< 3.0\text{s}$), sustained gathering ($\ge 5.0\text{s}$), and count dropouts.

---

## 9. Detailed Implementation Activities

### 9.1 Crowd Detection State Machine
```
 Track Ground Points in Zone
             │
             ▼
 Count Confirmed Person Tracks (N)
             │
      ┌──────┴──────┐
      ▼             ▼
  N < Threshold   N >= Threshold (e.g. >= 5 persons)
      │             │
      ▼             ▼
 Reset Timer   Accumulate Gathering Duration
                    │
      ┌─────────────┴─────────────┐
      ▼                           ▼
 Duration < 5.0s             Duration >= 5.0s
      │                           │
      ▼                           ▼
 Continue Tracking           Zone Cooldown Active?
                                  │
                   ┌──────────────┴──────────────┐
                   ▼                             ▼
                  YES                           NO
                   │                             │
                   ▼                             ▼
             Suppress Alert                Emit CROWD_DENSITY Event
                                           Activate 60s Zone Cooldown
```

### 9.2 Crowd Rule Implementation (`src/rules/crowd_rule.py`)
```python
import uuid
from typing import List, Dict, Any
from src.schemas import PotentialViolationEvent, SpatialContext, BehaviorMetadata
from src.tracker.bytetrack import STrack
from src.spatial.geometry import point_in_polygon
from src.spatial.temporal import CooldownManager
from src.rules.base_rule import BaseRule

class CrowdDetectionRule(BaseRule):
    RULE_TYPE = "CROWD_DENSITY"
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.rule_id = config.get("rule_id", "RC_CROWD_LOBBY_01")
        self.zone_id = config.get("zone_id", "ZONE_STAIRWELL_LOBBY")
        self.polygon = [tuple(p) for p in config.get("polygon", [])]
        self.threshold_count = config.get("threshold_count", 5)
        self.min_duration_seconds = config.get("min_duration_seconds", 5.0)
        self.cooldown_seconds = config.get("cooldown_seconds", 60.0)
        self.severity = config.get("severity", "MEDIUM")
        
        self.crowd_start_pts_ms: Optional[float] = None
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
        
        # Count confirmed persons inside polygon
        occupants: List[STrack] = []
        for track in active_tracks:
            if track.class_name == "person" and track.track_state == "TRACKED":
                if point_in_polygon(track.centroid_normalized, self.polygon):
                    occupants.append(track)
                    
        count = len(occupants)
        
        if count >= self.threshold_count:
            if self.crowd_start_pts_ms is None:
                self.crowd_start_pts_ms = pts_timestamp_ms
            else:
                duration_s = (pts_timestamp_ms - self.crowd_start_pts_ms) / 1000.0
                if duration_s >= self.min_duration_seconds:
                    # Key zone cooldown by dummy track_id 0
                    if not self.cooldown_mgr.is_cooling_down(0, self.RULE_TYPE, pts_timestamp_ms):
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
                            primary_track_id=occupants[0].track_id, # Representative track
                            confidence_score=0.90,
                            spatial_context=SpatialContext(
                                zone_id=self.zone_id,
                                trigger_point_normalized=[round(occupants[0].centroid_normalized[0], 4), round(occupants[0].centroid_normalized[1], 4)],
                                bounding_box_normalized=[round(x, 4) for x in occupants[0].bbox_normalized]
                            ),
                            behavior_metadata=BehaviorMetadata(
                                dwell_time_seconds=round(duration_s, 2),
                                associated_class="person",
                                associated_track_ids=[t.track_id for t in occupants],
                                notes=f"Crowd gathering of {count} persons detected in '{self.zone_id}' exceeding threshold ({self.threshold_count}) for {duration_s:.1f}s"
                            )
                        )
                        events.append(event)
                        self.cooldown_mgr.trigger_cooldown(0, self.RULE_TYPE, pts_timestamp_ms, self.cooldown_seconds)
        else:
            # Count dropped below threshold; reset gathering timer
            self.crowd_start_pts_ms = None
            
        return events
```

---

## 10. Expected Technical Outputs
- `services/tracking/src/rules/crowd_rule.py` implementing Rule 04.
- Unit test suite verifying headcount thresholds and persistence timers.

---

## 11. Inputs
- Active tracks, polygon zone geometry, threshold count, presentation timestamps.

---

## 12. Outputs
- `PotentialViolationEvent` payloads with `rule_type: "CROWD_DENSITY"`.

---

## 13. Files / Modules / Artifacts Expected to be Created
- `services/tracking/src/rules/crowd_rule.py`
- `services/tracking/tests/test_crowd_rule.py`

---

## 14. Interface / Handoff Information
- Dispatches events to M4 backend ingestion service.

---

## 15. Acceptance Criteria
- [ ] Group of 6 students passing through the lobby in 2.5s generates **0** events (transit crowd).
- [ ] Group of 6 students lingering in the lobby for $\ge 5.0\text{s}$ generates **exactly 1** event.
- [ ] Headcount fluctuations for 1 frame do not abruptly crash the accumulator.
- [ ] 60-second zone cooldown prevents repeat alerts.

---

## 16. Tests
```bash
pytest services/tracking/tests/test_crowd_rule.py -v
```

---

## 17. Metrics to Measure
- **Crowd Count Accuracy:** Exactly matches number of confirmed active tracks inside polygon.
- **Rule Latency:** Overhead $< 0.8\text{ms}$ per frame.

---

## 18. Parallel Work Possible for M1 / M3 / M4
- **M1:** Benchmarking model quantization and ONNX exports.
- **M3:** Building aggregated analytics charts and daily summary cards.
- **M4:** Implementing analytics and CSV reporting APIs.

---

## 19. What This Phase Unblocks
- **Unblocks Secondary Rule Expansion:** Broadens surveillance capability to occupancy and safety management.

---

## 20. Potential Blockers
- **Heavy Track Occlusion in Dense Crowds:** Multiple students merged into a single bounding box by the detector.
  - *Mitigation:* Document density limit: rule targets medium gatherings (5–15 persons) in institutional hallways, not stadium crush densities.

---

## 21. Fallback Strategy
- If occlusion reduces detected headcount below threshold, configure lower threshold count (e.g. 4 persons) for high-angle cameras.

---

## 22. Documentation Required
- Document zone headcount limits and density calibration in `docs/02_TECHNICAL_SPECIFICATIONS/ai-tracking-rules-spec.md`.

---

## 23. Definition of Done
Phase 09 is complete when `test_crowd_rule.py` passes all unit tests, confirming accurate discrimination between transient transit crowds and persistent stationary gatherings.
