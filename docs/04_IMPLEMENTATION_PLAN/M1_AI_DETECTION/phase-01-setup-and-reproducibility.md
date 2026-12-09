# Phase 01: Setup, Environment, and Reproducibility

**Track:** M1 — AI / Detection
**Depends on:** None (foundational phase)
**Unblocks:** Phase 02 (Dataset), Phase 03 (Baseline YOLO)

---

## Purpose

Set up a deterministic, reproducible ML environment for YOLOv8, PyTorch, CUDA, and OpenCV. Eliminate divergent dependencies, unseeded RNGs, and ad-hoc directory layouts before any modeling begins.

---

## Objectives

1. Create Python 3.10 virtual environment with exact dependency pinning.
2. Verify PyTorch CUDA acceleration with graceful CPU fallback.
3. Scaffold AI directory hierarchy (`ai/configs`, `ai/data`, `ai/models`, `ai/src`, `ai/experiments`).
4. Implement central seed control (`torch`, `numpy`, `random`).
5. Smoke test: run baseline YOLOv8n inference on a sample image.

---

## Cross-Module Dependencies

- **M2:** Agreement on shared Python 3.10 runtime.
- **M4:** Coordinate on monorepo directory conventions and Git branching.

---

## Tasks

- [ ] 1.1: Create venv, install core packages (`torch>=2.0.0`, `ultralytics>=8.0.0`, `opencv-python-headless`, `numpy<2.0.0`, `pydantic>=2.0.0`).
- [ ] 1.2: Scaffold AI directory tree under `ai/`.
- [ ] 1.3: Author `verify_environment.py` (Python version, PyTorch, CUDA, GPU name, VRAM).
- [ ] 1.4: Implement `src/utils/seed.py` for global deterministic seeding.
- [ ] 1.5: Author `configs/base_detector.yaml`.
- [ ] 1.6: Smoke test with `yolov8n.pt` on a test image.

---

## Key Implementation Details

### Directory Structure
```
ai/
├── configs/
│   ├── base_detector.yaml
│   └── train_params.yaml
├── data/
│   ├── raw/                      # Untouched video clips
│   ├── annotations/              # Label files (.txt)
│   ├── processed/                # YOLO train/val/test splits
│   └── benchmark/                # Standardized test videos
├── models/
│   ├── pretrained/               # yolov8n.pt, yolov8s.pt
│   ├── checkpoints/              # last.pt, best.pt
│   └── exported/                 # ONNX, TorchScript
├── src/
│   ├── detector.py               # YOLODetector wrapper
│   ├── preprocess.py             # Letterboxing, normalization
│   ├── postprocess.py            # Box scaling, NMS, formatting
│   └── utils/
│       ├── seed.py               # Deterministic seeds
│       ├── logger.py             # Experiment logger
│       └── metrics.py            # Evaluation helpers
├── experiments/
└── tests/
```

### Environment Verification (`verify_environment.py`)
```python
import sys, torch, cv2, ultralytics

def verify():
    print(f"Python: {sys.version.split()[0]}")
    print(f"PyTorch: {torch.__version__}, Ultralytics: {ultralytics.__version__}, OpenCV: {cv2.__version__}")
    cuda = torch.cuda.is_available()
    print(f"CUDA: {cuda}")
    if cuda:
        print(f"GPU: {torch.cuda.get_device_name(0)}, VRAM: {torch.cuda.get_device_properties(0).total_memory / (1024**3):.2f} GB")
    else:
        print("Warning: CPU-only mode. Training may be slow.")

if __name__ == "__main__":
    verify()
```

### Seed Control (`src/utils/seed.py`)
```python
import random, os, numpy as np, torch

def set_seed(seed: int = 42):
    random.seed(seed)
    os.environ['PYTHONHASHSEED'] = str(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False
```

### Base Config (`configs/base_detector.yaml`)
```yaml
model:
  name: "yolov8n"
  weights_path: "models/pretrained/yolov8n.pt"
  input_size: [640, 640]
  device: "cuda:0"          # Falls back to 'cpu' if unavailable
  confidence_threshold: 0.25
  iou_threshold: 0.45
  half_precision: false

classes:
  target_names: ["person", "helmet", "motorcycle", "vehicle", "smoking_cue"]
  coco_baseline_mapping:
    0: "person"
    2: "vehicle"     # COCO 'car'
    3: "motorcycle"
    7: "vehicle"     # COCO 'truck'
```

---

## Files Created

- `ai/requirements.txt`
- `ai/verify_environment.py`
- `ai/configs/base_detector.yaml`
- `ai/src/utils/seed.py`, `ai/src/utils/logger.py`
- `ai/tests/test_smoke_inference.py`

---

## Acceptance Criteria

- [ ] `python verify_environment.py` exits 0 with full diagnostics.
- [ ] `pytest ai/tests/test_smoke_inference.py` passes.
- [ ] `yolov8n.pt` generates valid bounding boxes on test image.
- [ ] CPU fallback works without CUDA exceptions.
- [ ] Seed produces identical outputs across two consecutive runs.

---

## Metrics

- Environment boot time: <3.0s
- VRAM footprint: <1.0 GB idle
- CPU smoke inference: <150ms per image

---

## Blockers & Fallbacks

- **CUDA mismatch:** Install PyTorch build matching installed driver (`cu118`/`cu121`).
- **Network blocked:** Manual weight download to `ai/models/pretrained/`.
- **No GPU:** Set `device: "cpu"` — all code is device-agnostic.

---

## Done When

Any team member can clone the repo, run `pip install -r ai/requirements.txt`, run `verify_environment.py`, and have the smoke test pass with 0 errors.
