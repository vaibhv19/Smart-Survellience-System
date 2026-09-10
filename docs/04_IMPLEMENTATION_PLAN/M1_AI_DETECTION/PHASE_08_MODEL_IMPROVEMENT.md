# Phase 08: Iterative Error Analysis, Data Hardening, and Targeted Retraining

## 1. Phase Title
**Phase 08: Hypothesis-Driven Error Analysis, Hard Negative Mining, Dataset Hardening, and Targeted Retraining**

---

## 2. Purpose
The purpose of this phase is to execute a systematic, hypothesis-driven improvement cycle to resolve specific detection failures identified in Phase 06 and Phase 07. In inexperienced machine learning workflows, engineers often react to errors by randomly adding more training epochs or adopting larger models (e.g. YOLOv8x), which causes severe inference latency spikes without solving underlying domain problems. This phase enforces a disciplined engineering methodology: **Problem $\rightarrow$ Hypothesis $\rightarrow$ Targeted Dataset Action $\rightarrow$ Controlled Retraining $\rightarrow$ Measurement $\rightarrow$ Go/No-Go Decision**.

---

## 3. Objective
1. Categorize detection failure modes from Phase 06 into distinct failure buckets: False Positives, False Negatives, Bounding Box Jitter, and Small-Object Misses.
2. Formulate testable engineering hypotheses for each prioritized failure category.
3. Apply targeted data hardening: annotate hard negative background samples, curate additional lighting variations, and refine ambiguous labels.
4. Execute controlled fine-tuning runs (Version 2.0.0) with identical random seeds to isolate the impact of dataset changes.
5. Perform regression testing to ensure improvements in one class do not degrade accuracy in another.
6. Establish explicit stopping criteria to prevent endless tuning and ensure timely delivery of Milestone 1.

---

## 4. Prerequisites
- Phase 06 completed (`error_catalog.md` available).
- Phase 07 completed (baseline adapter operational with M2).

---

## 5. Dependencies on M1 Previous Phases
- **M1 Phase 06:** Sourcing documented failure cases.
- **M1 Phase 05:** Utilizing established training script and hyperparameter configurations.

---

## 6. Dependencies on M2 / M3 / M4
- **M2 (Tracking / Rules):** Feedback from M2 on tracker jitter or track fragmentation caused by intermittent detection drops.
- **M3 (Frontend):** None.
- **M4 (Backend Lead):** None.

---

## 7. Tasks
- [ ] Task 8.1: Analyze `error_catalog.md` and group failures into 3 prioritized engineering problems.
- [ ] Task 8.2: Implement targeted dataset hardening:
  - Add 150 background images containing empty corridors, chairs, and desks as hard negatives (reduces phantom person false positives).
  - Curate and annotate 200 additional high-angle small-scale `phone` instances in lecture hall lighting.
  - Refine `helmet` annotations ensuring carried helmets are explicitly excluded.
- [ ] Task 8.3: Author experiment plan documenting Problem, Hypothesis, and Verification Metric.
- [ ] Task 8.4: Execute controlled retraining run producing candidate weights `yolov8n_surveillance_v2.pt`.
- [ ] Task 8.5: Run automated regression evaluation against test split and benchmark video.
- [ ] Task 8.6: Make formal Go/No-Go decision: accept model if target metric improved without regressing core classes.

---

## 8. Detailed Implementation Activities

### 8.1 Hypothesis-Driven Experiment Framework
Every improvement experiment must be documented in `ai/experiments/improvement_log.md` following this structure:

#### Experiment Case: Helmet vs. Headwear False Positives
- **Problem:** Turbans, hoodies, and dark hair are misclassified as `helmet` with confidence $0.35\text{--}0.55$ at campus entrance gates.
- **Hypothesis:** Adding 120 cropped samples of dark hair, hoodies, and caps labeled as background (or negative class) will force the model to focus on rigid reflective helmet geometry, reducing false positives by $\ge 40\%$.
- **Action:** Collect and inject negative headwear samples into the training split; retrain for 40 epochs with identical lr and seed.
- **Measurement:** Evaluate precision on gate benchmark clip: count false helmet detections at confidence threshold $0.45$.
- **Decision Rule:** Accept new weights if helmet precision increases by $\ge 10\%$ while person detection recall drops by $\le 1.5\%$.

### 8.2 Structured Error Categorization
```
                ┌──────────────────────────────────────────────┐
                │          DETECTION FAILURE MODES             │
                └──────────────────────┬───────────────────────┘
                                       │
        ┌──────────────────────────────┼──────────────────────────────┐
        ▼                              ▼                              ▼
  FALSE POSITIVES                FALSE NEGATIVES               BOUNDING BOX JITTER
- Chairs detected as persons   - Distant phones dropped      - Box height oscillates
- Hoodies detected as helmets  - Shadowed motorcyclists      - Tracking ID fragments
- Backpacks detected as phones - Occluded corridor crowds    - Poor ground projection
```

### 8.3 Explicit Stopping Criteria (When to Stop Tuning)
> [!IMPORTANT]
> To prevent project schedule drift, M1 MUST stop model improvement and lock model weights when:
> 1. Milestone 1 requirement is satisfied: `person` detection achieves $\text{mAP@0.5} \ge 0.80$ and runs $\ge 20\text{ FPS}$.
> 2. Primary core rule requirement is satisfied: `helmet` detection achieves $\text{mAP@0.5} \ge 0.65$.
> 3. Two consecutive retraining runs yield less than $1.0\%$ mAP improvement.
> **Good enough for integration beats a late 'perfect' model.**

---

## 9. Expected Technical Outputs
- Hardened dataset split with additional hard negatives.
- Retrained model checkpoint `yolov8n_surveillance_v2_best.pt`.
- Documented experiment entries in `ai/experiments/improvement_log.md`.
- Regression test comparison table comparing v1 vs. v2 performance.

---

## 10. Inputs
- Documented failure cases from Phase 06 and M2 integration testing.
- Additional raw video footage targeting specific lighting/angle gaps.

---

## 11. Outputs
- Versioned model weights (`v2.0.0`) with documented performance delta.

---

## 12. Files / Modules / Artifacts Expected to be Created
- `ai/experiments/improvement_log.md`
- `ai/models/checkpoints/yolov8n_surveillance_v2_best.pt`
- `ai/tests/test_model_regression.py`

---

## 13. Interface / Handoff Information
- Provide M2 with updated weights and regression test report; M2 verifies that tracking ID stability is maintained or improved.

---

## 14. Acceptance Criteria
- [ ] Retrained model achieves measurable improvement in the targeted failure mode.
- [ ] Regression testing verifies that core `person` detection mAP did not degrade by more than $1.5\%$.
- [ ] Every change is justified by a documented hypothesis and empirical measurement.
- [ ] Model stopping criteria are respected.

---

## 15. Tests
```bash
# Run regression test comparing v1 and v2 weights
pytest ai/tests/test_model_regression.py -v
```

---

## 16. Metrics to Measure
- **Targeted Class Precision Gain:** Target $\ge +8\%$ on problematic category.
- **Overall mAP@0.5 Delta:** Positive or neutral delta ($\ge 0.0\%$).
- **Inference Latency Impact:** Zero increase in latency (model architecture remains identical).

---

## 17. What Can Be Developed in Parallel
- **M2 (Tracking / Rules):** Implementing crowd density estimation and line-crossing tripwire logic.
- **M3 (Frontend):** Polishing violation data table, multi-parameter filtering, and audit log display.
- **M4 (Backend Lead):** Implementing video clip transcoding and media streaming endpoints.

---

## 18. What This Phase Unblocks
- **Unblocks M1 Phase 09 (Optimization and Packaging):** The final stable model weights are locked and ready for optimization and production packaging.

---

## 19. Potential Blockers
- **Catastrophic Forgetting:** Fine-tuning on a specific subset causes accuracy to degrade on earlier categories.
  - *Mitigation:* Always retrain on the complete unified dataset rather than fine-tuning exclusively on the error samples.

---

## 20. Fallback Strategy
- If v2 retraining fails to show statistically significant improvements, immediately roll back to v1 weights (`best.pt`) and freeze them for system integration.

---

## 21. Documentation Required
- Update `ai/experiments/improvement_log.md` with complete experiment writeups and before/after metric comparisons.

---

## 22. Completion / Definition of Done
Phase 08 is complete when the targeted improvement experiments are concluded, the regression test suite passes, and the final model weights are formally frozen for packaging.
