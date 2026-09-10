# Phase 01: Setup, Environment, and Detection Input Adapter

## 1. Phase Title
**Phase 01: Tracking Subsystem Environment Baseline, Input Validation, and Detection Adapter Layer**

---

## 2. Purpose
The purpose of this phase is to establish the isolated development environment for Module 2 and construct a robust detection adapter layer that consumes M1 detection outputs without coupling M2 to YOLO or PyTorch runtime internals. In decoupled computer vision architectures, tracking and spatial logic must not import deep learning frameworks directly. M2 must be capable of processing live detections from M1's `DetectionAdapter`, synthetic feeds from `mock_detection_generator()`, or recorded benchmark JSON fixtures from disk with identical programmatic behavior.

---

## 3. Objective
1. Configure a Python 3.10 virtual environment containing tracking and geometry libraries (`filterpy`, `scipy`, `shapely`, `numpy<2.0.0`, `pydantic>=2.0.0`, `pytest`).
2. Implement `DetectionInputAdapter` in `services/tracking/src/adapter.py` that validates, parses, and sanitizes incoming `DetectionBatch` payloads conforming to `MODULE_INTERFACE_CONTRACT.md` Contract 1.
3. Validate coordinates ensuring all bounding boxes strictly lie within normalized bounds ($0.0 \le x_1 < x_2 \le 1.0$, $0.0 \le y_1 < y_2 \le 1.0$), discarding corrupt or out-of-order boxes.
4. Support multi-source ingestion: live detector streaming, in-memory mock generator, and precomputed offline JSON files.
5. Create unit test harness asserting that M2 runs independently on Day 1 without requiring M1's deep learning weights.

---

## 4. Prerequisites
- Review of [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md) Section 3.
- Python 3.10 development environment active.
- Access to `ai/data/benchmark/benchmark_detections.json` or `mock_detection_generator()`.

---

## 5. Dependencies on Previous M2 Phases
- *None (Foundational Phase).*

---

## 6. Dependencies on M1
- **Canonical Detection Schema:** Adherence to `DetectionBatch` and `Detection` DTO structures.
- **Mock Feeds:** Provision of `mock_detection_generator()` from M1 Phase 07.

---

## 7. Dependencies on M4
- **Monorepo Directory Conventions:** Placement under `services/tracking/` or shared root.

---

## 8. Tasks
- [ ] Task 1.1: Initialize `services/tracking/` directory structure and virtual environment requirements (`requirements.txt`).
- [ ] Task 1.2: Implement Pydantic input schemas (`Detection`, `DetectionBatch`) in `services/tracking/src/schemas.py` matching Contract 1.
- [ ] Task 1.3: Author `DetectionInputAdapter` class validating box bounds, filtering unapproved class names, and extracting normalized centroids.
- [ ] Task 1.4: Implement file loader utility reading offline recorded detections from JSON.
- [ ] Task 1.5: Author unit tests in `services/tracking/tests/test_detection_adapter.py` validating boundary sanitization, missing frame handling, and empty detection lists.

---

## 9. Detailed Implementation Activities

### 9.1 Directory Structure
```
services/tracking/
├── configs/
│   ├── tracker_params.yaml       # ByteTrack thresholds, max lost frames
│   └── rules_config.yaml         # Zone polygons, dwell times, rule sensitivities
├── src/
│   ├── __init__.py
│   ├── adapter.py                # DetectionInputAdapter
│   ├── schemas.py                # Pydantic contracts (Contract 1, 2, 3, 4, 5)
│   ├── tracker/
│   │   ├── __init__.py
│   │   ├── bytetrack.py          # Core multi-object tracker
│   │   ├── kalman.py             # 8-state Kalman filter
│   │   └── matching.py           # Hungarian IoU association
│   ├── history/
│   │   ├── __init__.py
│   │   ├── track_buffer.py       # Rolling 90-frame trajectory buffer
│   │   └── association.py        # Person-Phone & Rider-Helmet binder
│   ├── spatial/
│   │   ├── __init__.py
│   │   ├── geometry.py           # Point-in-polygon, line intersection
│   │   └── temporal.py           # Dwell timers, debouncers, cooldowns
│   ├── rules/
│   │   ├── __init__.py
│   │   ├── base_rule.py          # Abstract rule interface
│   │   ├── restricted_zone.py    # Rule 01 (Milestone 1 Core)
│   │   ├── phone_usage.py        # Rule 02
│   │   ├── helmet_rule.py        # Rule 03
│   │   ├── crowd_rule.py         # Rule 04
│   │   ├── line_crossing.py      # Rule 05
│   │   ├── movement_rule.py      # Rule 06
│   │   └── rule_engine.py        # Master RuleEngine orchestrator
│   └── utils/
│       └── mock_stream.py        # Local mock stream consumer
└── tests/
    ├── test_detection_adapter.py
    └── fixtures/
```

### 9.2 Detection Input Adapter Implementation (`src/adapter.py`)
```python
from typing import List, Optional, Dict, Any
import numpy as np
from pydantic import BaseModel, Field, ValidationError

class Detection(BaseModel):
    detection_id: str = ""
    class_name: str
    confidence: float
    bbox_normalized: List[float] # [x1, y1, x2, y2]
    class_id: Optional[int] = None

class NativeResolution(BaseModel):
    width: int
    height: int

class DetectionBatch(BaseModel):
    schema_version: str = "1.0.0"
    camera_id: str
    frame_index: int
    pts_timestamp_ms: float
    native_resolution: NativeResolution
    detections: List[Detection]

class ValidatedDetection:
    '''Internal lightweight structure for fast tracking association'''
    __slots__ = ('detection_id', 'class_name', 'confidence', 'bbox_norm', 'centroid_norm', 'bottom_center')
    def __init__(self, detection_id: str, class_name: str, confidence: float, bbox: List[float]):
        self.detection_id = detection_id
        self.class_name = class_name
        self.confidence = confidence
        self.bbox_norm = bbox # [x1, y1, x2, y2]
        # Standard center
        self.centroid_norm = ((bbox[0] + bbox[2]) / 2.0, (bbox[1] + bbox[3]) / 2.0)
        # Ground foot-point (center of bottom edge) - vital for zone containment
        self.bottom_center = ((bbox[0] + bbox[2]) / 2.0, bbox[3])

class DetectionInputAdapter:
    ALLOWED_CLASSES = {"person", "phone", "helmet", "motorcycle"}
    
    def __init__(self, min_confidence: float = 0.20):
        self.min_confidence = min_confidence

    def sanitize_batch(self, batch: DetectionBatch) -> List[ValidatedDetection]:
        valid_items: List[ValidatedDetection] = []
        for det in batch.detections:
            if det.class_name not in self.ALLOWED_CLASSES:
                continue
            if det.confidence < self.min_confidence:
                continue
            b = det.bbox_normalized
            if len(b) != 4:
                continue
            # Validate normalized coordinate boundaries
            x1, y1, x2, y2 = b[0], b[1], b[2], b[3]
            if not (0.0 <= x1 < x2 <= 1.0 and 0.0 <= y1 < y2 <= 1.0):
                # Clamp minor boundary drift if within epsilon
                x1 = max(0.0, min(x1, 0.999))
                y1 = max(0.0, min(y1, 0.999))
                x2 = max(x1 + 0.001, min(x2, 1.0))
                y2 = max(y1 + 0.001, min(y2, 1.0))
                
            valid_items.append(
                ValidatedDetection(
                    detection_id=det.detection_id,
                    class_name=det.class_name,
                    confidence=det.confidence,
                    bbox=[x1, y1, x2, y2]
                )
            )
        return valid_items
```

---

## 10. Expected Technical Outputs
- Operational `DetectionInputAdapter` providing data sanitization and foot-point extraction.
- Pydantic DTO models in `schemas.py` matching Contract 1.
- Unit test suite verifying malformed coordinate rejection.

---

## 11. Inputs
- `DetectionBatch` payloads from M1 detector, mock generator, or precomputed JSON.

---

## 12. Outputs
- Sanitized `List[ValidatedDetection]` with computed `bottom_center` ground projection coordinates.

---

## 13. Files / Modules / Artifacts Expected to be Created
- `services/tracking/requirements.txt`
- `services/tracking/src/schemas.py`
- `services/tracking/src/adapter.py`
- `services/tracking/tests/test_detection_adapter.py`

---

## 14. Interface / Handoff Information
- Consumes M1's `DetectionBatch`. Handoff is purely in-memory.
- Produces internal `ValidatedDetection` objects for `ByteTrack` in Phase 02.

---

## 15. Acceptance Criteria
- [ ] Rejects bounding boxes with $x_2 \le x_1$ or $y_2 \le y_1$.
- [ ] Filters out any class not in `{"person", "phone", "helmet", "motorcycle"}`.
- [ ] Generates valid bottom-center foot points within $[0.0, 1.0]$.
- [ ] Handles frames with 0 detections cleanly without throwing exceptions.
- [ ] Adapter overhead is $< 0.2\text{ms}$ for 20 bounding boxes.

---

## 16. Tests
```bash
pytest services/tracking/tests/test_detection_adapter.py -v
```

---

## 17. Metrics to Measure
- **Adapter Validation Latency:** Target $< 0.3\text{ms}$ per frame.
- **Coordinate Out-of-Bounds Rejection Rate:** Verified on corrupted test fixtures.

---

## 18. Parallel Work Possible for M1 / M3 / M4
- **M1:** Preparing dataset splits and baseline YOLO model.
- **M3:** Building React dashboard shell and design system.
- **M4:** Building FastAPI backend and PostgreSQL models.

---

## 19. What This Phase Unblocks
- **Unblocks M2 Phase 02 (Multi-Object Tracking):** Tracker can now receive clean, normalized bounding box data.

---

## 20. Potential Blockers
- **Pydantic Validation Overhead:** Slow parsing on high-frequency streams.
  - *Mitigation:* In-memory calls pass instantiated DTOs; validation occurs at interface boundaries.

---

## 21. Fallback Strategy
- If M1 mock feeds are not accessible, use standard Python list-of-dicts with lightweight coordinate clamping.

---

## 22. Documentation Required
- Add `services/tracking/README.md` documenting input requirements and coordinate conventions.

---

## 23. Definition of Done
Phase 01 is complete when `test_detection_adapter.py` passes 100% of test assertions, validating clean ingestion of mock and benchmark detection streams.
