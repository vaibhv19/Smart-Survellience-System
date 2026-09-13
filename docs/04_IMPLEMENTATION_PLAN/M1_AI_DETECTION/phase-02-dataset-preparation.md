# Phase 02: Dataset Collection, Annotation, and Validation

**Track:** M1 — AI / Detection
**Depends on:** Phase 01 (environment setup)
**Unblocks:** Phase 05 (Custom Training), Phase 06 (Evaluation)

---

## Purpose

Build a balanced, validated, leakage-free dataset for the 5 detection classes: `person`, `helmet`, `motorcycle`, `vehicle`, `smoking_cue`. Public datasets have domain shift (eye-level photos vs. steep surveillance angles), so this phase creates a hybrid of public benchmarks + custom campus footage.

---

## Objectives

1. Harmonize annotations across public datasets (COCO, Roboflow, OpenImages) and custom campus footage.
2. Collect high-angle video across campus archetypes (corridors, parking, gates, restricted doors, smoking zones).
3. Annotate in YOLO normalized format with strict bounding box tightness.
4. Enforce scene-level 70/15/15 split preventing frame leakage.
5. Create `validate_dataset.py` checking for corruption, out-of-bounds coords, and class imbalance.

---

## Cross-Module Dependencies

- **M2:** Agreement on full-body person boxes (including legs) for bottom-center ground projection.
- **M4:** Storage agreement for large video files (never committed to Git).

---

## Class Taxonomy

| ID | Name | In-Scope | Excluded |
|---|---|---|---|
| 0 | `person` | Standing, walking, sitting, riding (crown to soles) | Statues, reflections |
| 1 | `helmet` | Motorcycle safety helmets worn on head | Helmets on handlebars, carried, caps, turbans |
| 2 | `motorcycle` | Two-wheeled motorized (motorcycles, scooters) | Bicycles, cars |
| 3 | `vehicle` | Cars, vans, trucks, buses | Bicycles, motorcycles |
| 4 | `smoking_cue` | Cigarettes, vapes, active smoke gestures | Pens, bottles, eating |

---

## Tasks

- [ ] 2.1: Source public dataset subsets for `helmet`, `vehicle`, `smoking_cue`.
- [ ] 2.2: Record custom campus footage (corridors, parking, gate, doorways, smoking zones).
- [ ] 2.3: Extract frames at 1/15–1/30 interval to minimize visual redundancy.
- [ ] 2.4: Annotate in YOLO format: `[class_id, x_center, y_center, width, height]`.
- [ ] 2.5: Scene-level split (70/15/15) with 2 campus scenes isolated in test set.
- [ ] 2.6: Run `validate_dataset.py` for 100% integrity.
- [ ] 2.7: Generate `data.yaml` with split paths and class names.

---

## Data Leakage Prevention

> [!CAUTION]
> Never randomly shuffle video frames across splits. Adjacent frames share identical backgrounds, inflating validation metrics. Split by **whole video recording sessions**.

- **Train (70%):** Locations A, B, C.
- **Val (15%):** Locations A, B at different times of day.
- **Test (15%):** **Locations D, E** (unseen buildings with different lighting/flooring).

---

## Key Code

### Dataset Validator (`validate_dataset.py`)
```python
import cv2, yaml
from pathlib import Path

def validate_dataset(data_yaml_path: str):
    with open(data_yaml_path) as f:
        config = yaml.safe_load(f)
    errors = []
    class_counts = {i: 0 for i in range(len(config['names']))}

    for split in ['train', 'val', 'test']:
        split_dir = Path(config['path']) / split
        for img_path in split_dir.glob('images/*.*'):
            img = cv2.imread(str(img_path))
            if img is None:
                errors.append(f"Corrupt: {img_path}")
                continue
            lbl_path = split_dir / 'labels' / f"{img_path.stem}.txt"
            if not lbl_path.exists():
                errors.append(f"Missing label: {img_path.name}")
                continue
            for line in open(lbl_path):
                parts = line.strip().split()
                if len(parts) != 5:
                    errors.append(f"Malformed: {lbl_path.name}")
                    continue
                cls_id = int(parts[0])
                xc, yc, bw, bh = map(float, parts[1:])
                class_counts[cls_id] = class_counts.get(cls_id, 0) + 1
                if not (0 <= xc <= 1 and 0 <= yc <= 1 and 0 < bw <= 1 and 0 < bh <= 1):
                    errors.append(f"OOB coords: {lbl_path.name}")

    print("Class Counts:", {config['names'][k]: v for k, v in class_counts.items()})
    if errors:
        print(f"[FAIL] {len(errors)} errors"); return False
    print("[PASS] All checks passed"); return True
```

### `data.yaml`
```yaml
path: ../data/processed
train: train/images
val: val/images
test: test/images

names:
  0: person
  1: helmet
  2: motorcycle
  3: vehicle
  4: smoking_cue
```

---

## Files Created

- `ai/data/processed/data.yaml`
- `ai/data/processed/{train,val,test}/{images,labels}/`
- `ai/src/data/extract_frames.py`
- `ai/src/data/validate_dataset.py`
- `ai/experiments/dataset_summary.md`

---

## Acceptance Criteria

- [ ] `validate_dataset.py` reports zero errors (no corrupt images, no OOB coords, no unknown classes).
- [ ] Minimum 1,200 curated images with ≥300 instances per class in training.
- [ ] Test split has ≥2 distinct scenes never in train/val.
- [ ] All coordinates strictly in [0.0, 1.0].

---

## Metrics

- Total annotated: ≥1,200 images, ≥3,500 bounding boxes
- Class balance ratio: ≤8:1 (most vs. least frequent)
- Coordinate violations: exactly 0

---

## Blockers & Fallbacks

- **Annotation bottleneck:** Use YOLO pre-annotation for `person`/`motorcycle`/`vehicle`; manual label only `helmet` and `smoking_cue`.
- **Class imbalance:** Supplement with public smoking/cigarette datasets (OpenImages, Roboflow).
- **Campus permission delay:** Use public CCTV datasets (VIRAT, Roboflow) while campus footage is scheduled.

---

## Done When

`validate_dataset.py` passes on `ai/data/processed/data.yaml` and the distribution report is committed.
