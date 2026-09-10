# Phase 12: Unified Configurable Multi-Rule Engine Orchestrator

## 1. Phase Title
**Phase 12: Rule Engine Architecture, Modular Rule Registry, Dynamic Hot-Reloading, and Multi-Rule Evaluation Orchestration**

---

## 2. Purpose
The purpose of this phase is to unite the six independently implemented violation rules into a clean, modular, and configurable `RuleEngine` orchestrator. In poorly structured computer vision codebases, rules are often implemented as entangled `if/else` statements scattered throughout the video processing loop, making it impossible to add, remove, or tune rules without risking pipeline regression. This phase constructs an object-oriented rule registry supporting runtime enable/disable flags, dynamic parameter hot-reloading from JSON/YAML, and single-pass multi-rule evaluation per frame.

---

## 3. Objective
1. Implement the master `RuleEngine` class orchestrating all registered violation rules.
2. Define a clean rule registration pattern (`register_rule(rule_instance)`).
3. Support dynamic configuration updates (e.g. dwell time thresholds, zone polygons) at runtime without restarting the video pipeline process.
4. Execute single-pass evaluation: feed tracked entities and raw secondary detections through all enabled rules.
5. Aggregate, deduplicate, and sort emitted `PotentialViolationEvent` payloads by timestamp and severity before handing off to M4.

---

## 4. Prerequisites
- Phases 05, 07, 08, 09, 10, 11 completed (all 6 rules implemented).
- Review of [AI Tracking Rules Specification (`AI_TRACKING_RULES_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/AI_TRACKING_RULES_SPEC.md).

---

## 5. Dependencies on Previous M2 Phases
- **M2 Phases 05–11:** Consuming all concrete rule implementations.

---

## 6. Dependencies on M1
- None.

---

## 7. Dependencies on M4
- **Configuration Contract:** Compatibility with M4's rule configuration schema (`MODULE_INTERFACE_CONTRACT.md` Contract 8).

---

## 8. Tasks
- [ ] Task 12.1: Author `RuleEngine` class in `services/tracking/src/rules/rule_engine.py`.
- [ ] Task 12.2: Implement rule factory initializing rules from dictionary configuration (`rules_config.yaml`).
- [ ] Task 12.3: Implement `update_rule_config(rule_id, new_params)` for thread-safe runtime hot-reloading.
- [ ] Task 12.4: Implement single-pass `evaluate_frame()` coordinating tracks, raw detections, and rule execution.
- [ ] Task 12.5: Implement event deduplication and sorting by severity (`HIGH` > `MEDIUM` > `LOW`).
- [ ] Task 12.6: Author test suite in `tests/test_rule_engine.py` testing dynamic rule toggling, parameter updates, and concurrent multi-rule firing.

---

## 9. Detailed Implementation Activities

### 9.1 Rule Engine Architecture
```
                   TrackingBatch + Raw Detections
                               │
                               ▼
               ┌───────────────────────────────┐
               │          RULE ENGINE          │
               ├───────────────────────────────┤
               │ Enabled Rule Registry:        │
               │  [x] Rule 01: Restricted Area │
               │  [x] Rule 02: Phone Usage     │
               │  [x] Rule 03: Helmet Gate     │
               │  [x] Rule 04: Crowd Density   │
               │  [x] Rule 05: Line Crossing   │
               │  [x] Rule 06: Rapid Movement  │
               └───────────────┬───────────────┘
                               │ (Single-Pass Evaluation)
                               ▼
                    Aggregate Emitted Events
                               │
                               ▼
               Deduplication & Severity Sorting
                               │
                               ▼
            List[PotentialViolationEvent] to M4
```

### 9.2 Master Rule Engine Implementation (`src/rules/rule_engine.py`)
```python
from typing import List, Dict, Any, Optional
from src.schemas import PotentialViolationEvent
from src.tracker.bytetrack import STrack
from src.adapter import ValidatedDetection
from src.rules.base_rule import BaseRule
from src.history.track_buffer import TrackHistoryBuffer

class RuleEngine:
    '''
    Master orchestrator managing lifecycle, configuration, and execution
    of all institutional surveillance violation rules.
    '''
    SEVERITY_ORDER = {"HIGH": 3, "MEDIUM": 2, "LOW": 1}
    
    def __init__(self, history_buffer: TrackHistoryBuffer):
        self.history = history_buffer
        self.rules: Dict[str, BaseRule] = {}
        self.rule_enabled: Dict[str, bool] = {}

    def register_rule(self, rule: BaseRule, enabled: bool = True):
        self.rules[rule.rule_id] = rule
        self.rule_enabled[rule.rule_id] = enabled

    def set_rule_enabled(self, rule_id: str, enabled: bool):
        if rule_id in self.rules:
            self.rule_enabled[rule_id] = enabled

    def update_rule_config(self, rule_id: str, new_config: Dict[str, Any]):
        '''Thread-safe parameter hot-reload at runtime'''
        if rule_id in self.rules:
            self.rules[rule_id].update_config(new_config)

    def evaluate_frame(
        self,
        active_tracks: List[STrack],
        raw_detections: List[ValidatedDetection],
        frame_index: int,
        pts_timestamp_ms: float,
        camera_id: str
    ) -> List[PotentialViolationEvent]:
        all_events: List[PotentialViolationEvent] = []
        
        for rule_id, rule in self.rules.items():
            if not self.rule_enabled.get(rule_id, False):
                continue
                
            # Invoke unified polymorphic rule evaluation
            events = rule.evaluate(
                active_tracks=active_tracks,
                raw_detections=raw_detections,
                frame_index=frame_index,
                pts_timestamp_ms=pts_timestamp_ms,
                camera_id=camera_id
            )
            all_events.extend(events)
            
        # Sort events by severity descending
        all_events.sort(key=lambda ev: self.SEVERITY_ORDER.get(ev.severity, 0), reverse=True)
        return all_events
```

---

## 10. Expected Technical Outputs
- `services/tracking/src/rules/rule_engine.py` master orchestrator.
- Unified configuration parser loading multi-rule specifications.
- Unit test suite verifying dynamic configuration swaps and rule toggling.

---

## 11. Inputs
- Active tracks, raw detections, frame metadata, configuration dictionaries.

---

## 12. Outputs
- Prioritized list of `PotentialViolationEvent` payloads.

---

## 13. Files / Modules / Artifacts Expected to be Created
- `services/tracking/src/rules/rule_engine.py`
- `services/tracking/configs/rules_config.yaml`
- `services/tracking/tests/test_rule_engine.py`

---

## 14. Interface / Handoff Information
- The `RuleEngine.evaluate_frame()` method is the single entry point called by M4's `pipeline_runner.py`.

---

## 15. Acceptance Criteria
- [ ] Disabling a rule via `set_rule_enabled(rule_id, False)` immediately stops event generation for that rule.
- [ ] Hot-reloading dwell time from 2.0s to 4.0s updates detection behavior on the subsequent frame without restart.
- [ ] Multiple rules firing on the same frame are returned sorted by severity (`HIGH` before `MEDIUM`).
- [ ] Zero unhandled exceptions if a rule receives an empty track list.

---

## 16. Tests
```bash
pytest services/tracking/tests/test_rule_engine.py -v
```

---

## 17. Metrics to Measure
- **Engine Orchestration Overhead:** Combined execution of all 6 rules $< 4.5\text{ms}$ per frame.
- **Hot-Reload Latency:** Parameter swap occurs in $< 1.0\text{ms}$.

---

## 18. Parallel Work Possible for M1 / M3 / M4
- **M1:** Final model packaging and ONNX export.
- **M3:** Polishing user management and camera administration UI.
- **M4:** Integrating `RuleEngine` into backend pipeline runner.

---

## 19. What This Phase Unblocks
- **Unblocks Full System Integration (Checkpoint CP-5):** Complete, unified rule subsystem ready for master pipeline merger.

---

## 20. Potential Blockers
- **Thread Safety during Config Reload:** Active frame processing thread reading config while backend updates it.
  - *Mitigation:* Implement copy-on-write parameter swapping in rule update methods.

---

## 21. Fallback Strategy
- If dynamic hot-reload causes concurrency race conditions, require configuration updates to apply on the next video clip or camera restart.

---

## 22. Documentation Required
- Document all configurable rule parameters and YAML schema in `services/tracking/README.md`.

---

## 23. Definition of Done
Phase 12 is complete when `test_rule_engine.py` verifies correct multi-rule orchestration, severity sorting, and dynamic runtime parameter modification.
