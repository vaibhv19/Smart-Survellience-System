# AI Dataset & Data Engineering Specification

**Project:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions
**Owner:** Module 1 (AI / Detection Engineer)
**Parent:** [module-interface-contract.md](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md)

---

## 1. Scope

This document defines the dataset strategy for training, fine-tuning, and evaluating the YOLO detection model. The detector must provide reliable bounding boxes for the 4 core violations: **Smoking**, **Helmet Violation**, **Restricted-Area Entry**, and **No-Parking**.

---

## 2. Target Object Classes

### 2.1 Core Classes (Baseline)

| Class ID | Label | What It Looks Like | Campus Context |
|---|---|---|---|
| `0` | `person` | Standing, walking, running, seated, or riding people | Corridors, labs, server rooms, gates, roads |
| `1` | `helmet` | Standard motorcycle safety helmets worn on head | Entrance gates, parking lots, roads |
| `2` | `motorcycle` | Two-wheeled motorized vehicles (motorcycles, scooters) | Roadways, parking areas, gates |
| `3` | `vehicle` | Cars, vans, maintenance carts | Fire lanes, driveways, no-parking zones |
| `4` | `smoking_cue` | Handheld cigarettes, vapes, or localized smoke cues | Corridors, restroom exteriors, pavilions |

### 2.2 Future / Optional Classes
> [!NOTE]
> Additional classes (e.g., `backpack`, `lab_coat`, `face_mask`, `phone`) are **post-baseline optional**. They are excluded from core training to maximize precision on the 4 safety violations.

---

## 3. Data Sourcing Strategy

Hybrid approach combining public datasets with custom campus footage:

```
┌────────────────────────────────────────────────────────────────────────┐
│                        HYBRID DATASET PIPELINE                         │
├───────────────────────────────────┬────────────────────────────────────┤
│         PUBLIC DATASETS           │        CUSTOM CAMPUS DATA          │
│  - MS COCO (person, bike, car)    │  - Corridor restricted area clips  │
│  - Roboflow / Open Images (helmet)│  - Simulated smoking visual cues   │
│  - Smoking & Cigarette Datasets   │  - Gate motorcycle helmet footage  │
│  - Hard Hat / Helmet Open Sets    │  - Driveway no-parking recordings  │
└─────────────────┬─────────────────┴──────────────────┬─────────────────┘
                  │                                    │
                  └───────────────► ◄──────────────────┘
                                    │
                                    ▼
                     Standardized YOLO Training Set
```

### 3.1 Public Pre-Trained Datasets
- **MS COCO:** Pretrained weights already recognize `person`, `motorcycle`, and `car`/`vehicle` with high accuracy.
- **Roboflow / Open Images / Kaggle:** Sourced for `helmet` and `smoking`/`cigarette` bounding box datasets to jumpstart fine-tuning.

### 3.2 Custom Campus Data
Public datasets have close-up, photographer-centric images. Surveillance cameras have steep top-down angles, distant subjects, and motion blur. Custom footage covers four scenarios:
1. **Restricted Facilities:** Server room/lab entryways (`person` in restricted polygons)
2. **Campus Gates & Roadways:** Elevated cameras capturing motorcycle riders with/without helmets
3. **Non-Smoking Zones:** Static cameras with simulated smoking in corridors/pavilions
4. **Driveways & Fire Lanes:** Fixed views of no-parking zones with stationary vehicles

---

## 4. Annotation Standards

### 4.1 Bounding Box Format (YOLO Normalized)
One `.txt` file per image (same base name). Each line:
$$\langle\text{class\_id}\rangle \quad \langle x_{\text{center}}\rangle \quad \langle y_{\text{center}}\rangle \quad \langle\text{width}\rangle \quad \langle\text{height}\rangle$$
All coordinates are normalized floats within `[0.0, 1.0]`.

### 4.2 Annotation Guidelines
- **Person:** Full-body box (crown to soles). Partially occluded → annotate visible portion.
- **Helmet:** Full protective helmet on head. Loose helmets (in hand, on handlebars) are excluded.
- **Motorcycle:** Full vehicle frame and wheels.
- **Vehicle:** Full automobile/van frame.
- **Smoking Cue:** Tight box around cigarette, vape, or clear smoke plume near hand/mouth.

---

## 5. Dataset Distribution

### 5.1 Train / Validation / Test Split
Split chronologically by video session (not random frame shuffle) to prevent frame leakage:
- **Training:** 70% — model parameter optimization
- **Validation:** 15% — hyperparameter tuning, early stopping, anchor verification
- **Test:** 15% — unseen benchmark evaluation for final mAP scoring

### 5.2 Environmental Diversity

| Factor | Required Variations |
|---|---|
| **Lighting** | Morning sun, overcast, fluorescent corridors, evening dusk |
| **Camera Angles** | High corner ($30°$–$45°$), top-down ($60°$–$90°$), eye-level ($0°$–$15°$) |
| **Subject Distance** | Close (<3m), Mid (3–10m), Far (>10m) |
| **Occlusion** | Behind vehicles, pillars, glass doors, passing pedestrians |
| **Entity Density** | Low (1–2), Medium (3–5), High traffic |

### 5.3 Unseen-Scene Testing
The test set includes at least **two video sequences from a building never seen during training** — this verifies the detector doesn't overfit to specific wall colors, floors, or backgrounds.

---

## 6. Augmentation & Quality Control

### 6.1 Training Augmentations
Applied dynamically during YOLO training:
- **Random Horizontal Flip:** $p = 0.5$ (direction invariance)
- **HSV Color Jitter:** Hue ±0.015, Saturation ±0.7, Value ±0.4 (lighting/clothing robustness)
- **Scale Jitter & Translation:** ±10% bounding box scaling and translation
- **Mosaic (4-image blending):** Applied during initial epochs for small-object improvement; disabled in final 10 epochs to stabilize box coordinates

### 6.2 Quality Assurance
Automated scripts run before training:
- Assert all box coordinates satisfy $0.0 \le x, y, w, h \le 1.0$
- Remove zero-byte corrupt images
- Flag empty annotation files
- Compute class distribution histograms to detect imbalances

---

## 7. Privacy & Ethics

1. **Facial Privacy:** Raw footage used strictly for academic research within institutional boundaries.
2. **No Biometric Extraction:** No facial landmarking, iris scanning, or student identity indexing.
3. **Controlled Access:** Training datasets stored on secure local drives, not uploaded to public repos.
4. **Data Retention:** Raw clips archived or deleted after project completion and academic defense.

---

## 8. Dataset Directory Structure

```
data/
├── raw/                              # Unedited source videos
│   ├── corridors/
│   ├── classrooms/
│   └── gates/
│
├── annotations/                      # Annotation project files (CVAT / LabelImg)
│   └── export_yolo_v1/
│
├── processed/                        # Validated YOLO split directory
│   ├── data.yaml                     # Class definitions and split paths
│   ├── train/
│   │   ├── images/                   # e.g., frame_001.jpg
│   │   └── labels/                   # e.g., frame_001.txt
│   ├── val/
│   │   ├── images/
│   │   └── labels/
│   └── test/
│       ├── images/
│       └── labels/
│
└── benchmark_videos/                 # Standard test clips for E2E integration
    ├── test_corridor_restricted.mp4
    ├── test_smoking_area.mp4
    ├── test_gate_helmet.mp4
    └── test_noparking_zone.mp4
```

### `data.yaml` Format
```yaml
path: ../data/processed
train: train/images
val: val/images
test: test/images

nc: 5
names: ['person', 'helmet', 'motorcycle', 'vehicle', 'smoking_cue']
```

---

## 9. Model Version Reporting (M1 → M2/M4)

M1 publishes a `model_metadata.json` alongside exported weights in `models/checkpoints/`:

```json
{
  "model_version": "v1.2.0-yolov8s-campus",
  "base_architecture": "YOLOv8s",
  "training_date": "2026-09-10",
  "weights_file": "models/checkpoints/best_v1.2.0.pt",
  "input_resolution": [640, 640],
  "metrics": {
    "mAP50_all": 0.764,
    "mAP50_95_all": 0.518,
    "class_metrics": {
      "person": {"precision": 0.88, "recall": 0.85, "mAP50": 0.89},
      "helmet": {"precision": 0.79, "recall": 0.74, "mAP50": 0.78},
      "motorcycle": {"precision": 0.84, "recall": 0.81, "mAP50": 0.84},
      "vehicle": {"precision": 0.86, "recall": 0.83, "mAP50": 0.85},
      "smoking_cue": {"precision": 0.71, "recall": 0.64, "mAP50": 0.67}
    }
  },
  "benchmarks": {
    "target_device": "NVIDIA RTX 3050 Laptop GPU",
    "inference_fps_fp16": 32.5,
    "inference_fps_cpu": 8.2
  },
  "recommended_confidence_thresholds": {
    "person": 0.50,
    "helmet": 0.45,
    "motorcycle": 0.50,
    "vehicle": 0.50,
    "smoking_cue": 0.35
  }
}
```

---

## 10. Open Decisions

1. **[TBD] Custom Video Hours:** Recommended 30–45 minutes total across all 4 scenarios.
2. **[Configurable] Smoking Cue Confidence Floor:** Configurable between 0.30–0.45, combined with temporal persistence to balance recall vs. false alarms.
3. **[Recommended] Fine-Tuning Epochs:** 50–100 epochs with early stopping patience = 15.
