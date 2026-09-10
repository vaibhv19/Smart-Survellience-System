# M1 — AI / Detection Engineer: Responsibility & Scope Specification

**Project Title:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Document ID:** `M1_AI_DETECTION.md`  
**Status:** Authoritative Work Specification  
**Version:** 1.0.0  
**Designated Role:** Module 1 Engineer (AI / Detection)  
**Parent Context References:** [Project Context (`PROJECT_CONTEXT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/PROJECT_CONTEXT.md), [Product Requirements Document (`PRD.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/01_PROJECT_PLANNING/PRD.md), [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md), [Dataset & Data Plan (`DATASET_AND_DATA_PLAN.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/DATASET_AND_DATA_PLAN.md), [Team Responsibilities (`TEAM_RESPONSIBILITY.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/03_WORK_SPLIT/TEAM_RESPONSIBILITY.md)  

---

## 1. Role Objective

The primary objective of the **AI / Detection Engineer (M1)** is to build, fine-tune, evaluate, and package a high-precision, low-latency deep learning object detection subsystem. M1 delivers the perceptual foundation of the surveillance system, transforming raw educational campus video frames into clean, standardized streams of object detections.

---

## 2. Primary Ownership

M1 holds complete, end-to-end technical ownership over:
- Dataset acquisition, campus video collection, curation, cleaning, and augmentation.
- Ground-truth annotation quality and format compliance (YOLO darknet format).
- YOLO object detection model selection, transfer learning, fine-tuning, and weight exports.
- Quantitative evaluation metrics (mAP@50, mAP@50-95, precision, recall, confusion matrices).
- Model inference execution, frame letterbox preprocessing, and bounding-box normalization.
- The `DetectionBatch` interface adapter and the mock detection generator for downstream teams.

---

## 3. Core Technical Responsibilities

### 3.1 Dataset Preparation & Data Strategy
- Design and execute ethical data collection protocols across campus corridors, exam halls, entry gates, and laboratories.
- Curate public surveillance datasets (COCO subsets, Open Images, Roboflow Universe) to augment custom campus footage.
- Maintain dataset splits (70% train, 15% validation, 15% test) partitioned by video session to prevent contiguous temporal frame leakage.
- Execute automated quality assurance scripts: removing duplicate images, corrupt files, and invalid coordinates.

### 3.2 Annotation & Class Standardization
- Annotate and verify tight bounding boxes for the **four mandatory baseline classes**:
  1. `person` (students, faculty, visitors across standing, seated, walking, and riding poses)
  2. `phone` (handheld mobile smartphones in hand, at ear, or on desks)
  3. `helmet` (protective safety motorcycle helmets worn on the head)
  4. `motorcycle` (two-wheeled motorized vehicles on campus roads/gates)
- Enforce that annotations strictly adhere to normalized YOLO format: `[class_id, x_center, y_center, width, height]`.

### 3.3 YOLO Training & Optimization
- Fine-tune YOLO models (baseline: Ultralytics YOLOv8s / YOLOv11s) on target hardware.
- Implement training augmentations (random horizontal flips, HSV color jitter, mosaic augmentation) to ensure robustness against campus lighting variations and camera angles.
- Benchmark inference latency and apply FP16 half-precision optimization to achieve target frame rates ($\ge 15\text{ FPS}$ on GPU).

### 3.4 Inference Adapter & Interface Packaging
- Build the runtime inference wrapper that accepts decoded video frames and outputs validated `DetectionBatch` Pydantic objects.
- Ensure all coordinates emitted to downstream consumers are strictly normalized floats between `0.0` and `1.0`.

---

## 4. Inputs & Outputs

```
┌─────────────────────────────────────────────────────────────┐
│                       INPUTS TO M1                          │
├─────────────────────────────────────────────────────────────┤
│ 1. Raw recorded campus video files (.mp4, .avi)             │
│ 2. Public bounding-box datasets (COCO, Roboflow)            │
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

## 5. Module Boundaries & Non-Responsibilities

### 5.1 The Explicit Boundary: Object Detection vs. Rule Interpretation
> [!IMPORTANT]
> **Detection is NOT Violation Decision:** M1 detects *objects* (`person`, `phone`, `helmet`, `motorcycle`); M1 does **NOT** interpret behavior or decide whether a campus rule has been violated.
> - Example: M1 outputs `"detected phone at [0.38, 0.31, 0.44, 0.35] with confidence 0.78"`. M1 does **not** evaluate whether this constitutes unauthorized exam cheating or whether the student has held it for 2 seconds. That contextual, temporal reasoning belongs strictly to M2.

### 5.2 Explicit Non-Responsibilities
- M1 does **NOT** implement multi-object tracking, Kalman filters, or assign persistent `track_id` values (owned by M2).
- M1 does **NOT** perform geometric point-in-polygon tests, virtual tripwire crossing, or crowd density counting (owned by M2).
- M1 does **NOT** write database schemas, maintain SQL databases, or transcode H.264 video clips (owned by M4 — Vaibhav).
- M1 does **NOT** build web UI dashboards, video player components, or review interfaces (owned by M3).
- M1 does **NOT** determine human guilt or enforce automated disciplinary actions.

---

## 6. Technologies & Tools

- **Core Frameworks:** Python 3.10+, PyTorch, Ultralytics YOLO (YOLOv8/YOLOv11).
- **Vision & Image Processing:** OpenCV (`cv2`), NumPy, Albumentations.
- **Data & Annotation Tooling:** CVAT / Roboflow / LabelImg.
- **Hardware Acceleration:** CUDA, cuDNN (with CPU fallback mode for local testing).

---

## 7. Interfaces With Other Team Members

### 7.1 Interface with M2 (Tracking / Behavior / Rule Engine)
- **Primary Contract:** **Contract 1 (Detection Output Contract)** from [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md).
- **Handoff Format:** `DetectionBatch` containing:
  - `camera_id`: string
  - `frame_index`: integer
  - `pts_timestamp_ms`: float
  - `detections`: list of `{class_name, confidence, bbox_normalized: [x1, y1, x2, y2]}`
- **Mock Support:** M1 provides `mock_detection_generator()` so that M2 can develop tracking, spatial logic, and rule algorithms immediately on Day 1 without waiting for model training.

### 7.2 Interface with M4 (Integration / Backend / System Engineer — Vaibhav)
- **Model Publishing:** M1 exports trained weights (`models/checkpoints/best.pt`) and accompanying metadata (`model_metadata.json`) containing class confidence thresholds and mAP scores.
- **Pipeline Integration:** M1 provides the clean inference function `detect_frame(frame, frame_idx, pts_ms)` invoked by M4's master pipeline runner (`pipeline_runner.py`).

---

## 8. Testing & Validation Responsibility

- **Unit Testing:** Write unit tests for frame letterboxing, color space conversions, and coordinate normalization (asserting $0.0 \le x_1 < x_2 \le 1.0$ and $0.0 \le y_1 < y_2 \le 1.0$).
- **Benchmarking Tests:** Automated scripts measuring sustained inference FPS across varying input resolutions ($640 \times 640$ baseline) on team hardware.
- **Unseen Generalization Testing:** Validate model checkpoints on test video clips captured in a campus wing not exposed during training to ensure the model does not overfit to specific wall or floor colors.

---

## 9. Documentation Responsibility

M1 is solely responsible for authoring and maintaining:
- [Dataset & Data Plan (`DATASET_AND_DATA_PLAN.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/DATASET_AND_DATA_PLAN.md).
- Detailed training logs, loss curves, precision-recall graphs, and confusion matrices for the academic major project report.
- Setup and runbook guides for dataset formatting and model weight downloading.

---

## 10. Success Criteria (Definition of Done for M1)

The M1 module is considered successful when:
1. The detector reliably identifies all 4 baseline classes (`person`, `phone`, `helmet`, `motorcycle`) in representative campus footage.
2. The fine-tuned model achieves a quantitative benchmark of **$\ge 70\%$ mAP@50** across test sets.
3. The inference wrapper runs at **$\ge 15\text{ FPS}$** on target GPU hardware with zero memory leaks.
4. Output detections strictly adhere to Contract 1 schema with zero coordinate format violations.
5. A comprehensive evaluation report (`model_metadata.json`) is delivered documenting precision, recall, and operational limitations.

---

## 11. Risks & Failure Modes

| Potential Failure Mode | Root Cause | Mitigation Strategy |
|---|---|---|
| **Low Recall on Phones** | Mobile phones are physically small ($<25\text{px}$) in high-angle surveillance cameras. | Squeeze input tiles via slicing (SAHI) or fine-tune with higher resolution ($1280\text{px}$); lower phone confidence threshold to $0.35$ while relying on M2's temporal persistence to filter noise. |
| **False Positives on Helmets** | Turbans, hoodies, and bulky hairstyles mistaken for helmets. | Expand negative training samples in dataset featuring students wearing varied headgear without helmets. |
| **Inference Frame-Rate Bottleneck** | Heavy model variant running on low-spec student laptop GPU. | Switch from `yolov8m` to `yolov8s` or `yolov8n`; enable FP16 half-precision inference. |
