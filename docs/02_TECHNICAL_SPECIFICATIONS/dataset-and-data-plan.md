# AI Dataset & Data Engineering Specification

**Project Title:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Document ID:** `DATASET_AND_DATA_PLAN.md`  
**Status:** Authoritative Technical Specification  
**Version:** 1.0.0  
**Primary Subsystem Owner:** Module 1 (AI / Detection Engineer)  
**Parent Context References:** [Project Context (`PROJECT_CONTEXT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/PROJECT_CONTEXT.md), [Product Requirements Document (`PRD.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/01_PROJECT_PLANNING/PRD.md), [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md)  

---

## 1. Scope & Objective

This document defines the comprehensive data engineering and machine learning dataset strategy for training, fine-tuning, and evaluating the deep learning object detection model. The detection subsystem must provide reliable bounding boxes for four initial institutional classes under realistic campus surveillance conditions.

---

## 2. Target Object Classes

### 2.1 Core Mandatory Classes (Baseline Scope)
The detector strictly recognizes four primary target classes mapped to canonical integer class IDs:

| Class ID | Canonical Label | Real-World Visual Manifestation | Target Campus Context |
|---|---|---|---|
| `0` | `person` | Standing, walking, running, seated, or riding students and staff. | Corridors, classrooms, server rooms, entry gates, roads. |
| `1` | `phone` | Handheld mobile smartphones, held to ear, held in palm, or resting on desks. | Examination rooms, silent study halls, laboratory benches. |
| `2` | `helmet` | Standard protective safety motorcycle helmets worn on the head. | Campus entrance gates, parking lots, vehicular pathways. |
| `3` | `motorcycle` | Two-wheeled motorized vehicles (motorcycles, scooters, mopeds). | Campus roadways, parking areas, perimeter gates. |

### 2.2 Future / Optional Expansion Classes
> [!NOTE]
> Additional classes (e.g., `backpack`, `laboratory_coat`, `face_mask`) are classified as **[To be decided / Post-Baseline Expansion]**. They are explicitly omitted from the baseline training run to prevent class dilution and annotation overhead.

---

## 3. Data Sourcing Strategy: Public vs. Custom Data

To balance academic resource constraints with realistic campus generalization, a hybrid data sourcing strategy is employed:

```
┌────────────────────────────────────────────────────────────────────────┐
│                        HYBRID DATASET PIPELINE                         │
├───────────────────────────────────┬────────────────────────────────────┤
│         PUBLIC DATASETS           │        CUSTOM CAMPUS DATA          │
│  - MS COCO Subset (person, bike)  │  - High-angle corridor footage     │
│  - Roboflow / Open Images (helmet)│  - Exam hall mock phone usage      │
│  - Hard Hat / Helmet Open Datasets│  - Campus entrance bike recordings │
└─────────────────┬─────────────────┴──────────────────┬─────────────────┘
                  │                                    │
                  └───────────────► ◄──────────────────┘
                                    │
                                    ▼
                     Standardized YOLO Training Set
```

### 3.1 Public Pre-Trained Datasets
- **MS COCO (Common Objects in Context):** Pre-trained backbone weights already recognize `person` and `motorcycle` with high accuracy.
- **Open Images / Roboflow Universe:** Sourced for high-quality open-license bounding boxes of `phone` and motorcycle `helmet` to jumpstart fine-tuning.

### 3.2 Custom Educational Environment Data Collection
Public datasets feature primarily close-up, photographer-centric images. Surveillance cameras have steep top-down angles, distant subjects, and motion blur. Therefore, custom video footage will be collected across four campus archetypes:
1. **Academic Corridors & Stairwells:** Static cameras capturing walking, high-density passing, and simulated running.
2. **Examination / Lecture Halls:** Static elevated shots capturing seated students holding and using smartphones.
3. **Campus Main Gate & Roadways:** Elevated cameras monitoring vehicular entry, capturing motorcycle riders with and without helmets.
4. **Restricted Facility Thresholds:** Entryways to computer server rooms and chemical laboratories.

---

## 4. Annotation Standards & Format

### 4.1 Bounding Box Format (YOLO Normalized)
All annotations follow the standard YOLO darknet format: one `.txt` annotation file per image with identical base name. Each line contains:
$$\langle\text{class\_id}\rangle \quad \langle x_{\text{center}}\rangle \quad \langle y_{\text{center}}\rangle \quad \langle\text{width}\rangle \quad \langle\text{height}\rangle$$
Where all coordinates are normalized floats within `[0.0, 1.0]`.

### 4.2 Annotation Tightness Guidelines
- **Person:** Full-body bounding box extending from the crown of the head to the soles of the shoes. If partially occluded, annotate the visible portion.
- **Phone:** Tight bounding box enclosing the device screen and casing, including when partially occluded by grasping fingers.
- **Helmet:** Enclosing the full protective helmet worn on the head. Loose helmets carried in hand or hung on handlebars are marked as `helmet_carried` **[Recommended: Ignore or classify as negative to avoid false positives for rider protection]**.
- **Motorcycle:** Bounding box enclosing the entire vehicle frame and wheels.

---

## 5. Dataset Distribution & Environmental Diversity

### 5.1 Train / Validation / Test Split
The consolidated dataset is split chronologically by video session (not random frame shuffling) to prevent contiguous frame leakage:
- **Training Set (70%):** Model parameter optimization.
- **Validation Set (15%):** Hyperparameter tuning, early stopping, and anchor box verification.
- **Test Set (15%):** Unseen benchmark evaluation for final mAP scoring.

### 5.2 Environmental & Physical Diversity Matrix

| Diversity Factor | Variation Parameters Required in Dataset |
|---|---|
| **Lighting Variation** | Direct morning/noon sunlight, overcast conditions, artificial fluorescent corridor lighting, and low-light evening dusk. |
| **Camera Elevation & Angles** | High corner mount ($30^\circ\text{–}45^\circ$ downward tilt), top-down ceiling mount ($60^\circ\text{–}90^\circ$), and eye-level gate angles ($0^\circ\text{–}15^\circ$). |
| **Subject Distance** | Close-range ($<3\text{m}$), Mid-range ($3\text{m}\text{–}10\text{m}$), and Far-range ($>10\text{m}$). |
| **Occlusion Scenarios** | Partial occlusions behind classroom desks, pillars, glass doors, and passing pedestrians. |
| **Crowd Density** | Low density (1–2 persons), Medium density (3–5 persons), High density (6+ clustered persons). |

### 5.3 Unseen-Scene Generalization Testing
To guarantee academic validity, the test set includes at least **two recorded video sequences captured in an educational building never seen during training**. This verifies that the detector does not overfit to specific wall colors, floor patterns, or architectural backgrounds.

---

## 6. Data Augmentation & Quality Control

### 6.1 Training Augmentation Pipeline
Applied dynamically during YOLO training via PyTorch/Ultralytics transforms:
- **Random Horizontal Flip:** $p = 0.5$ (invariance to left/right movement direction).
- **HSV Color Jitter:** Hue $\pm 0.015$, Saturation $\pm 0.7$, Value $\pm 0.4$ (robustness to lighting and skin/clothing tones).
- **Scale Jitter & Translation:** $\pm 10\%$ bounding box scaling and translation.
- **Mosaic Augmentation (4-image blending):** Applied during initial epochs to improve small-object (`phone`, `helmet`) detection; disabled during final 10 epochs to stabilize bounding box coordinates.

### 6.2 Quality Assurance Verification
Before training, automated scripts scan the dataset:
- Assert that all box coordinates satisfy $0.0 \le x, y, w, h \le 1.0$.
- Scan and remove zero-byte corrupt image files.
- Detect and flag empty annotation files.
- Compute class distribution histograms to detect extreme class imbalances.

---

## 7. Privacy, Ethics & Data Governance

1. **Facial Privacy Safeguards:** Raw footage collected on campus is utilized strictly for academic research within institutional boundaries.
2. **No Biometric Extraction:** No facial landmarking, iris scanning, or student identity indexing is executed.
3. **Controlled Access:** Raw training datasets are stored on secure local workstation drives and are not uploaded to public unauthenticated repositories.
4. **Data Retention Policy:** Raw surveillance training clips will be securely archived or deleted upon project completion and academic defense.

---

## 8. Dataset Directory Structure

The standardized directory tree for M1's dataset repository is structured as follows:

```
data/
├── raw/                              # Unedited recorded source videos
│   ├── corridors/
│   ├── classrooms/
│   └── gates/
│
├── annotations/                      # Master annotation project files (e.g. CVAT / LabelImg)
│   └── export_yolo_v1/
│
├── processed/                        # Formatted, validated YOLO split directory
│   ├── data.yaml                     # Class definitions and split path pointers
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
└── benchmark_videos/                 # Standard test clips for end-to-end integration
    ├── test_corridor_restricted.mp4
    ├── test_exam_phone.mp4
    └── test_gate_helmet.mp4
```

### Format of `data.yaml`
```yaml
path: ../data/processed
train: train/images
val: val/images
test: test/images

nc: 4
names: ['person', 'phone', 'helmet', 'motorcycle']
```

---

## 9. Model Version Reporting Protocol (M1 $\rightarrow$ M2/M4)

To keep M2 and M4 synchronized with model updates, M1 will publish a standardized `model_metadata.json` alongside exported weights in `models/checkpoints/`:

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
      "phone": {"precision": 0.72, "recall": 0.65, "mAP50": 0.68},
      "helmet": {"precision": 0.79, "recall": 0.74, "mAP50": 0.78},
      "motorcycle": {"precision": 0.84, "recall": 0.81, "mAP50": 0.84}
    }
  },
  "benchmarks": {
    "target_device": "NVIDIA RTX 3050 Laptop GPU",
    "inference_fps_fp16": 32.5,
    "inference_fps_cpu": 8.2
  },
  "recommended_confidence_thresholds": {
    "person": 0.50,
    "phone": 0.35,
    "helmet": 0.45,
    "motorcycle": 0.50
  }
}
```

---

## 10. Open Decisions / To Be Finalized

1. **[To Be Decided] Exact Custom Video Hours:** Minimum total video minutes collected across campus (Recommended: 30–45 minutes of total footage across all 4 scenarios).
2. **[Configurable] Phone Detection Confidence Floor:** Due to the small size of mobile phones, the confidence threshold is configurable between `0.30` and `0.45` to balance recall against false alarms.
3. **[Recommended] Fine-Tuning Epoch Count:** Train for 50–100 epochs with early stopping patience set to 15 epochs.
