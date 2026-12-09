# M1 — AI / Detection Engineer: Scope

> [!NOTE]
> Solo demo build, see [DEMO_SCOPE.md](../DEMO_SCOPE.md). Sections below describe the full-scope design; deferred items are marked [DEFERRED].

**Role:** Module 1 Engineer (AI / Detection)
**Parent:** [module-interface-contract.md](../02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md), [dataset-and-data-plan.md](../02_TECHNICAL_SPECIFICATIONS/dataset-and-data-plan.md), [team-responsibility.md](team-responsibility.md)

---

## 1. Objective

Build, fine-tune, evaluate, and package a high-precision, low-latency YOLO object detection subsystem. M1 delivers the perceptual foundation, transforming raw campus video frames into clean, standardized detection streams.

---

## 2. Ownership

M1 owns end-to-end:
- Dataset acquisition, campus video collection, curation, cleaning, and augmentation.
- Ground-truth annotation quality and format compliance (YOLO darknet format).
- YOLO model selection, transfer learning, fine-tuning, and weight exports.
- Quantitative evaluation metrics (mAP@50, mAP@50-95, precision, recall, confusion matrices).
- Model inference execution, frame preprocessing, and bounding box normalization.
- The `DetectionBatch` interface adapter and mock detection generator.

---

## 3. Core Responsibilities

### 3.1 Dataset Preparation `[DEFERRED]`
- Design ethical data collection across campus corridors, exam halls, gates, and labs.
- Curate public datasets (COCO subsets, Open Images, Roboflow) to augment custom footage.
- Maintain splits (70% train / 15% val / 15% test) partitioned by video session to prevent frame leakage.
- Run automated quality scans: remove duplicates, corrupt files, invalid coordinates.

### 3.2 Annotation & Classes `[DEFERRED for custom classes]`
Demo uses pretrained COCO YOLOv8 (`person`, `motorcycle`, and `car`/`bus`/`truck` mapped to `vehicle`). Custom annotation classes:
1. `person` — standing, seated, walking, riding
2. `helmet` `[DEFERRED / OPTIONAL]` — protective motorcycle helmets on head
3. `motorcycle` — two-wheeled motorized vehicles
4. `vehicle` — cars, vans in parking/emergency zones
5. `smoking_cue` / `cigarette` `[DEFERRED]` — handheld cigarette, vape, or localized smoke cues

All annotations in normalized YOLO format: `[class_id, x_center, y_center, width, height]`.

### 3.3 Training & Optimization `[DEFERRED]`
- Fine-tune YOLO (baseline: YOLOv8s / YOLOv11s) on target hardware.
- Augmentations: horizontal flips, HSV jitter, mosaic augmentation.
- Benchmark latency; apply FP16 for ≥15 FPS on GPU.

### 3.4 Inference Adapter
- Runtime wrapper: `detect_frame(frame) → DetectionBatch` (Pydantic).
- All coordinates normalized to [0.0, 1.0].

---

## 4. Inputs & Outputs

```
┌─────────────────────────────────────────────────────────────┐
│                       INPUTS TO M1                          │
├─────────────────────────────────────────────────────────────┤
│ 1. Raw recorded campus video files (.mp4, .avi)             │
│ 2. Public bounding-box datasets (COCO, Roboflow, Kaggle)    │
│ 3. Pre-trained YOLO model backbone weights                  │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
                   [ Module 1: AI Detection ]
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                      OUTPUTS FROM M1                        │
├─────────────────────────────────────────────────────────────┤
│ 1. Trained model weights (best.pt)                          │
│ 2. Quantitative evaluation report (model_metadata.json)     │
│ 3. Runtime DetectionBatch stream (Contract 1)               │
│ 4. Mock detection generator (mock_detection_generator)      │
└─────────────────────────────────────────────────────────────┘
```

---

## 5. Boundaries

### Detection ≠ Violation Decision
> [!IMPORTANT]
> M1 detects **objects & visual cues** (`person`, `helmet`, `motorcycle`, `vehicle`, `smoking_cue`). M1 does **NOT** interpret behavior or decide whether a rule has been violated.
> Example: M1 outputs `"detected smoking_cue at [0.38, 0.31, 0.44, 0.35] with confidence 0.78"`. Whether this is a smoking violation (was it held for 3 seconds?) is M2's job.

### Does NOT Own
- Multi-object tracking, Kalman filters, track IDs (M2)
- Point-in-polygon tests, parking dwell analysis, zone evaluation (M2)
- Database schemas, SQL, H.264 clip transcoding (M4)
- Web UI dashboards, video players, review interfaces (M3)
- Human guilt determination or automated penalties

---

## 6. Technologies

- **Core:** Python 3.10+, PyTorch, Ultralytics YOLO (YOLOv8/YOLOv11)
- **Vision:** OpenCV, NumPy, Albumentations
- **Annotation:** CVAT / Roboflow / LabelImg
- **Hardware:** CUDA, cuDNN (with CPU fallback)

---

## 7. Interfaces

### With M2 (Tracking / Rules)
- **Contract 1:** `DetectionBatch` with `camera_id`, `frame_index`, `pts_timestamp_ms`, and detections.
- **Mock:** `mock_detection_generator()` so M2 can start from Day 1.

### With M4 (Backend — Vaibhav)
- **Weights:** `models/checkpoints/best.pt` + `model_metadata.json`.
- **Pipeline:** `detect_frame(frame, frame_index, pts_timestamp_ms)` called by M4's `pipeline_runner.py`.

---

## 8. Testing

- **Unit Tests:** Frame letterboxing, color conversion, coordinate normalization (assert $0.0 \le x_1 < x_2 \le 1.0$).
- **Benchmarks:** Sustained inference FPS at $640 \times 640$ on team hardware.
- **Generalization:** Validate on campus footage from an unseen building to ensure no overfitting.

---

## 9. Documentation Ownership

M1 authors and maintains:
- [dataset-and-data-plan.md](../02_TECHNICAL_SPECIFICATIONS/dataset-and-data-plan.md)
- Training logs, loss curves, PR graphs, confusion matrices for the project report.
- Dataset formatting and model download runbooks.

---

## 10. Success Criteria

1. Pretrained COCO YOLOv8 detector reliably emits `person`, `motorcycle`, and `vehicle` detections on recorded `.mp4` demo footage (`smoking_cue` `[DEFERRED]`, `helmet` `[DEFERRED / OPTIONAL]`).
2. Fine-tuned model achieves **≥70% mAP@50** across test sets `[DEFERRED]`.
3. Inference wrapper runs crash-free end-to-end on local demo video inputs.
4. Output strictly conforms to Contract 1 schema with zero coordinate violations (`[0.0, 1.0]`).
5. Comprehensive `model_metadata.json` delivered with precision, recall, and limitations `[DEFERRED]`.

---

## 11. Risks

| Risk | Cause | Mitigation |
|---|---|---|
| Low recall on smoking cues | Small objects (<25px) at steep angles | SAHI tiling or higher resolution ($1280$px); lower confidence to 0.35 + M2 temporal filtering |
| Helmet false positives | Turbans, hoodies misclassified | Expand negative training samples with varied headgear |
| FPS bottleneck | Heavy model on low-spec GPU | Switch to yolov8s/yolov8n; enable FP16 half-precision |
