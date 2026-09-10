# Phase 12 — M1 + M2 + Backend Integration

**Document ID:** `M4-PHASE-12`  
**Track:** M4 — Integration / Backend / System Engineer (Vaibhav)
**Estimated Duration:** Days 41–44 (Stage 7 & 8 Master Timeline)  
**Deliverables:** M1 detector adapter (`m1_adapter.py`), M2 tracker and rule engine adapter (`m2_adapter.py`), data normalization bridge, unified pipeline loop, and end-to-end integration tests.

---

## 1. Phase Objective
Integrate the upstream machine learning detection outputs (M1) and tracking/rule evaluations (M2) into the backend processing pipeline. This phase establishes typed adapters that translate M1's `DetectionBatch` into M2's tracking input, channels M2's `PotentialViolationPayload` events into M4's event queue, aligns timestamps across modules, and validates the entire inference-to-persistence flow using recorded video footage.

---

## 2. Why This Phase Exists
M1, M2, and M4 are developed by different engineers. Without a formalized adapter layer, minor differences in data structures (e.g. bounding box format `[ymin, xmin, ymax, xmax]` vs `[xmin, ymin, xmax, ymax]` or integer vs float track IDs) cause silent integration failures. Phase 12 guarantees:
- Strict contract translation: Converts and validates all intermediate data structures using `MODULE_INTERFACE_CONTRACT.md`.
- Decoupled fault isolation: If M1 or M2 encounters a corrupted frame, the adapter catches the exception, logs diagnostic details, and prevents application crashes.
- Seamless mock fallback: Allows running the backend with synthetic detections when GPU or model weights are unavailable.

---

## 3. Prerequisites
- Completion of Phase 07 (Pipeline Orchestrator) and Phase 08 (Violation Event Integration).
- Authoritative interface contracts in [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md).
- Access to M1 weights (`models/weights/yolov8n.pt`) and M2 rule classes.

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** Ingests frames and outputs `DetectionBatch` (Contract 1).
- **M2 Dependency (Tracking & Rule Engine):** Ingests detections, maintains tracks (Contract 3), evaluates rules, and outputs `PotentialViolationPayload` (Contract 5).
- **M3 Dependency (Frontend / Dashboard):** Indirect; displays integrated results.
- **External & System Dependencies:** PyTorch, Ultralytics YOLO, NumPy, OpenCV.

---

## 5. Inputs
- Raw video frames from `CameraWorker`.
- M1 `DetectionBatch` format (Contract 1):
  ```python
  {
      "camera_id": "CAM_CORRIDOR_01",
      "frame_index": 210,
      "pts_ms": 7000.0,
      "boxes": [[0.38, 0.31, 0.44, 0.67]],  # [ymin, xmin, ymax, xmax]
      "confidences": [0.912],
      "class_ids": [0],
      "class_names": ["person"]
  }
  ```

---

## 6. Detailed Implementation Tasks

### 6.1 M1 Detection Adapter (`app/pipeline/m1_adapter.py`)
Implement the bridge between camera frames and M1 detector:
```python
import numpy as np
from typing import Dict, Any, List
from app.core.logging import logger

class M1DetectorAdapter:
    def __init__(self, model_path: str = "models/weights/yolov8n.pt"):
        self.model = None
        self.is_mock = False
        try:
            from ultralytics import YOLO
            self.model = YOLO(model_path)
            logger.info(f"Loaded M1 YOLO model from {model_path}")
        except Exception as e:
            logger.warning(f"Could not load YOLO model ({e}). Using mock detector adapter.")
            self.is_mock = True

    def detect(self, frame: np.ndarray, camera_id: str, frame_index: int, pts_ms: float) -> Dict[str, Any]:
        if self.is_mock or self.model is None:
            # Synthetic detection for testing
            return {
                "camera_id": camera_id,
                "frame_index": frame_index,
                "pts_ms": pts_ms,
                "boxes": [[0.30, 0.40, 0.70, 0.60]],
                "confidences": [0.88],
                "class_ids": [0],
                "class_names": ["person"]
            }

        # Real YOLO inference
        results = self.model(frame, verbose=False)[0]
        h, w = frame.shape[:2]
        boxes_norm = []
        confidences = []
        class_ids = []
        class_names = []

        for box in results.boxes:
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            boxes_norm.append([y1 / h, x1 / w, y2 / h, x2 / w])  # Normalize to [ymin, xmin, ymax, xmax]
            confidences.append(float(box.conf[0]))
            cls_id = int(box.cls[0])
            class_ids.append(cls_id)
            class_names.append(results.names[cls_id])

        return {
            "camera_id": camera_id,
            "frame_index": frame_index,
            "pts_ms": pts_ms,
            "boxes": boxes_norm,
            "confidences": confidences,
            "class_ids": class_ids,
            "class_names": class_names
        }
```

### 6.2 M2 Tracking & Rule Engine Adapter (`app/pipeline/m2_adapter.py`)
Implement the bridge between detections and M2 rule evaluation:
- Ingests `DetectionBatch`.
- Forwards detections to M2 ByteTrack tracker.
- Evaluates active rules (`RestrictedZoneRule`, `HelmetRule`, etc.) for `camera_id`.
- When a rule triggers, formats and emits `PotentialViolationPayload` (Contract 5) directly into M4's ingestion queue (`asyncio.Queue`).

### 6.3 Pipeline Integration Loop
In `CameraWorker`:
- For each decoded frame:
  1. Calls `m1_adapter.detect(frame, ...)`.
  2. Forwards output to `m2_adapter.process(detections, frame)`.
  3. If violation event emitted $\rightarrow$ dispatches to `violation_service.persist_violation_event()`.

---

## 7. Expected Technical Outputs
1. Modular `M1DetectorAdapter` converting raw frames into Contract 1 detection batches.
2. Modular `M2RuleAdapter` evaluating rules and emitting Contract 5 violation events.
3. Automated integration test verifying full pipeline flow on test video.
4. Robust mock fallback enabling pipeline execution without GPU hardware.

---

## 8. Files, Modules, and Components Created or Modified
- `backend/app/pipeline/m1_adapter.py`
- `backend/app/pipeline/m2_adapter.py`
- `backend/app/pipeline/camera_worker.py`
- `backend/tests/integration/test_m1_m2_pipeline.py`

---

## 9. Data and API Requirements
- Internal Python module communication adhering to Contract 1, 3, and 5 of `MODULE_INTERFACE_CONTRACT.md`.

---

## 10. Integration Points
- Upstream: Integrates M1 detector and M2 tracker/rule engine.
- Downstream: Dispatches persisted violations and evidence to Phase 08 & 09.

---

## 11. Acceptance Criteria
- [ ] Ingesting a test video frame returns a valid `DetectionBatch` matching Contract 1.
- [ ] Passing detections into M2 adapter generates tracking IDs that persist across sequential frames.
- [ ] Entity remaining inside configured restricted zone triggers a Contract 5 violation event.
- [ ] Emitted event is automatically ingested, persisted in `violations` table, and broadcast over WebSockets.

---

## 12. Tests and Verification
- Execute `pytest tests/integration/test_m1_m2_pipeline.py` testing the complete frame-to-event pipeline on sample video.
- Assert that coordinates, track IDs, and confidence scores match between M1/M2 and database records.

---

## 13. Parallel Work Possible with Other Members
- M1 verifies model precision metrics.
- M2 verifies tracking ID switch counts.
- M4 continues with frontend integration in Phase 13.

---

## 14. What This Phase Unblocks
- Unblocks Phase 14 (End-to-End Vertical Slice Integration).

---

## 15. Potential Blockers and Failure Modes
- Version mismatches in PyTorch / TorchVision (Mitigation: Pinned compatible versions in `requirements.txt`).

---

## 16. Fallback Approach If Dependencies Are Unavailable
If M1 YOLO weights are missing, `m1_adapter.py` automatically activates synthetic mock mode, emitting deterministic detections for testing.

---

## 17. Documentation Requirements
- Document adapter interfaces, coordinate normalization standards, and mock detector toggles in `backend/README.md`.
