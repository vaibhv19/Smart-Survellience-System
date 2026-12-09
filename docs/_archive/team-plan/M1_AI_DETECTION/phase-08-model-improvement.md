# Phase 08: Model Improvement

**Track:** M1 — AI / Detection
**Depends on:** Phase 06 (error catalog), Phase 07 (baseline adapter)
**Unblocks:** Phase 09 (final optimization)

---

## Purpose

Systematically resolve detection failures from Phase 06 using disciplined engineering: **Problem → Hypothesis → Targeted Data Action → Controlled Retraining → Measurement → Go/No-Go**. Avoid randomly adding epochs or scaling to larger models without data-driven justification.

---

## Objectives

1. Categorize failures: False Positives, False Negatives, Bounding Box Jitter, Small-Object Misses.
2. Formulate testable hypotheses for each failure category.
3. Apply targeted data hardening: hard negative backgrounds, additional lighting variations, refined labels.
4. Execute controlled retraining (v2.0.0) with identical seeds.
5. Regression test: verify improvements don't degrade other classes.
6. Define explicit stopping criteria to prevent endless tuning.

---

## Cross-Module Dependencies

- **M2:** Feedback on tracker jitter caused by intermittent detection drops.

---

## Tasks

- [ ] 8.1: Analyze `error_catalog.md` → group into 3 prioritized problems.
- [ ] 8.2: Targeted dataset hardening:
  - 150 hard negative background images (empty corridors, chairs, desks).
  - 200 additional high-angle `smoking_cue` instances.
  - Refine `helmet` labels (exclude carried/hung helmets).
- [ ] 8.3: Document Problem → Hypothesis → Metric plan.
- [ ] 8.4: Controlled retraining → `yolov8n_surveillance_v2.pt`.
- [ ] 8.5: Regression evaluation on test split + benchmark video.
- [ ] 8.6: Go/No-Go decision: accept v2 if mAP improves without regression.

---

## Acceptance Criteria

- [ ] At least one documented failure category shows measurable improvement.
- [ ] Zero regression: no class drops >2% AP from v1 baseline.
- [ ] Experiment plan committed before retraining begins.
- [ ] v2 weights and comparison report committed.

---

## Stopping Criteria

- Maximum 2 improvement cycles before Milestone 1 delivery.
- If mAP@0.5 ≥0.70 and person recall ≥0.80: freeze model and proceed to Phase 09.
- Diminishing returns (<1% improvement per cycle): stop and accept current weights.

---

## Done When

v2 candidate is evaluated, Go/No-Go decision documented, and weights frozen for production.
