# Phase 02: Dataset Collection, Annotation, Curation, and Validation

## 1. Phase Title
**Phase 02: Dataset Acquisition, Class Harmonization, Educational Environment Curation, and Automated Validation**

---

## 2. Purpose
The purpose of this phase is to construct a balanced, validated, and leakage-free dataset for the four core surveillance detection classes: `person`, `phone`, `helmet`, and `motorcycle`. Computer vision models deployed in institutional settings often fail due to severe domain shift: public datasets are dominated by eye-level photography, whereas surveillance cameras use steep, wide-angle, elevated perspectives with heavy occlusion, varying lighting, and distant subjects. This phase curates a hybrid dataset combining public domain benchmarks with custom campus footage, partitioned strictly by scene to prevent data leakage.

---

## 3. Objective
1. Harmonize annotations across public datasets (COCO, OpenImages/Roboflow) and custom campus footage for the 4 core classes.
2. Collect custom high-angle surveillance video across 4 key campus archetypes (corridors, classrooms/exam halls, main entry gates, and server room thresholds).
3. Annotate frames using standard YOLO normalized coordinates with strict tightness guidelines.
4. Enforce a chronological/scene-level 70/15/15 train/val/test split that prevents contiguous video frame leakage.
5. Create an automated dataset validation suite (`validate_dataset.py`) checking for corrupted images, zero-byte annotations, out-of-bounds coordinates, and class imbalance.

---

## 4. Prerequisites
- Phase 01 completed with working Python and OpenCV environment.
- Review of [Dataset & Data Plan (`DATASET_AND_DATA_PLAN.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/DATASET_AND_DATA_PLAN.md).
- Access to annotation tools (e.g., CVAT, LabelImg, or Roboflow).

---

## 5. Dependencies on M1 Previous Phases
- **M1 Phase 01:** Utilizing directory structure (`ai/data/`) and verification tools.

---

## 6. Dependencies on M2 / M3 / M4
- **M2 (Tracking / Rules):** Agreement on target bounding box behavior (e.g. full-body person boxes including legs to ensure accurate bottom-center ground projection for polygon zone tests).
- **M3 (Frontend):** None.
- **M4 (Backend Lead):** Storage location agreement for large video and dataset files (local workstation directory; datasets must never be committed to Git).

---

## 7. Tasks
- [ ] Task 2.1: Sourced public dataset subsets for `phone` and `helmet` to augment base classes.
- [ ] Task 2.2: Record custom video footage across 4 campus scenarios (Corridors, Lecture Hall, Main Gate, Facility Doorway).
- [ ] Task 2.3: Extract frames at regular intervals (e.g. 1 frame every 15-30 frames to minimize visual redundancy).
- [ ] Task 2.4: Annotate extracted frames into YOLO format following the 4-class taxonomy: `0: person`, `1: phone`, `2: helmet`, `3: motorcycle`.
- [ ] Task 2.5: Implement scene-level data splitting into Train (70%), Validation (15%), and Test (15%), ensuring 2 campus scenes are isolated exclusively in the test set.
- [ ] Task 2.6: Create and execute `ai/src/data/validate_dataset.py` verifying 100% data integrity.
- [ ] Task 2.7: Generate `data.yaml` defining dataset root, split paths, and canonical class names.

---

## 8. Detailed Implementation Activities

### 8.1 Class Taxonomy & Annotation Guidelines
| Class ID | Canonical Name | In-Scope Visual Manifestation | Explicit Negative Rules / Out-of-Scope |
|---|---|---|---|
| `0` | `person` | Full-body standing, walking, sitting, riding students and staff. Crown of head to soles of shoes. | Statues, mannequin posters, reflections in glass. |
| `1` | `phone` | Handheld mobile smartphones (held to ear, held in hand, resting on desk during exams). | Calculators, pencil cases, notebook covers. |
| `2` | `helmet` | Standard motorcycle safety helmets worn on the head by riders or pillion passengers. | Helmets hung on bike handlebars, helmets carried in hands, baseball caps, turbans. |
| `3` | `motorcycle` | Two-wheeled motorized vehicles (motorcycles, scooters, mopeds). Entire frame and wheels. | Bicycles (unless explicitly reclassified), cars, auto-rickshaws. |

### 8.2 Custom Footage Collection Archetypes
1. **Academic Corridors:** Elevated corner-mounted cameras ($30^\circ\text{–}45^\circ$ downward angle) capturing normal walking, loitering, and simulated rapid movement.
2. **Examination / Lecture Halls:** Static elevated shots capturing seated students holding phones beneath desks or near laps.
3. **Campus Main Gate & Perimeter:** Roadway cameras capturing approaching two-wheelers with riders wearing helmets vs. riding bareheaded.
4. **Server Room / Restricted Thresholds:** Static doorway view capturing personnel crossing an entry threshold.

### 8.3 Data Leakage Prevention Strategy
> [!CRITICAL]
> Under NO circumstances should video frames be shuffled randomly across train, validation, and test splits! Adjacent frames ($t$ and $t + 33\text{ms}$) share virtually identical backgrounds and postures, which artificially inflates validation metrics while causing catastrophic failure on genuinely unseen scenes.

- **Split Unit:** Whole video recording sessions.
- **Train Split (70%):** Captured in Locations A, B, and C.
- **Validation Split (15%):** Captured in Locations A and B at different times of day (morning vs. afternoon lighting).
- **Test Split (15%):** Captured in **Locations D and E** (unseen academic blocks with different wall paint, flooring, and lighting).

### 8.4 Automated Dataset Validator (`ai/src/data/validate_dataset.py`)
```python
import os
import glob
import cv2
import yaml
from pathlib import Path

def validate_dataset(data_yaml_path: str):
    with open(data_yaml_path, 'r') as f:
        config = yaml.safe_load(f)
        
    splits = ['train', 'val', 'test']
    total_images = 0
    class_counts = {i: 0 for i in range(len(config['names']))}
    errors = []
    
    for split in splits:
        split_dir = Path(config['path']) / split
        img_paths = list(split_dir.glob('images/*.*'))
        print(f"Validating split '{split}': {len(img_paths)} images found.")
        
        for img_path in img_paths:
            total_images += 1
            # Check image readability and dimensions
            img = cv2.imread(str(img_path))
            if img is None:
                errors.append(f"Corrupt image: {img_path}")
                continue
            h, w = img.shape[:2]
            
            # Check corresponding label file
            lbl_path = split_dir / 'labels' / f"{img_path.stem}.txt"
            if not lbl_path.exists():
                errors.append(f"Missing label file for: {img_path.name}")
                continue
                
            with open(lbl_path, 'r') as lf:
                lines = lf.readlines()
                
            for line_idx, line in enumerate(lines):
                parts = line.strip().split()
                if len(parts) != 5:
                    errors.append(f"Malformed label in {lbl_path.name} line {line_idx+1}")
                    continue
                cls_id, xc, yc, bw, bh = int(parts[0]), float(parts[1]), float(parts[2]), float(parts[3]), float(parts[4])
                if cls_id not in class_counts:
                    errors.append(f"Invalid class {cls_id} in {lbl_path.name}")
                else:
                    class_counts[cls_id] += 1
                    
                if not (0.0 <= xc <= 1.0 and 0.0 <= yc <= 1.0 and 0.0 < bw <= 1.0 and 0.0 < bh <= 1.0):
                    errors.append(f"Out of bounds coordinate in {lbl_path.name}: {line.strip()}")
                    
    print(f"
Validation Completed. Total Images: {total_images}")
    print("Class Counts:", {config['names'][k]: v for k, v in class_counts.items()})
    if errors:
        print(f"
[FAILURE] Found {len(errors)} errors:")
        for err in errors[:10]:
            print(f"  - {err}")
        return False
    print("
[SUCCESS] Dataset passed all structural and coordinate integrity checks.")
    return True

if __name__ == '__main__':
    validate_dataset("ai/data/processed/data.yaml")
```

### 8.5 Standard `data.yaml` Specification
```yaml
path: ../data/processed  # Root dataset path relative to training script
train: train/images
val: val/images
test: test/images

names:
  0: person
  1: phone
  2: helmet
  3: motorcycle
```

---

## 9. Expected Technical Outputs
- Consolidated YOLO-format dataset in `ai/data/processed/` with subdirectories `train/`, `val/`, and `test/`.
- Validated `data.yaml` referencing the 4 canonical classes.
- `ai/src/data/validate_dataset.py` validation script.
- Dataset audit report (`dataset_summary.md`) detailing image counts, bounding box distributions, and scene split locations.

---

## 10. Inputs
- Public dataset bounding boxes for `phone` and `helmet`.
- Raw campus surveillance recordings (`.mp4`, `.avi`).
- Annotation tool project files.

---

## 11. Outputs
- Complete image directories (`.jpg`) and corresponding label files (`.txt`).
- Dataset distribution metrics verifying absence of single-class starvation.

---

## 12. Files / Modules / Artifacts Expected to be Created
- `ai/data/processed/data.yaml`
- `ai/data/processed/train/images/` and `labels/`
- `ai/data/processed/val/images/` and `labels/`
- `ai/data/processed/test/images/` and `labels/`
- `ai/src/data/extract_frames.py`
- `ai/src/data/validate_dataset.py`
- `ai/experiments/dataset_summary.md`

---

## 13. Interface / Handoff Information
- The `data.yaml` and formatted directory tree are the exact input consumed by M1 Phase 05 (Custom Model Training).
- Sample annotated test images are handed off to M2 for tracking ground-truth verification.

---

## 14. Acceptance Criteria
- [ ] `validate_dataset.py` reports zero corrupt images, zero out-of-bounds coordinates, and zero unknown classes.
- [ ] Minimum of 1,200 curated and annotated images across the dataset.
- [ ] Every class has at least 300 positive bounding box instances in the training set.
- [ ] Test split contains at least 2 distinct video scenes never present in training or validation splits.
- [ ] Bounding box coordinates are strictly normalized within `[0.0, 1.0]`.

---

## 15. Tests
```bash
# Run automated dataset integrity check
python ai/src/data/validate_dataset.py
```

---

## 16. Metrics to Measure
- **Total Annotated Instances:** Target $\ge 1,200$ images, $\ge 3,500$ bounding boxes.
- **Class Balance Ratio:** Ratio of most frequent class (`person`) to least frequent class (`phone` or `helmet`) should be kept within reasonable bounds ($\le 8:1$; apply oversampling if necessary).
- **Coordinate Bounds Violation Count:** Exactly 0.

---

## 17. What Can Be Developed in Parallel
- **M2 (Tracking / Rules):** Implementing ByteTrack Kalman filter state estimation and trajectory buffer logic using synthetic mock bounding boxes.
- **M3 (Frontend):** Creating live camera monitoring grid and video player component.
- **M4 (Backend Lead):** Authoring SQLAlchemy database schema for cameras, rules, and violation events.

---

## 18. What This Phase Unblocks
- **Unblocks M1 Phase 05 (Custom Model Training):** Real training data is ready for transfer learning.
- **Unblocks M1 Phase 06 (Model Evaluation):** Unseen test set is locked and ready for evaluation.

---

## 19. Potential Blockers
- **Annotation Bottleneck:** Manual labeling of thousands of frames takes excessive student hours.
  - *Mitigation:* Use pre-annotation (running off-the-shelf YOLO to auto-label `person` and `motorcycle`, requiring manual labeling only for `phone` and `helmet`).
- **Severe Class Imbalance:** Few positive instances of phones compared to hundreds of persons.
  - *Mitigation:* Supplement with public domain open phone datasets (OpenImages / Roboflow).

---

## 20. Fallback Strategy
- If custom footage collection is delayed by campus permissions, proceed immediately using public CCTV datasets (e.g. VIRAT, DukeMTMC subset for persons, and Roboflow open datasets for helmets/phones) while campus footage is scheduled.

---

## 21. Documentation Required
- `ai/experiments/dataset_summary.md` recording:
  - Total frames and bounding boxes per class.
  - Scene locations assigned to each split.
  - Pre-annotation rules and validation script output.

---

## 22. Completion / Definition of Done
Phase 02 is complete when `validate_dataset.py` executes without errors on `ai/data/processed/data.yaml` and the dataset distribution report is committed to documentation.
