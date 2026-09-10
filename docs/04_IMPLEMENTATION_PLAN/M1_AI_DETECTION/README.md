# M1 — AI / Detection Implementation Track

## Track Lead
**M1 (AI / Detection Engineer)**

## Track Mission & Boundaries
M1 owns the entire perception stage of the surveillance pipeline: from dataset curation and annotation to YOLO model training, evaluation, inference pipeline development, and providing a clean, decoupled detection interface to M2.

M1 does **not** own multi-object tracking, track ID persistence, behavioral rule evaluation, database schemas, backend APIs, or frontend dashboards. M1's responsibility is to provide reliable, normalized bounding box detections with calibrated confidence scores conforming to `MODULE_INTERFACE_CONTRACT.md` Contract 1 (`DetectionBatch`).

## Phase Index & Progression

| Phase # | Phase Document & Title | Objective & Focus | Status |
|---|---|---|---|
| **01** | [Phase 01 — Setup and Reproducibility](./PHASE_01_SETUP_AND_REPRODUCIBILITY.md) | AI development environment, PyTorch CUDA verification, seed locking, and smoke test. | Planned |
| **02** | [Phase 02 — Dataset Preparation](./PHASE_02_DATASET_PREPARATION.md) | Campus video collection, 4-class annotation, leak-free 70/15/15 scene split, and dataset validation. | Planned |
| **03** | [Phase 03 — Baseline YOLO Detector](./PHASE_03_BASELINE_YOLO_DETECTOR.md) | Pretrained YOLOv8 baseline evaluation on campus clips, latency profiling, and failure analysis. | Planned |
| **04** | [Phase 04 — Detection Inference Pipeline](./PHASE_04_DETECTION_INFERENCE_PIPELINE.md) | Modular `YOLODetector` class, letterboxing, normalized coordinates `[0.0, 1.0]`, and Pydantic DTOs. | Planned |
| **05** | [Phase 05 — Custom Model Training](./PHASE_05_CUSTOM_MODEL_TRAINING.md) | Transfer learning, hyperparameter configuration, multi-class fine-tuning, and experiment logging. | Planned |
| **06** | [Phase 06 — Model Evaluation](./PHASE_06_MODEL_EVALUATION.md) | Test split metrics (Precision, Recall, mAP@0.5, mAP@0.5:0.95), confusion matrix, and stress testing. | Planned |
| **07** | [Phase 07 — Detection Output and M2 Handoff](./PHASE_07_DETECTION_OUTPUT_AND_M2_HANDOFF.md) | Production `DetectionAdapter`, `mock_detection_generator()`, and M1 $\rightarrow$ M2 integration handoff. | Planned |
| **08** | [Phase 08 — Model Improvement](./PHASE_08_MODEL_IMPROVEMENT.md) | Hypothesis-driven error analysis, hard negative mining, targeted retraining, and regression testing. | Planned |
| **09** | [Phase 09 — Optimization and Packaging](./PHASE_09_OPTIMIZATION_AND_PACKAGING.md) | Model optimization, ONNX export, CPU frame-skipping policy, and production packaging. | Planned |

---

## Major Handoff Points to M2 (Tracking & Rules)
1. **Mock Detection Generator (Phase 01 / Phase 07):** M1 provides `mock_detection_generator()` and precomputed `benchmark_detections.json` allowing M2 to develop and benchmark ByteTrack immediately without waiting for custom model training.
2. **Baseline Detections (Phase 03):** M1 delivers raw bounding boxes from `campus_benchmark_01.mp4` for early tracking validation.
3. **Production Adapter Interface (Phase 04 / Phase 07):** In-memory `DetectionAdapter.process_frame()` returning validated `DetectionBatch` objects with normalized coordinates $[0.0, 1.0]$ and presentation timestamps (`pts_timestamp_ms`).
4. **Frozen Custom Weights (Phase 05 / Phase 07):** Trained model weights (`best.pt`) and recommended per-class confidence thresholds for Milestone 1 (Restricted Zone Entry) and Milestone 2 (Helmet Detection).

---

## Synchronization with Master Timeline
Refer to [Master Timeline (`00_MASTER_TIMELINE.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/00_MASTER_TIMELINE.md) for global project checkpoints, cross-track dependencies, and demo milestones.
