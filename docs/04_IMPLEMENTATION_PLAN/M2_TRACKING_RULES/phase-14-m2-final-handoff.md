# Phase 14: Subsystem Packaging, Documentation, and Final Integration Handoff

## 1. Phase Title
**Phase 14: Tracking & Rule Engine Subsystem Packaging, API Documentation, and M2 $\rightarrow$ M4 Integration Delivery**

---

## 2. Purpose
The purpose of this phase is to package the completed, tested, and stabilized Module 2 tracking and rule evaluation subsystem into an immutable, versioned deliverable for M4's master pipeline runner. In multi-developer engineering projects, handoffs frequently fail due to missing configuration files, undocumented constructor parameters, and unstated hardware/optical assumptions. This phase freezes the M2 codebase, provides turnkey initialization runbooks, documents known optical limitations, and delivers a clean programmatic API conforming to all system interface contracts.

---

## 3. Objective
1. Package the complete tracking and rule engine into `services/tracking/` with unified entry points.
2. Provide `create_rule_engine(config_path)` factory function instantiating the full tracking and multi-rule pipeline.
3. Deliver comprehensive API documentation covering input schemas, output events, configuration parameters, and error codes.
4. Document known optical limitations (perspective foreshortening, distant phone visibility, crowd occlusion limits).
5. Conduct formal integration handoff with M4 (System Lead) and verify clean execution in master `pipeline_runner.py`.

---

## 4. Prerequisites
- Phase 13 completed (all 24 test scenarios passing).
- Clean linting and unit test execution across `services/tracking/`.

---

## 5. Dependencies on Previous M2 Phases
- **M2 Phases 01–13:** Consolidated tracking and rule subsystem.

---

## 6. Dependencies on M1
- Consuming frozen M1 model weights and detection adapter.

---

## 7. Dependencies on M4
- Handoff to M4's `services/pipeline/pipeline_runner.py`.

---

## 8. Tasks
- [ ] Task 14.1: Author top-level factory `create_tracking_subsystem(config)` in `services/tracking/__init__.py`.
- [ ] Task 14.2: Finalize `services/tracking/configs/production_rules.yaml` with campus-calibrated thresholds.
- [ ] Task 14.3: Author complete M2 Technical Integration Guide in `services/tracking/README.md`.
- [ ] Task 14.4: Document Optical & Camera Limitations Guide detailing mounting height, angles, and lighting constraints.
- [ ] Task 14.5: Author smoke test script `services/tracking/scripts/smoke_test.py` running 50 synthetic frames.
- [ ] Task 14.6: Conduct final handoff walkthrough with M4 Integration Lead and obtain formal sign-off.

---

## 9. Detailed Implementation Activities

### 9.1 Top-Level Factory Interface (`services/tracking/__init__.py`)
```python
import yaml
from pathlib import Path
from typing import Dict, Any, Tuple
from src.adapter import DetectionInputAdapter
from src.tracker.bytetrack import ByteTracker
from src.history.track_buffer import TrackHistoryBuffer
from src.rules.rule_engine import RuleEngine
from src.rules.restricted_zone import RestrictedZoneRule
from src.rules.phone_usage import PhoneUsageRule
from src.rules.helmet_rule import HelmetViolationRule
from src.rules.crowd_rule import CrowdDetectionRule
from src.rules.line_crossing import LineCrossingRule
from src.rules.movement_rule import RapidMovementRule

def create_tracking_subsystem(config_path: str) -> Tuple[DetectionInputAdapter, ByteTracker, TrackHistoryBuffer, RuleEngine]:
    '''
    Turnkey factory instantiating the complete M2 tracking and rule engine subsystem.
    Used directly by M4's master pipeline runner.
    '''
    with open(config_path, 'r') as f:
        cfg = yaml.safe_load(f)
        
    adapter = DetectionInputAdapter(min_confidence=cfg.get('tracker', {}).get('min_detection_conf', 0.25))
    tracker = ByteTracker(
        track_thresh=cfg.get('tracker', {}).get('track_thresh', 0.50),
        match_thresh=cfg.get('tracker', {}).get('match_thresh', 0.70)
    )
    history = TrackHistoryBuffer(max_history_len=90)
    engine = RuleEngine(history_buffer=history)
    
    # Instantiate and register enabled rules from YAML
    rules_cfg = cfg.get('rules', {})
    if 'restricted_zone' in rules_cfg:
        engine.register_rule(RestrictedZoneRule(rules_cfg['restricted_zone']))
    if 'phone_usage' in rules_cfg:
        engine.register_rule(PhoneUsageRule(rules_cfg['phone_usage']))
    if 'helmet_rule' in rules_cfg:
        engine.register_rule(HelmetViolationRule(rules_cfg['helmet_rule']))
    if 'crowd_rule' in rules_cfg:
        engine.register_rule(CrowdDetectionRule(rules_cfg['crowd_rule']))
    if 'line_crossing' in rules_cfg:
        engine.register_rule(LineCrossingRule(rules_cfg['line_crossing'], history))
    if 'movement_rule' in rules_cfg:
        engine.register_rule(RapidMovementRule(rules_cfg['movement_rule'], history))
        
    return adapter, tracker, history, engine
```

### 9.2 Optical & Camera Limitations Manifest
1. **Camera Mounting Height & Angle:** Cameras must be rigidly mounted at $2.5\text{m}\text{--}4.0\text{m}$ height with downward tilt $30^\circ\text{--}45^\circ$. Pure overhead top-down views ($>70^\circ$) occlude torso/phone relationships.
2. **Effective Range for Phone Detection:** Exam hall cameras must be placed $\le 5\text{m}$ from student seating. Beyond 5m, phone bounding boxes fall below $15 \times 15$ pixels, causing detection drops.
3. **Helmet Detection Illumination:** Entry gate roadways require minimum 20 lux lighting. Unlit night gates cause unhelmeted dark hair to merge into background shadows.
4. **Image-Space Movement Calibration:** Rapid movement thresholds must be calibrated per camera perspective. Do not compare raw normalized velocities across cameras with differing focal lengths.

---

## 10. Expected Technical Outputs
- Standalone `services/tracking/` package with factory initialization.
- Production configuration: `services/tracking/configs/production_rules.yaml`.
- Comprehensive developer manual: `services/tracking/README.md`.
- Handoff sign-off document.

---

## 11. Inputs
- Finalized rule code, tested configuration parameters, integration documentation.

---

## 12. Outputs
- Turnkey tracking and rule engine subsystem consumable by M4 with a single factory import.

---

## 13. Files / Modules / Artifacts Expected to be Created
- `services/tracking/__init__.py`
- `services/tracking/configs/production_rules.yaml`
- `services/tracking/README.md`
- `services/tracking/scripts/smoke_test.py`

---

## 14. Interface / Handoff Information
- Clean programmatic interface:
  ```python
  from services.tracking import create_tracking_subsystem
  adapter, tracker, history, engine = create_tracking_subsystem("configs/production_rules.yaml")
  ```
- No internal tracking knowledge required by M4; M4 calls `engine.evaluate_frame()` and handles the returned `PotentialViolationEvent` list.

---

## 15. Acceptance Criteria
- [ ] `smoke_test.py` boots the entire tracking subsystem and executes 50 frames with exit code 0.
- [ ] Subsystem imports cleanly in M4's environment without missing dependency errors.
- [ ] Output events match `MODULE_INTERFACE_CONTRACT.md` Contract 5 with $100\%$ Pydantic validation compliance.
- [ ] Formal handoff review completed and approved by M4 Integration Lead.

---

## 16. Tests
```bash
# Execute standalone tracking smoke test
python services/tracking/scripts/smoke_test.py
```

---

## 17. Metrics to Measure
- **Cold Boot Initialization Time:** Subsystem initializes in $< 50\text{ms}$.
- **Package Modularity:** Exactly 0 external dependencies outside standard Python numerical stack (`numpy`, `scipy`, `filterpy`, `shapely`, `pydantic`).

---

## 18. Parallel Work Possible for M1 / M3 / M4
- **All Members:** Conducting full system end-to-end rehearsals and viva presentation dry-runs.

---

## 19. What This Phase Unblocks
- **Unblocks Final System Integration & Viva Defense (Stage 10):** The tracking and behavioral intelligence of the surveillance system is complete, packaged, and verified.

---

## 20. Potential Blockers
- None (all core functionality hardened in earlier phases).

---

## 21. Fallback Strategy
- Maintain standalone testing script (`smoke_test.py`) as an emergency demonstration fallback in case backend or frontend services encounter live demo network issues.

---

## 22. Documentation Required
- Complete `services/tracking/README.md` and update `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/README.md`.

---

## 23. Definition of Done
Phase 14 is complete when the tracking subsystem is packaged, the smoke test passes cleanly, and formal integration sign-off is completed with M4.
