# Phase 04: Detection Inference Pipeline and Pre/Post-Processing Engine

## 1. Phase Title
**Phase 04: Detection Inference Pipeline, Letterboxing Engine, Normalized Coordinate Transformation, and Adapter Contract**

---

## 2. Purpose
The purpose of this phase is to build the production inference class `YOLODetector` that wraps the deep learning model and delivers clean, deterministic, and contract-compliant detection data to M2. Direct model outputs (raw bounding boxes in letterboxed pixel coordinates, arbitrary tensor structures) cannot be consumed by a tracking engine without translation. This phase implements robust frame letterboxing, coordinate de-normalization back to native frame space, confidence thresholding, NMS, and strict formatting conforming to `MODULE_INTERFACE_CONTRACT.md` Contract 1.

---

## 3. Objective
1. Implement the modular `YOLODetector` class supporting both single-frame and batch inference.
2. Implement frame preprocessing with letterbox padding preserving native aspect ratios without visual distortion.
3. Implement post-processing converting model output coordinates back to native resolution and normalizing them to $[0.0, 1.0]$.
4. Format output payloads strictly matching `DetectionBatch` and `Detection` Pydantic models.
5. Provide optional debug visualization overlays (bounding boxes, class tags, confidence scores) without corrupting raw data pipelines.

---

## 4. Prerequisites
- Phase 01 completed.
- Review of [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md) Section 3.

---

## 5. Dependencies on M1 Previous Phases
- **M1 Phase 01 & 03:** Utilizing base configuration and model loading wrappers.

---

## 6. Dependencies on M2 / M3 / M4
- **M2 (Tracking / Rules):** Strict alignment with M2's expected `DetectionBatch` input structure.
- **M3 (Frontend):** None.
- **M4 (Backend Lead):** Conformance to Pydantic schema validation rules.

---

## 7. Tasks
- [ ] Task 4.1: Author `ai/src/preprocess.py` implementing aspect-ratio preserving letterboxing for input tensors.
- [ ] Task 4.2: Author `ai/src/postprocess.py` implementing coordinate unpadding, bounding box clipping to $[0.0, 1.0]$, and confidence filtering.
- [ ] Task 4.3: Implement `YOLODetector` class in `ai/src/detector.py` providing `detect_frame(frame, frame_index, pts_timestamp_ms, camera_id) -> DetectionBatch`.
- [ ] Task 4.4: Add error handling for empty frames, corrupt image matrices, and resolution shifts.
- [ ] Task 4.5: Implement optional debug drawer in `ai/src/utils/visualizer.py` rendering labeled bounding boxes onto diagnostic frames.
- [ ] Task 4.6: Author comprehensive unit test suite in `ai/tests/test_detector_pipeline.py` verifying coordinate accuracy, normalization bounds, and schema conformance.

---

## 8. Detailed Implementation Activities

### 8.1 Coordinate Transformation Mathematics
Surveillance frames must be resized to the model's input dimension (e.g. $640 	imes 640$) without stretching:
1. **Scale Factor:** $r = \min\left(rac{640}{W_{\text{native}}}, rac{640}{H_{\text{native}}}
ight)$
2. **New Scaled Dimensions:** $(w_{\text{unpad}}, h_{\text{unpad}}) = (\text{round}(W_{\text{native}} 	imes r), \text{round}(H_{\text{native}} 	imes r))$
3. **Padding Offsets:** $dw = rac{640 - w_{\text{unpad}}}{2}, \quad dh = rac{640 - h_{\text{unpad}}}{2}$
4. **Post-Inference Unpadding to Native Pixels:**
   $$x_{\text{pixel}} = rac{x_{\text{model}} - dw}{r}, \quad y_{\text{pixel}} = rac{y_{\text{model}} - dh}{r}$$
5. **Final Normalization for Contract 1:**
   $$x_{\text{norm}} = \text{clamp}\left(rac{x_{\text{pixel}}}{W_{\text{native}}}, 0.0, 1.0
ight), \quad y_{\text{norm}} = \text{clamp}\left(rac{y_{\text{pixel}}}{H_{\text{native}}}, 0.0, 1.0
ight)$$

### 8.2 Canonical `YOLODetector` Class (`ai/src/detector.py`)
```python
import cv2
import numpy as np
import torch
from typing import List, Dict, Any, Optional
from ultralytics import YOLO
from pydantic import BaseModel, Field

# Pydantic Schemas conforming to MODULE_INTERFACE_CONTRACT.md Contract 1
class Detection(BaseModel):
    detection_id: str
    class_name: str
    confidence: float
    bbox_normalized: List[float]  # [x1, y1, x2, y2]
    class_id: Optional[int] = None

# Backward compatibility alias
DetectionItem = Detection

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

class YOLODetector:
    def __init__(self, weights_path: str, config: Dict[str, Any]):
        self.config = config
        self.device = config.get("device", "cuda:0" if torch.cuda.is_available() else "cpu")
        self.conf_thresh = config.get("confidence_threshold", 0.25)
        self.iou_thresh = config.get("iou_threshold", 0.45)
        self.input_size = config.get("input_size", (640, 640))
        self.class_names = config.get("class_names", {0: "person", 1: "phone", 2: "helmet", 3: "motorcycle"})
        
        print(f"[YOLODetector] Loading weights from {weights_path} onto {self.device}...")
        self.model = YOLO(weights_path)
        
    def detect_frame(self, frame: np.ndarray, frame_index: int, pts_timestamp_ms: float, camera_id: str = "CAM_01") -> DetectionBatch:
        if frame is None or frame.size == 0:
            raise ValueError(f"Empty or null frame received at index {frame_index}")
            
        h_native, w_native = frame.shape[:2]
        
        # Run inference
        results = self.model.predict(
            source=frame,
            conf=self.conf_thresh,
            iou=self.iou_thresh,
            imgsz=self.input_size[0],
            device=self.device,
            verbose=False
        )
        
        detections_list: List[DetectionItem] = []
        if len(results) > 0 and results[0].boxes is not None:
            boxes = results[0].boxes
            for idx, box in enumerate(boxes):
                cls_id = int(box.cls[0].item())
                confidence = float(box.conf[0].item())
                
                # Class name mapping
                class_name = self.class_names.get(cls_id, f"unknown_{cls_id}")
                if class_name not in ["person", "phone", "helmet", "motorcycle"]:
                    continue # Filter out non-target classes
                    
                # Convert coordinates to normalized [x1, y1, x2, y2]
                xyxy = box.xyxy[0].cpu().numpy()
                x1 = float(np.clip(xyxy[0] / w_native, 0.0, 1.0))
                y1 = float(np.clip(xyxy[1] / h_native, 0.0, 1.0))
                x2 = float(np.clip(xyxy[2] / w_native, 0.0, 1.0))
                y2 = float(np.clip(xyxy[3] / h_native, 0.0, 1.0))
                
                # Assert valid box ordering
                if x2 > x1 and y2 > y1:
                    detections_list.append(
                        DetectionItem(
                            detection_id=f"det_{frame_index}_{idx:02d}",
                            class_name=class_name,
                            confidence=round(confidence, 4),
                            bbox_normalized=[round(x1, 4), round(y1, 4), round(x2, 4), round(y2, 4)]
                        )
                    )
                    
        return DetectionBatch(
            camera_id=camera_id,
            frame_index=frame_index,
            pts_timestamp_ms=round(pts_timestamp_ms, 2),
            native_resolution=NativeResolution(width=w_native, height=h_native),
            detections=detections_list
        )
```

---

## 9. Expected Technical Outputs
- `ai/src/detector.py` providing production `YOLODetector` engine.
- Pydantic models for `DetectionBatch` and `DetectionItem`.
- `ai/src/utils/visualizer.py` for rendering debug annotations.
- Unit test suite verifying coordinate bounding properties and contract conformance.

---

## 10. Inputs
- Input video frames (`np.ndarray` BGR, uint8).
- Frame metadata: `frame_index`, `pts_timestamp_ms`, `camera_id`.
- Model weights and configuration dictionary.

---

## 11. Outputs
- Serialized `DetectionBatch` objects strictly adhering to `MODULE_INTERFACE_CONTRACT.md`.

---

## 12. Files / Modules / Artifacts Expected to be Created
- `ai/src/detector.py`
- `ai/src/preprocess.py`
- `ai/src/postprocess.py`
- `ai/src/utils/visualizer.py`
- `ai/tests/test_detector_pipeline.py`

---

## 13. Interface / Handoff Information
- The `YOLODetector.detect_frame()` method is the single programmatic interface called by M2 or the M4 pipeline runner loop (`pipeline_runner.py`).
- No YOLO or PyTorch imports are exposed to M2; M2 receives pure Python `DetectionBatch` objects.

---

## 14. Acceptance Criteria
- [ ] Bounding boxes are guaranteed to be normalized within `0.0 <= x1 < x2 <= 1.0` and `0.0 <= y1 < y2 <= 1.0`.
- [ ] When a frame contains zero detections, an empty `detections: []` list is returned without throwing an exception.
- [ ] Corrupted or empty input frames raise a descriptive `ValueError` rather than an unhandled segmentation fault.
- [ ] Output payload passes Pydantic v2 validation against the canonical schema.
- [ ] Optional debug visualization accurately plots boxes matching the native video dimensions.

---

## 15. Tests
```bash
# Run unit tests on inference pipeline
pytest ai/tests/test_detector_pipeline.py -v
```

---

## 16. Metrics to Measure
- **Preprocessing Overhead:** Time to letterbox/pad frame ($< 3.0\text{ms}$).
- **Postprocessing Overhead:** Coordinate unpadding, NMS, and Pydantic serialization ($< 2.5\text{ms}$).
- **Coordinate Precision:** Difference between native bounding box and unpadded box ($< 0.5$ pixels).

---

## 17. What Can Be Developed in Parallel
- **M2 (Tracking / Rules):** Implementing `ByteTrackAdapter` configured to accept `DetectionBatch` objects.
- **M3 (Frontend):** Developing Incident Detail modal and evidence video playback UI.
- **M4 (Backend Lead):** Implementing video keyframe and clip extraction utilities using FFmpeg.

---

## 18. What This Phase Unblocks
- **Unblocks M2 Integration:** M2 can now connect to `YOLODetector` directly or consume its serialized output for tracking experiments.
- **Unblocks M1 Phase 07 (Detection Output & M2 Handoff):** Solidifies the concrete adapter class.

---

## 19. Potential Blockers
- **Resolution Mismatch During Debug Drawing:** Drawing normalized coordinates on a resized frame produces misaligned boxes.
  - *Mitigation:* Denormalize using native width/height explicitly in the visualizer utility.

---

## 20. Fallback Strategy
- If Pydantic model serialization introduces measurable latency bottlenecks during real-time video loops ($> 5\text{ms}$), support a lightweight dataclass or raw tuple export mode for internal pipeline loops while retaining Pydantic for external network interfaces.

---

## 21. Documentation Required
- Document `YOLODetector` class methods, parameters, and return types in `ai/README.md`.
- Provide code example of invoking detector within a video capture loop.

---

## 22. Completion / Definition of Done
Phase 04 is complete when `test_detector_pipeline.py` passes all unit tests, confirming that `YOLODetector` processes arbitrary video frames and returns valid, normalized `DetectionBatch` objects.
