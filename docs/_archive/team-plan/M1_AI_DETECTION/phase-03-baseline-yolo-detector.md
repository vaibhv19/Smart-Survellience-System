# Phase 03: Baseline Pretrained YOLO Evaluation

**Track:** M1 — AI / Detection
**Depends on:** Phase 01 (environment)
**Unblocks:** Phase 04 (inference pipeline), Phase 05 (custom training baseline comparison)

---

## Purpose

Establish empirical performance and latency baselines using off-the-shelf YOLOv8 before custom fine-tuning. Profile what standard COCO weights can already detect, measure hardware throughput, and catalog specific failure modes.

---

## Objectives

1. Evaluate `yolov8n.pt` and `yolov8s.pt` on campus benchmark video.
2. Quantify COCO class coverage (`person`, `motorcycle`, `car`/`truck`) and document missing classes (`helmet`, `smoking_cue`).
3. Measure per-frame latency (ms), FPS, and GPU/CPU utilization.
4. Catalog qualitative failures: missed distant persons, no helmet detection, no smoking cue class.
5. Establish formal baseline for Phase 05/06 comparison.

---

## Cross-Module Dependencies

- **M2:** Provides M2 with baseline detection outputs for early ByteTrack testing.

---

## Tasks

- [ ] 3.1: Download `yolov8n.pt` and `yolov8s.pt`.
- [ ] 3.2: Author `ai/src/benchmark_baseline.py` for frame-by-frame video evaluation.
- [ ] 3.3: Run on `campus_benchmark_01.mp4` — record preprocess, inference, and NMS latency.
- [ ] 3.4: Profile GPU VRAM and CPU load.
- [ ] 3.5: Run CPU-only mode for minimum hardware baseline.
- [ ] 3.6: Save annotated success/failure frames to `ai/experiments/baseline_visuals/`.
- [ ] 3.7: Compile `ai/experiments/baseline_report.md`.

---

## Files Created

- `ai/src/benchmark_baseline.py`
- `ai/experiments/baseline_report.md`
- `ai/experiments/baseline_visuals/*.jpg`

---

## Acceptance Criteria

- [ ] Baseline report includes per-class AP for COCO-available classes.
- [ ] Latency table: avg/p95/p99 inference time for both nano and small models.
- [ ] Failure catalog documents ≥5 distinct failure modes with frame evidence.
- [ ] CPU and GPU benchmarks both recorded.

---

## Metrics

- FPS on GPU (target: ≥25 for yolov8n, ≥15 for yolov8s)
- Person detection recall on campus footage (expected: ≥70% with COCO weights)
- Missing class gap: 0% for `helmet` and `smoking_cue` (they don't exist in COCO)

---

## Blockers & Fallbacks

- **No benchmark video:** Record 60s of any campus corridor as minimum viable clip.
- **GPU unavailable:** CPU benchmarks still provide valid latency reference.

---

## Done When

`baseline_report.md` is committed with quantitative benchmarks and qualitative failure analysis.
