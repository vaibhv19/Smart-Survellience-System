# Phase 04: Detection Inference Pipeline

**Track:** M1 — AI / Detection
**Depends on:** Phase 01, Phase 03
**Unblocks:** Phase 07 (M2 handoff adapter)

---

## Purpose

Build the production `YOLODetector` class that wraps the deep learning model and outputs clean, contract-compliant detection data. Raw model outputs (letterboxed pixel coordinates, CUDA tensors) must be translated into normalized, validated `DetectionBatch` payloads for M2.

---

## Objectives

1. Implement `YOLODetector` with single-frame and batch inference.
2. Implement letterbox padding preserving aspect ratio without distortion.
3. Convert coordinates back to native resolution and normalize to $[0.0, 1.0]$.
4. Format outputs as `DetectionBatch` / `Detection` Pydantic models (Contract 1).
5. Optional debug visualization overlays.

---

## Cross-Module Dependencies

- **M2:** Strict alignment with expected `DetectionBatch` input structure.
- **M4:** Pydantic schema validation conformance.

---

## Tasks

- [ ] 4.1: Author `ai/src/preprocess.py` — aspect-ratio preserving letterboxing.
- [ ] 4.2: Author `ai/src/postprocess.py` — coordinate unpadding, clipping to $[0.0, 1.0]$, confidence filtering.
- [ ] 4.3: Implement `YOLODetector` in `ai/src/detector.py` with `detect_frame(frame, frame_index, pts_timestamp_ms, camera_id) → DetectionBatch`.
- [ ] 4.4: Error handling for empty frames, corrupt matrices, resolution shifts.
- [ ] 4.5: Debug visualizer in `ai/src/utils/visualizer.py`.
- [ ] 4.6: Unit tests in `ai/tests/test_detector_pipeline.py`.

---

## Key Interface

```python
class YOLODetector:
    def detect_frame(self, frame: np.ndarray, frame_index: int,
                     pts_timestamp_ms: float, camera_id: str) -> DetectionBatch:
        """
        Returns DetectionBatch with:
        - schema_version, camera_id, frame_index, pts_timestamp_ms, native_resolution
        - detections: list of Detection(detection_id, class_name, confidence, bbox_normalized)
        - All coordinates in [0.0, 1.0]
        - Empty DetectionBatch (N=0) when no objects found, never None
        """
```

---

## Files Created

- `ai/src/preprocess.py`
- `ai/src/postprocess.py`
- `ai/src/detector.py`
- `ai/src/utils/visualizer.py`
- `ai/tests/test_detector_pipeline.py`

---

## Acceptance Criteria

- [ ] All output coordinates satisfy $0.0 \le x_1 < x_2 \le 1.0$.
- [ ] Empty frames return empty `DetectionBatch`, not `None`.
- [ ] Letterboxing preserves aspect ratio — no visual distortion.
- [ ] Output matches Contract 1 Pydantic schema exactly.
- [ ] Unit tests pass with ≥95% branch coverage on pre/post processing.

---

## Metrics

- Preprocessing latency: <5ms per frame at $640 \times 640$
- Postprocessing latency: <2ms per frame
- Zero coordinate violations across 1,000-frame benchmark

---

## Done When

`YOLODetector.detect_frame()` runs on benchmark video producing valid `DetectionBatch` objects with all unit tests passing.
