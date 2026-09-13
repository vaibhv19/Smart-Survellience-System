# Phase 06: Model Evaluation and Error Analysis

**Track:** M1 — AI / Detection
**Depends on:** Phase 05 (`best.pt`), Phase 02 (test split)
**Unblocks:** Phase 08 (targeted improvement)

---

## Purpose

Execute rigorous evaluation of the fine-tuned model on the held-out test split and unseen-scene benchmarks. Models must be evaluated by granular per-class metrics, confusion matrices, and stress conditions — not just a single aggregate number.

> [!IMPORTANT]
> M1 evaluates **bounding box correctness** (detection accuracy). System-level **violation accuracy** is evaluated by M2 and M4.

---

## Objectives

1. Compute standard metrics: Precision, Recall, F1, mAP@0.5, mAP@0.5:0.95.
2. Break down per-class for all 5 classes.
3. Generate normalized confusion matrix.
4. Benchmark under stress: low-light, crowd density, high-angle distant cameras.
5. Provide per-class confidence threshold recommendations to M2.

---

## Tasks

- [ ] 6.1: Author `ai/src/evaluate.py` running Ultralytics validation on test split.
- [ ] 6.2: Compute aggregate and per-class metrics.
- [ ] 6.3: Generate confusion matrix.
- [ ] 6.4: Stress evaluation on unseen-scene clips.
- [ ] 6.5: Document FP/FN error catalog in `ai/experiments/error_catalog.md`.
- [ ] 6.6: Author `ai/experiments/evaluation_report.md`.

---

## Files Created

- `ai/src/evaluate.py`
- `ai/experiments/evaluation_report.md`
- `ai/experiments/error_catalog.md`
- `ai/experiments/confusion_matrix.png`

---

## Acceptance Criteria

- [ ] mAP@0.5 ≥ 0.70 across all classes on test split.
- [ ] Per-class precision/recall tables with recommended confidence thresholds.
- [ ] Confusion matrix shows no critical cross-class confusion (e.g., person↔motorcycle).
- [ ] Error catalog documents ≥10 specific failure instances with frame evidence.
- [ ] Stress test results document degradation under adverse conditions.

---

## Metrics

- mAP@0.5 target: ≥70%
- mAP@0.5:0.95 target: ≥45%
- Per-class recall minimum: ≥60% for each class
- Recommended thresholds: e.g., person=0.35, helmet=0.50, smoking_cue=0.40

---

## Done When

`evaluation_report.md` is committed with per-class metrics, confusion matrix, error catalog, and confidence threshold recommendations.
