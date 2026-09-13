# M1 — AI / Detection Implementation Track

## Track Lead
**M1 (AI / Detection Engineer)**

## Mission & Boundaries
M1 owns the entire perception stage: dataset curation, annotation, YOLO training, evaluation, inference pipeline, and the clean detection interface to M2.

M1 does **not** own tracking, track IDs, rule evaluation, database schemas, backend APIs, or frontend dashboards. M1 delivers normalized bounding box detections conforming to Contract 1 (`DetectionBatch`).

## Phase Index

| # | Phase | Focus | Status |
|---|---|---|---|
| 01 | [Setup & Reproducibility](./phase-01-setup-and-reproducibility.md) | PyTorch/CUDA env, seed locking, smoke test | Planned |
| 02 | [Dataset Preparation](./phase-02-dataset-preparation.md) | Campus video, 5 classes, leak-free 70/15/15 split, validation | Planned |
| 03 | [Baseline YOLO Detector](./phase-03-baseline-yolo-detector.md) | Pretrained YOLOv8 evaluation, latency profiling, failure analysis | Planned |
| 04 | [Detection Inference Pipeline](./phase-04-detection-inference-pipeline.md) | `YOLODetector` class, letterboxing, normalized coords, Pydantic DTOs | Planned |
| 05 | [Custom Model Training](./phase-05-custom-model-training.md) | Transfer learning, hyperparameter tuning, multi-class fine-tuning | Planned |
| 06 | [Model Evaluation](./phase-06-model-evaluation.md) | Test metrics (mAP@0.5, mAP@0.5:0.95), confusion matrix, stress tests | Planned |
| 07 | [Detection Output & M2 Handoff](./phase-07-detection-output-and-m2-handoff.md) | `DetectionAdapter`, `mock_detection_generator()`, M1→M2 integration | Planned |
| 08 | [Model Improvement](./phase-08-model-improvement.md) | Error analysis, hard negative mining, targeted retraining | Planned |
| 09 | [Optimization & Packaging](./phase-09-optimization-and-packaging.md) | ONNX export, FP16 inference, production packaging | Planned |

---

## Key Handoff Points to M2

1. **Mock Generator (Phase 01/07):** `mock_detection_generator()` + `benchmark_detections.json` — M2 can develop ByteTrack immediately.
2. **Baseline Detections (Phase 03):** Raw boxes from `campus_benchmark_01.mp4` for early tracking validation.
3. **Production Adapter (Phase 04/07):** `DetectionAdapter.process_frame()` → `DetectionBatch` with normalized coords $[0.0, 1.0]$ and `pts_timestamp_ms`.
4. **Custom Weights (Phase 05/07):** `best.pt` + per-class confidence thresholds for the 4 core violations.

---

## Synchronization
See [Master Timeline](../00-master-timeline.md) for global checkpoints and cross-track dependencies.
