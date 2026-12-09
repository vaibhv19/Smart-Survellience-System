# Phase 07: Detection Output & M2 Handoff

**Track:** M1 — AI / Detection
**Depends on:** Phase 04 (`YOLODetector`), Phase 05/06 (validated `best.pt`)
**Unblocks:** M2 integration, Milestone 1 vertical slice

---

## Purpose

Establish the formal, frozen interface between M1's detector and M2's tracker. M2 must be completely isolated from deep learning internals (PyTorch tensors, CUDA buffers). This phase provides a clean `DetectionAdapter` and mock utilities conforming exactly to Contract 1.

---

## Objectives

1. Implement `DetectionAdapter` wrapping `YOLODetector` → standardized `DetectionBatch`.
2. Enforce normalized coords $[0.0, 1.0]$, monotonic frame indexing, PTS calculation.
3. Handle edge cases: zero detections, missing camera IDs, unapproved class suppression.
4. Implement `mock_detection_generator()` for M2 standalone testing.
5. Integration dry-run: M2's ByteTrack ingests 300 consecutive frames with zero exceptions.

---

## Tasks

- [ ] 7.1: Author `ai/src/adapter.py` — production `DetectionAdapter`.
- [ ] 7.2: Implement PTS formula: $\text{pts\_timestamp\_ms} = (\text{frame\_index} / \text{fps}) \times 1000$.
- [ ] 7.3: Implement `mock_detection_generator()` in `ai/src/utils/mock_generator.py`.
- [ ] 7.4: Export 300 frames of real detections as `benchmark_detections.json`.
- [ ] 7.5: Author `tests/integration/test_m1_m2_handoff.py`.
- [ ] 7.6: Formal M1→M2 handoff review session.

---

## Key Interface

```python
class DetectionAdapter:
    def __init__(self, detector: YOLODetector, camera_id: str):
        self.detector = detector
        self.camera_id = camera_id

    def process_frame(self, frame: np.ndarray, frame_index: int,
                      pts_timestamp_ms: float) -> DetectionBatch:
        """Contract 1 compliant output. No PyTorch tensors cross this boundary."""

def mock_detection_generator(num_frames=300, camera_id="MOCK_CAM"):
    """Yields realistic synthetic DetectionBatch objects for M2 development."""
```

**Purity guarantee:** All outputs are NumPy arrays and Pydantic primitives. No CUDA buffers, no Ultralytics model internals.

**Empty frames:** Return `DetectionBatch` with `N=0`, never `None`.

---

## Files Created

- `ai/src/adapter.py`
- `ai/src/utils/mock_generator.py`
- `ai/experiments/benchmark_detections.json`
- `ai/tests/integration/test_m1_m2_handoff.py`

---

## Acceptance Criteria

- [ ] `DetectionAdapter` output passes Contract 1 Pydantic validation on every frame.
- [ ] `mock_detection_generator()` produces 300 frames of valid data.
- [ ] M2 ByteTrack ingests 300 frames with zero exceptions.
- [ ] No PyTorch tensors or CUDA objects in output.
- [ ] Benchmark JSON exported and committed.

---

## Done When

M2 engineer confirms successful 300-frame ingestion; formal handoff review completed and documented.
