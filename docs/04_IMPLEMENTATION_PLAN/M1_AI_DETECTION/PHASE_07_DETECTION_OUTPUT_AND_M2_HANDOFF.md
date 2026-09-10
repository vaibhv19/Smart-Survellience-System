# Phase 07: Detection Output Serialization, Adapter Interface, and M2 Handoff

## 1. Phase Title
**Phase 07: Detection Output Serialization, In-Memory Adapter Interface, and M1 $\rightarrow$ M2 Subsystem Handoff**

---

## 2. Purpose
The purpose of this phase is to establish the formal, frozen programmatic interface between M1's computer vision detector and M2's multi-object tracking subsystem. In integrated surveillance architectures, tracking and rule logic must be completely isolated from deep learning framework internals (YOLO, PyTorch tensors, CUDA buffers). This phase provides a clean in-memory adapter class (`DetectionAdapter`) and mock detection utilities conforming exactly to `MODULE_INTERFACE_CONTRACT.md` Contract 1, ensuring zero friction during Milestone 1 integration.

---

## 3. Objective
1. Implement the `DetectionAdapter` class wrapping `YOLODetector` to output standardized `DetectionBatch` payloads.
2. Enforce strict coordinate normalization $[0.0, 1.0]$, monotonic frame indexing, and presentation timestamp (PTS) calculation.
3. Handle all edge cases: zero detections, single-frame bursts, missing camera IDs, and unapproved class suppression.
4. Implement `mock_detection_generator()` producing synthetic and recorded detection streams for M2 standalone testing.
5. Execute an integration dry-run with M2 verifying that M2's ByteTrack tracker can ingest 300 consecutive frames with zero exceptions.

---

## 4. Prerequisites
- Phase 04 completed (`YOLODetector` class implemented).
- Phase 05/06 completed (validated weights `best.pt` available).
- Review of [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md) Section 3.

---

## 5. Dependencies on M1 Previous Phases
- **M1 Phase 04:** Using preprocessing, postprocessing, and inference pipeline.
- **M1 Phase 05:** Loading trained weights `best.pt`.

---

## 6. Dependencies on M2 / M3 / M4
- **M2 (Tracking / Rules):** Verification of `DetectionBatch` ingestion by M2's `ByteTrackAdapter`.
- **M3 (Frontend):** None.
- **M4 (Backend Lead):** Alignment on frame timekeeping conventions (`pts_timestamp_ms`).

---

## 7. Tasks
- [ ] Task 7.1: Author `ai/src/adapter.py` defining the production `DetectionAdapter` class.
- [ ] Task 7.2: Implement deterministic PTS calculation formula: $\text{pts\_timestamp\_ms} = (\text{frame\_index} / \text{native\_fps}) 	imes 1000$.
- [ ] Task 7.3: Implement `mock_detection_generator()` in `ai/src/utils/mock_generator.py` generating realistic walking person detections.
- [ ] Task 7.4: Export 300 frames of real benchmark detections from `campus_benchmark_01.mp4` as `benchmark_detections.json` for M2 offline testing.
- [ ] Task 7.5: Author integration test `tests/integration/test_m1_m2_handoff.py` feeding detector output directly into tracker mock.
- [ ] Task 7.6: Conduct formal M1 $\rightarrow$ M2 handoff review session with M2 engineer.

---

## 8. Detailed Implementation Activities

### 8.1 In-Memory Adapter Implementation (`ai/src/adapter.py`)
```python
import numpy as np
from typing import Dict, Any, Optional
from src.detector import YOLODetector, DetectionBatch

class DetectionAdapter:
    '''
    Production adapter providing a clean, decoupled boundary between
    M1 Computer Vision models and M2 Tracking / Rule Evaluation.
    '''
    def __init__(self, weights_path: str, config: Dict[str, Any]):
        self.detector = YOLODetector(weights_path=weights_path, config=config)
        
    def process_frame(
        self, 
        frame: np.ndarray, 
        frame_index: int, 
        native_fps: float = 30.0, 
        camera_id: str = "CAM_DEFAULT"
    ) -> DetectionBatch:
        '''
        Processes a raw BGR video frame and returns a validated DetectionBatch.
        Calculates PTS deterministically from frame index and native FPS.
        '''
        pts_timestamp_ms = (frame_index / native_fps) * 1000.0
        return self.detector.detect_frame(
            frame=frame,
            frame_index=frame_index,
            pts_timestamp_ms=pts_timestamp_ms,
            camera_id=camera_id
        )
```

### 8.2 Multi-Scenario Mock Detection Generator for M2 Parallel Development (`ai/src/utils/mock_generator.py`)
```python
from typing import Generator, List
from src.detector import DetectionBatch, Detection, NativeResolution

def mock_detection_generator(
    scenario: str = "restricted_person",
    num_frames: int = 300, 
    native_fps: float = 30.0, 
    camera_id: str = "MOCK_CAM_01"
) -> Generator[DetectionBatch, None, None]:
    '''
    Generates synthetic deterministic detections simulating multiple surveillance
    scenarios. Allows M2 to develop, benchmark, and test tracking algorithms and
    all rule types without waiting for real deep learning model weights.
    
    Supported scenarios:
      - 'restricted_person': Single person walking across frame into restricted zone.
      - 'helmet_violation': Motorcycle rider without helmet entering campus gate.
      - 'helmet_compliant': Motorcycle rider wearing helmet entering campus gate.
      - 'phone_usage': Seated student with handheld phone in exam hall.
    '''
    for i in range(num_frames):
        pts_ms = (i / native_fps) * 1000.0
        detections: List[Detection] = []
        
        if scenario == "restricted_person":
            # Person moving diagonally towards bottom-right (into restricted zone)
            x1 = min(0.20 + (i * 0.0015), 0.70)
            y1 = min(0.30 + (i * 0.0010), 0.55)
            detections.append(
                Detection(
                    detection_id=f"mock_det_{i}_01",
                    class_name="person",
                    confidence=0.94,
                    bbox_normalized=[round(x1, 4), round(y1, 4), round(x1 + 0.12, 4), round(y1 + 0.38, 4)]
                )
            )
            
        elif scenario == "helmet_violation":
            # Approaching motorcycle and rider without helmet
            bx1 = min(0.40 + (i * 0.0005), 0.55)
            by1 = min(0.35 + (i * 0.0012), 0.60)
            detections.append(
                Detection(
                    detection_id=f"mock_bike_{i}",
                    class_name="motorcycle",
                    confidence=0.91,
                    bbox_normalized=[round(bx1, 4), round(by1 + 0.15, 4), round(bx1 + 0.18, 4), round(by1 + 0.40, 4)]
                )
            )
            detections.append(
                Detection(
                    detection_id=f"mock_rider_{i}",
                    class_name="person",
                    confidence=0.88,
                    bbox_normalized=[round(bx1 + 0.02, 4), round(by1, 4), round(bx1 + 0.16, 4), round(by1 + 0.32, 4)]
                )
            )
            # Notice: No 'helmet' detection is emitted -> triggers helmet violation rule!
            
        elif scenario == "helmet_compliant":
            # Approaching motorcycle, rider, AND helmet
            bx1 = min(0.40 + (i * 0.0005), 0.55)
            by1 = min(0.35 + (i * 0.0012), 0.60)
            detections.append(
                Detection(
                    detection_id=f"mock_bike_{i}",
                    class_name="motorcycle",
                    confidence=0.91,
                    bbox_normalized=[round(bx1, 4), round(by1 + 0.15, 4), round(bx1 + 0.18, 4), round(by1 + 0.40, 4)]
                )
            )
            detections.append(
                Detection(
                    detection_id=f"mock_rider_{i}",
                    class_name="person",
                    confidence=0.88,
                    bbox_normalized=[round(bx1 + 0.02, 4), round(by1, 4), round(bx1 + 0.16, 4), round(by1 + 0.32, 4)]
                )
            )
            detections.append(
                Detection(
                    detection_id=f"mock_helmet_{i}",
                    class_name="helmet",
                    confidence=0.85,
                    bbox_normalized=[round(bx1 + 0.04, 4), round(by1, 4), round(bx1 + 0.14, 4), round(by1 + 0.10, 4)]
                )
            )
            
        elif scenario == "phone_usage":
            # Seated person holding a phone
            detections.append(
                Detection(
                    detection_id=f"mock_student_{i}",
                    class_name="person",
                    confidence=0.93,
                    bbox_normalized=[0.45, 0.40, 0.62, 0.85]
                )
            )
            if i >= 30: # Phone appears after 1 second (frame 30)
                detections.append(
                    Detection(
                        detection_id=f"mock_phone_{i}",
                        class_name="phone",
                        confidence=0.82,
                        bbox_normalized=[0.50, 0.55, 0.54, 0.62]
                    )
                )
                
        yield DetectionBatch(
            camera_id=camera_id,
            frame_index=i,
            pts_timestamp_ms=round(pts_ms, 2),
            native_resolution=NativeResolution(width=1920, height=1080),
            detections=detections
        )
```

### 8.3 M1 $\rightarrow$ M2 Contract Invariants
1. **Coordinate Format:** Always `[x1, y1, x2, y2]` top-left and bottom-right corners. Never center-width-height in the adapter output.
2. **Normalized Range:** $0.0 \le x_1 < x_2 \le 1.0$ and $0.0 \le y_1 < y_2 \le 1.0$.
3. **Empty Frame Behavior:** If no objects are detected, `detections` is `[]`. Never `None` or missing.
4. **Timekeeping:** Derived strictly from `(frame_index / native_fps) * 1000`. Never system wall-clock time.

---

## 9. Expected Technical Outputs
- `ai/src/adapter.py` implementing `DetectionAdapter`.
- `ai/src/utils/mock_generator.py` providing synthetic stream generator.
- Precomputed fixture file `ai/data/benchmark/benchmark_detections.json`.
- Integration test verifying clean handoff to M2.

---

## 10. Inputs
- Trained model weights `best.pt`.
- Raw video frames from camera or test video file.

---

## 11. Outputs
- Continuous stream of `DetectionBatch` Pydantic objects.

---

## 12. Files / Modules / Artifacts Expected to be Created
- `ai/src/adapter.py`
- `ai/src/utils/mock_generator.py`
- `ai/data/benchmark/benchmark_detections.json`
- `ai/tests/test_m1_m2_handoff.py`

---

## 13. Interface / Handoff Information
- Formal technical handoff to M2: M2 imports `DetectionAdapter` or `mock_detection_generator` directly.
- M2 does not require PyTorch or Ultralytics knowledge; M2 operates exclusively on the returned `DetectionBatch` objects.

---

## 14. Acceptance Criteria
- [ ] Running `DetectionAdapter.process_frame()` produces valid `DetectionBatch` objects on real video frames.
- [ ] 300 consecutive frames process without memory accumulation or exceptions.
- [ ] M2 executes `mock_detection_generator()` and verifies ByteTrack tracker associates track IDs successfully.
- [ ] Precomputed benchmark JSON is verified to match `MODULE_INTERFACE_CONTRACT.md` schema.

---

## 15. Tests
```bash
# Run M1-M2 handoff integration test
pytest ai/tests/test_m1_m2_handoff.py -v
```

---

## 16. Metrics to Measure
- **Adapter Overhead:** Data marshaling and formatting latency ($< 0.5\text{ms}$ per frame).
- **Coordinate Normalization Accuracy:** 100% of generated bounding boxes satisfy $0.0 \le x_1 < x_2 \le 1.0$.

---

## 17. What Can Be Developed in Parallel
- **M2 (Tracking / Rules):** Plugging `DetectionAdapter` into tracking loop and testing restricted-zone rule.
- **M3 (Frontend):** Connecting WebSocket alerts to dashboard notification badge and audio chime.
- **M4 (Backend Lead):** Wiring video pipeline runner to violation ingestion endpoint.

---

## 18. What This Phase Unblocks
- **Unblocks Milestone 1 (Vertical Slice 1):** Real YOLO detections can now flow directly into ByteTrack and the Restricted-Zone Rule Engine.

---

## 19. Potential Blockers
- **Pydantic Serialization Latency in Tight Loops:**
  - *Mitigation:* `DetectionAdapter` passes Python objects in-memory; JSON serialization is only invoked if writing to network/disk.

---

## 20. Fallback Strategy
- If real-time inference on the development machine is constrained ($< 15\text{ FPS}$), provide precomputed detection JSON files so M2 can run tracking benchmarks at $> 60\text{ FPS}$ without GPU hardware.

---

## 21. Documentation Required
- Update `docs/02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md` with confirmation of adapter implementation and mock usage examples.

---

## 22. Completion / Definition of Done
Phase 07 is complete when M2 successfully executes tracking on frames generated by M1's `DetectionAdapter` and formal handoff sign-off is achieved.
