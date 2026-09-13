# Phase 05: Custom Transfer Learning and Multi-Class Fine-Tuning

## 1. Phase Title
**Phase 05: Custom Transfer Learning, Hyperparameter Tuning, Multi-Class Fine-Tuning, and Experiment Tracking**

---

## 2. Purpose
The purpose of this phase is to fine-tune the YOLOv8 object detection model on the curated 4-class surveillance dataset (`person`, `phone`, `helmet`, `motorcycle`). Pretrained COCO weights lack domain adaptation for steep-angle surveillance, small objects, and specific headgear. This phase applies transfer learning with controlled hyperparameter sweeps, data augmentations, early stopping, and systematic experiment logging.

---

## 3. Objective
1. Initialize transfer learning using pretrained `yolov8n.pt` and `yolov8s.pt` backbones.
2. Configure training parameters in `configs/train_params.yaml` (epochs, batch size, learning rates, optimizer, augmentations).
3. Execute reproducible training runs with frozen early layers vs. full-network fine-tuning.
4. Track loss trajectories (bounding box loss, class loss, DFL loss) and validation mAP curves across epochs.
5. Apply early stopping (patience = 15 epochs) to avoid overfitting.
6. Checkpoint and preserve the best performing model weights (`best.pt`) based on validation mAP@0.5.

---

## 4. Prerequisites
- Phase 01 completed (environment and seed utilities).
- Phase 02 completed (validated `data.yaml` and formatted dataset splits in `ai/data/processed/`).

---

## 5. Dependencies on M1 Previous Phases
- **M1 Phase 02:** Utilizing validated training and validation datasets.
- **M1 Phase 01:** Utilizing seed enforcement (`src/utils/seed.py`).

---

## 6. Dependencies on M2 / M3 / M4
- **M2 (Tracking / Rules):** None (M2 continues developing tracking and spatial rules against Phase 03/04 baseline or mock data).
- **M3 (Frontend):** None.
- **M4 (Backend Lead):** None.

---

## 7. Tasks
- [ ] Task 5.1: Create training configuration file `ai/configs/train_params.yaml`.
- [ ] Task 5.2: Author modular training script `ai/src/train.py` supporting CLI overrides for hyperparameters.
- [ ] Task 5.3: Execute Baseline Fine-Tuning Run (Run 01: `yolov8n`, 50 epochs, default augmentations).
- [ ] Task 5.4: Execute Small-Object Optimized Run (Run 02: `yolov8s`, mosaic enabled, higher resolution 640/1280).
- [ ] Task 5.5: Log training metrics (train/val box loss, class loss, precision, recall, mAP@0.5) to `ai/experiments/train_runs/`.
- [ ] Task 5.6: Implement automated checkpointing saving `best.pt` and `last.pt` with metadata tags.
- [ ] Task 5.7: Generate training convergence and loss curve graphs (`results.png`).

---

## 8. Detailed Implementation Activities

### 8.1 Training Configuration Specification (`ai/configs/train_params.yaml`)
```yaml
# Training Hyperparameters
train:
  experiment_name: "yolov8n_surveillance_v1"
  model_variant: "yolov8n.pt"
  data_config: "ai/data/processed/data.yaml"
  epochs: 80
  patience: 15              # Early stopping patience
  batch_size: 16            # Adjust to 8 if GPU VRAM <= 4GB
  img_size: 640
  device: "cuda:0"
  workers: 4
  optimizer: "SGD"          # 'SGD' or 'AdamW'
  lr0: 0.01                 # Initial learning rate
  lrf: 0.01                 # Final learning rate fraction (cosine decay)
  momentum: 0.937
  weight_decay: 0.0005

augmentations:
  hsv_h: 0.015              # Color jitter
  hsv_s: 0.7
  hsv_v: 0.4
  degrees: 0.0              # Surveillance cameras are upright; no rotation
  translate: 0.1            # Translation fraction
  scale: 0.2                # Scale jitter (+/- 20%)
  fliplr: 0.5               # Horizontal flip
  flipud: 0.0               # No vertical flip
  mosaic: 1.0               # Mosaic augmentation for small object context
  close_mosaic: 10          # Disable mosaic during last 10 epochs for coordinate stability
```

### 8.2 Training Script (`ai/src/train.py`)
```python
import argparse
import yaml
import os
from pathlib import Path
from ultralytics import YOLO
from utils.seed import set_seed

def train_model(config_path: str):
    set_seed(42)
    with open(config_path, 'r') as f:
        cfg = yaml.safe_load(f)
        
    t_cfg = cfg['train']
    a_cfg = cfg['augmentations']
    
    print(f"=== Starting Training Run: {t_cfg['experiment_name']} ===")
    model = YOLO(t_cfg['model_variant'])
    
    # Execute training via Ultralytics API
    results = model.train(
        data=t_cfg['data_config'],
        epochs=t_cfg['epochs'],
        patience=t_cfg['patience'],
        batch=t_cfg['batch_size'],
        imgsz=t_cfg['img_size'],
        device=t_cfg['device'],
        workers=t_cfg['workers'],
        optimizer=t_cfg['optimizer'],
        lr0=t_cfg['lr0'],
        lrf=t_cfg['lrf'],
        momentum=t_cfg['momentum'],
        weight_decay=t_cfg['weight_decay'],
        hsv_h=a_cfg['hsv_h'],
        hsv_s=a_cfg['hsv_s'],
        hsv_v=a_cfg['hsv_v'],
        degrees=a_cfg['degrees'],
        translate=a_cfg['translate'],
        scale=a_cfg['scale'],
        fliplr=a_cfg['fliplr'],
        flipud=a_cfg['flipud'],
        mosaic=a_cfg['mosaic'],
        close_mosaic=a_cfg['close_mosaic'],
        project="ai/experiments/train_runs",
        name=t_cfg['experiment_name'],
        exist_ok=True,
        plots=True,
        verbose=True
    )
    
    best_weights = Path(f"ai/experiments/train_runs/{t_cfg['experiment_name']}/weights/best.pt")
    target_weights = Path(f"ai/models/checkpoints/{t_cfg['experiment_name']}_best.pt")
    if best_weights.exists():
        import shutil
        shutil.copy(best_weights, target_weights)
        print(f"
[SUCCESS] Best weights preserved to: {target_weights}")

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--config', type=str, default='ai/configs/train_params.yaml')
    args = parser.parse_args()
    train_model(args.config)
```

---

## 9. Expected Technical Outputs
- Trained model weights: `best.pt` and `last.pt` stored in `ai/models/checkpoints/`.
- Training metrics log: `results.csv` containing epoch-by-epoch loss and mAP scores.
- Training graphs: `results.png`, `confusion_matrix.png`, `F1_curve.png`, `PR_curve.png`.

---

## 10. Inputs
- Validated `data.yaml` and dataset images/labels.
- Pretrained initialization weights (`yolov8n.pt`).
- Hyperparameter configuration `train_params.yaml`.

---

## 11. Outputs
- Checkpointed fine-tuned weights (`yolov8n_surveillance_v1_best.pt`).
- Loss convergence curves and validation metrics.

---

## 12. Files / Modules / Artifacts Expected to be Created
- `ai/configs/train_params.yaml`
- `ai/src/train.py`
- `ai/models/checkpoints/yolov8n_surveillance_v1_best.pt`
- `ai/experiments/train_runs/yolov8n_surveillance_v1/results.csv`
- `ai/experiments/train_runs/yolov8n_surveillance_v1/results.png`

---

## 13. Interface / Handoff Information
- The trained weights file `best.pt` is handed directly to Phase 06 for independent testing, and to Phase 07 for the M2 tracking integration pipeline.

---

## 14. Acceptance Criteria
- [ ] Training executes to completion without crashing or running out of CUDA VRAM.
- [ ] Training curves demonstrate healthy convergence: validation loss decreases or stabilizes without severe divergence.
- [ ] Best model checkpoint (`best.pt`) is automatically saved and verified to load in `YOLODetector`.
- [ ] All 4 classes (`person`, `phone`, `helmet`, `motorcycle`) achieve non-zero validation detections.
- [ ] Training run is completely reproducible from the saved config and seed.

---

## 15. Tests
```bash
# Execute training run
python ai/src/train.py --config ai/configs/train_params.yaml
```

---

## 16. Metrics to Measure
- **Validation Loss:** Convergence of `val/box_loss`, `val/cls_loss`, `val/dfl_loss`.
- **Validation mAP@0.5:** Target $\ge 0.65$ across all classes combined.
- **Training Time:** Time per epoch (target $< 90\text{s}$ per epoch on mid-tier GPU).

---

## 17. What Can Be Developed in Parallel
- **M2 (Tracking / Rules):** Implementing restricted-zone point-in-polygon logic and temporal dwell-time counter.
- **M3 (Frontend):** Implementing real-time alert toast notifications and WebSocket client listeners.
- **M4 (Backend Lead):** Implementing violation event ingestion service and database persistence transactions.

---

## 18. What This Phase Unblocks
- **Unblocks M1 Phase 06 (Model Evaluation):** Provides candidate weights for rigorous test split evaluation.
- **Unblocks Milestone 1 AI Integration:** Provides custom weights capable of detecting persons in campus scenes.

---

## 19. Potential Blockers
- **CUDA Out-of-Memory (OOM):** Batch size 16 exceeding workstation VRAM.
  - *Mitigation:* Reduce `batch_size` to 8 or 4 in `train_params.yaml` and enable gradient accumulation.
- **Underfitting on Small Classes (`phone`):** Phones receiving very low recall due to small bounding box area.
  - *Mitigation:* Ensure mosaic augmentation is enabled and adjust class loss gain.

---

## 20. Fallback Strategy
- If local GPU training cannot finish within the scheduled sprint, execute the training script on Google Colab or Kaggle (using identical `train.py` and `data.yaml`), and download the resulting `best.pt` back to `ai/models/checkpoints/`.

---

## 21. Documentation Required
- Log final training hyperparameters, total epochs trained, and early-stopping epoch in `ai/experiments/training_log.md`.

---

## 22. Completion / Definition of Done
Phase 05 is complete when a custom model training run finishes, `best.pt` is generated and saved in `models/checkpoints/`, and the loss curves demonstrate successful optimization.
