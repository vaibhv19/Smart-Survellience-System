# Phase 05: Custom Transfer Learning and Fine-Tuning

**Track:** M1 — AI / Detection
**Depends on:** Phase 01 (seeds), Phase 02 (validated dataset)
**Unblocks:** Phase 06 (evaluation), Phase 07 (M2 handoff with custom weights)

---

## Purpose

Fine-tune YOLOv8 on the curated surveillance dataset (`person`, `helmet`, `motorcycle`, `vehicle`, `smoking_cue`). Pretrained COCO weights lack domain adaptation for steep-angle surveillance, small objects, and specific headgear/smoking cues.

---

## Objectives

1. Initialize transfer learning from `yolov8n.pt` and `yolov8s.pt` backbones.
2. Configure training via `configs/train_params.yaml` (epochs, batch size, LR, optimizer, augmentations).
3. Compare frozen early layers vs. full-network fine-tuning.
4. Track loss curves (box, class, DFL) and validation mAP per epoch.
5. Apply early stopping (patience = 15 epochs).
6. Checkpoint best model based on val mAP@0.5.

---

## Tasks

- [ ] 5.1: Create `ai/configs/train_params.yaml`.
- [ ] 5.2: Author `ai/src/train.py` with CLI overrides.
- [ ] 5.3: Run 01 — `yolov8n`, 50 epochs, default augmentations.
- [ ] 5.4: Run 02 — `yolov8s`, mosaic enabled, higher resolution (640/1280).
- [ ] 5.5: Log metrics to `ai/experiments/train_runs/`.
- [ ] 5.6: Implement checkpointing saving `best.pt` and `last.pt`.
- [ ] 5.7: Generate training convergence graphs (`results.png`).

---

## Key Config (`train_params.yaml`)

```yaml
training:
  model: "yolov8s.pt"
  data: "ai/data/processed/data.yaml"
  epochs: 80
  batch: 16
  imgsz: 640
  optimizer: "AdamW"
  lr0: 0.001
  patience: 15
  augmentation:
    hsv_h: 0.015
    hsv_s: 0.7
    hsv_v: 0.4
    flipud: 0.0
    fliplr: 0.5
    mosaic: 1.0
    mixup: 0.1
```

---

## Files Created

- `ai/configs/train_params.yaml`
- `ai/src/train.py`
- `ai/experiments/train_runs/run_01/`, `run_02/`
- `ai/models/checkpoints/best.pt`, `last.pt`

---

## Acceptance Criteria

- [ ] Training completes without OOM crashes on team hardware.
- [ ] Val mAP@0.5 shows clear improvement over pretrained COCO baseline (Phase 03).
- [ ] `best.pt` and `last.pt` saved with metadata tags.
- [ ] Loss curves and mAP graphs committed as `results.png`.
- [ ] Deterministic seeds produce reproducible runs.

---

## Metrics

- Val mAP@0.5 target: ≥0.60 (improvement over COCO baseline)
- Training time per epoch: documented for team hardware
- GPU VRAM peak: documented

---

## Blockers & Fallbacks

- **OOM errors:** Reduce batch size to 8 or switch to yolov8n.
- **Dataset too small:** Apply aggressive augmentation (mosaic, MixUp).
- **No GPU access:** Use Google Colab free tier for initial training.

---

## Done When

`best.pt` is saved with documented mAP improvement over baseline, and training logs are committed.
