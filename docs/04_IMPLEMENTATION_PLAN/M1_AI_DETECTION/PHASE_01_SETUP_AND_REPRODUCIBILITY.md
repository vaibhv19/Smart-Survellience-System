# Phase 01: Setup, Environment, and Reproducibility Baseline

## 1. Phase Title
**Phase 01: AI Development Environment, Hardware Acceleration Verification, and Reproducibility Baseline**

---

## 2. Purpose
The purpose of this phase is to establish a deterministic, reproducible local machine learning environment for YOLOv8 (Ultralytics), PyTorch, CUDA, and OpenCV. Machine learning development in team environments frequently fails due to divergent CUDA driver versions, non-pinned Python dependencies, unseeded random number generators, and ad-hoc directory layouts. This phase eliminates these variables before any data curation or modeling begins.

---

## 3. Objective
1. Configure a dedicated Python 3.10 virtual environment using Poetry or virtualenv with exact dependency pinning.
2. Verify PyTorch with CUDA hardware acceleration while confirming graceful fallback to CPU inference.
3. Establish the standardized AI subsystem directory hierarchy (`ai/configs`, `ai/data`, `ai/models`, `ai/src`, `ai/experiments`).
4. Implement central seed control (`torch`, `numpy`, `random`) to ensure reproducible training runs.
5. Create a smoke test script executing baseline YOLOv8n inference on a sample image and video frame to verify the entire pipeline harness.

---

## 4. Prerequisites
- Review of [Project Context (`PROJECT_CONTEXT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/PROJECT_CONTEXT.md) and [Technology Stack Specification (`TECH_STACK.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/01_PROJECT_PLANNING/TECH_STACK.md).
- Python 3.10 installed on the development workstation.
- NVIDIA GPU drivers installed (if GPU is available) or CPU baseline configured.

---

## 5. Dependencies on M1 Previous Phases
- *None (Foundational Phase).*

---

## 6. Dependencies on M2 / M3 / M4
- **M2 (Tracking / Rules):** Agreement on shared Python runtime version (Python 3.10) to avoid serialization conflicts during later in-memory integration.
- **M3 (Frontend / Dashboard):** None.
- **M4 (Integration / Backend Lead):** Coordination on root monorepo directory conventions and Git repository branch management (`m1/feature-detection-setup`).

---

## 7. Tasks
- [ ] Task 1.1: Create dedicated virtual environment and install core AI packages (`torch>=2.0.0`, `torchvision`, `ultralytics>=8.0.0`, `opencv-python-headless`, `numpy<2.0.0`, `pyyaml`, `pydantic>=2.0.0`).
- [ ] Task 1.2: Scaffold the AI subsystem directory tree under `services/ai/` or `ai/`.
- [ ] Task 1.3: Author `verify_environment.py` script checking Python version, PyTorch version, CUDA availability, GPU device name, VRAM capacity, and OpenCV build flags.
- [ ] Task 1.4: Implement `src/utils/seed.py` for global deterministic seeding across Python `random`, `numpy`, and `torch`.
- [ ] Task 1.5: Author baseline detector configuration file `configs/base_detector.yaml`.
- [ ] Task 1.6: Execute smoke test running off-the-shelf `yolov8n.pt` on a test image, asserting output bounding boxes and latency metrics.

---

## 8. Detailed Implementation Activities

### 8.1 Directory Scaffolding
```
ai/
├── configs/
│   ├── base_detector.yaml        # Default inference thresholds, input size, device
│   └── train_params.yaml         # Training hyperparameters, augmentations, optimizer
├── data/
│   ├── raw/                      # Untouched raw surveillance video clips
│   ├── annotations/              # Exported label files (.txt)
│   ├── processed/                # YOLO-formatted train/val/test splits
│   └── benchmark/                # Standardized test videos for cross-phase evaluation
├── models/
│   ├── pretrained/               # Downloaded backbone weights (yolov8n.pt, yolov8s.pt)
│   ├── checkpoints/              # Training epoch checkpoints (last.pt, best.pt)
│   └── exported/                 # Optimized models (ONNX, TorchScript)
├── src/
│   ├── __init__.py
│   ├── detector.py               # Main YOLODetector wrapper class
│   ├── preprocess.py             # Letterboxing, tensor normalization
│   ├── postprocess.py            # Box scaling, NMS filtering, format transformation
│   └── utils/
│       ├── __init__.py
│       ├── seed.py               # Deterministic seed utilities
│       ├── logger.py             # Structured experiment logger
│       └── metrics.py            # Custom evaluation helpers
├── experiments/                  # Experiment tracking logs and confusion matrices
└── tests/
    ├── test_environment.py
    └── test_smoke_inference.py
```

### 8.2 Environment Verification Script (`verify_environment.py`)
```python
import sys
import torch
import cv2
import ultralytics

def verify():
    print("=== Environment Verification ===")
    print(f"Python Version: {sys.version.split()[0]}")
    print(f"PyTorch Version: {torch.__version__}")
    print(f"Ultralytics Version: {ultralytics.__version__}")
    print(f"OpenCV Version: {cv2.__version__}")
    
    cuda_available = torch.cuda.is_available()
    print(f"CUDA Available: {cuda_available}")
    if cuda_available:
        print(f"Device Name: {torch.cuda.get_device_name(0)}")
        print(f"VRAM: {torch.cuda.get_device_properties(0).total_memory / (1024**3):.2f} GB")
    else:
        print("Warning: Running in CPU-only mode. Training may be constrained.")

if __name__ == "__main__":
    verify()
```

### 8.3 Global Seed Enforcement (`src/utils/seed.py`)
```python
import random
import os
import numpy as np
import torch

def set_seed(seed: int = 42):
    random.seed(seed)
    os.environ['PYTHONHASHSEED'] = str(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False
    print(f"[AI-Seed] Global random seed locked to: {seed}")
```

### 8.4 Base Detector Configuration (`configs/base_detector.yaml`)
```yaml
model:
  name: "yolov8n"
  weights_path: "models/pretrained/yolov8n.pt"
  input_size: [640, 640]
  device: "cuda:0"          # Automatically falls back to 'cpu' if CUDA unavailable
  confidence_threshold: 0.25
  iou_threshold: 0.45
  half_precision: false     # Set true on CUDA for FP16 inference

classes:
  target_names: ["person", "phone", "helmet", "motorcycle"]
  coco_baseline_mapping:
    0: "person"
    3: "motorcycle"
    67: "phone"             # COCO 'cell phone'
```

---

## 9. Expected Technical Outputs
- Operational Python virtual environment with lockfile (`requirements.txt` or `poetry.lock`).
- Directory scaffold committed with `.gitkeep` files in data directories.
- `verify_environment.py` script outputting system hardware and runtime capabilities.
- `src/utils/seed.py` utility module ensuring reproducibility.
- `configs/base_detector.yaml` configuration template.
- Passing smoke test script `test_smoke_inference.py`.

---

## 10. Inputs
- Target hardware specifications (local GPU or CPU workstation).
- Off-the-shelf YOLOv8 weights (`yolov8n.pt`).
- Sample test image (`test_corridor.jpg`).

---

## 11. Outputs
- Verified hardware and dependency log (`environment_report.json`).
- Downloaded and cached baseline weights in `models/pretrained/yolov8n.pt`.
- Smoke test detection bounding boxes verifying working inference.

---

## 12. Files / Modules / Artifacts Expected to be Created
- `ai/requirements.txt`
- `ai/verify_environment.py`
- `ai/configs/base_detector.yaml`
- `ai/src/utils/seed.py`
- `ai/src/utils/logger.py`
- `ai/tests/test_smoke_inference.py`

---

## 13. Interface / Handoff Information
- **Handoff to M1 internal:** Seed utility and configuration loader become standard imports for all subsequent M1 phases.
- **Handoff to M2 / M4:** Clear setup instructions allowing M2 and M4 to run the detection smoke test on their machines for environment compatibility.

---

## 14. Acceptance Criteria
- [ ] `python verify_environment.py` runs with exit code 0 and prints full diagnostic report.
- [ ] Running `pytest ai/tests/test_smoke_inference.py` succeeds without errors.
- [ ] `yolov8n.pt` downloads and generates detections on `test_corridor.jpg` with valid bounding boxes.
- [ ] CPU fallback functions cleanly without raising uncaught CUDA exceptions when device is forced to `'cpu'`.
- [ ] Seeding script proves deterministic outputs across two consecutive test runs with identical inputs.

---

## 15. Tests
```bash
# Run environment verification
python ai/verify_environment.py

# Run smoke test
pytest ai/tests/test_smoke_inference.py -v
```

---

## 16. Metrics to Measure
- **Environment Boot Time:** Time to initialize PyTorch and load model weights into RAM/VRAM ($< 3.0\text{s}$).
- **VRAM Footprint:** Idle memory consumed by baseline model ($< 1.0\text{ GB}$ on GPU).
- **CPU Smoke Latency:** Single image baseline inference time on CPU ($< 150\text{ms}$).

---

## 17. What Can Be Developed in Parallel
- **M2 (Tracking / Rules):** Scaffolding tracker repository and implementing mock detection generator (`mock_detection_generator`).
- **M3 (Frontend):** Initializing React + Vite frontend workspace and CSS design system.
- **M4 (Backend Lead):** Configuring monorepo Git pre-commit hooks, FastAPI skeleton, and PostgreSQL connection.

---

## 18. What This Phase Unblocks
- **Unblocks M1 Phase 02 (Dataset Preparation):** Ensures scripts for data validation and formatting can be executed reliably.
- **Unblocks M1 Phase 03 (Baseline YOLO Detector):** Enables benchmarking baseline models against campus benchmark clips.

---

## 19. Potential Blockers
- **CUDA/PyTorch Version Mismatch:** Incompatible NVIDIA driver version for local GPU.
  - *Mitigation:* Explicitly install PyTorch build matching installed CUDA driver (e.g. `cu118` or `cu121`).
- **Restricted Network Access:** Workstation firewall blocking automatic download of Ultralytics weights.
  - *Mitigation:* Provide manual download link and instructions to place weights directly in `ai/models/pretrained/`.

---

## 20. Fallback Strategy
- If local CUDA acceleration cannot be resolved immediately, set `device: "cpu"` in `configs/base_detector.yaml`. All inference and pre/post-processing code is architected to be device-agnostic, allowing pipeline development to proceed on CPU while GPU drivers are configured.

---

## 21. Documentation Required
- `ai/README.md` containing:
  - Exact command-line steps to clone, create virtualenv, and install dependencies.
  - Explanation of directory structure and configuration flags.
  - Hardware requirements (recommended GPU specs and minimum CPU requirements).

---

## 22. Completion / Definition of Done
Phase 01 is complete when any team member can clone the repository, run `pip install -r ai/requirements.txt`, run `python ai/verify_environment.py`, and have `pytest ai/tests/test_smoke_inference.py` pass with 0 errors.
