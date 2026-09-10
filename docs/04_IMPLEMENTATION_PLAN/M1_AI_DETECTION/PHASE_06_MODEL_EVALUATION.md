# Phase 06: Comprehensive Model Evaluation and Error Analysis

## 1. Phase Title
**Phase 06: Comprehensive Model Evaluation, Multi-Class Metric Scoring, Unseen-Scene Benchmarking, and Error Analysis**

---

## 2. Purpose
The purpose of this phase is to execute a rigorous, transparent evaluation of the fine-tuned model on the completely held-out test split and unseen-scene benchmark videos. In academic and production computer vision, models must be evaluated not merely by a single aggregate number, but by granular per-class precision, recall, confusion matrices, and performance under stress conditions (occlusion, poor lighting, distant subjects). Crucially, this phase formalizes the boundary between **detection accuracy** (M1) and **system-level violation accuracy** (M2/System).

---

## 3. Objective
1. Calculate standardized object detection metrics on the unseen test set: Precision, Recall, F1-score, mAP@0.5, and mAP@0.5:0.95.
2. Break down performance individually for each of the 4 classes: `person`, `phone`, `helmet`, and `motorcycle`.
3. Generate normalized confusion matrix identifying cross-class confusions and background false positives.
4. Benchmark performance under environmental stress conditions: low-light dusk, high crowd density, and high-angle distant cameras.
5. Clarify that M1 evaluates bounding box correctness, whereas M2 and M4 evaluate behavioral violation decisions.

---

## 4. Prerequisites
- Phase 05 completed (`best.pt` weights available).
- Held-out test split locked in `ai/data/processed/test/`.
- Unseen-scene benchmark video clips available in `ai/data/benchmark/`.

---

## 5. Dependencies on M1 Previous Phases
- **M1 Phase 05:** Consuming fine-tuned candidate checkpoint.
- **M1 Phase 02:** Utilizing locked, unseen test set split.

---

## 6. Dependencies on M2 / M3 / M4
- **M2 (Tracking / Rules):** Providing M2 with verified per-class confidence threshold recommendations (e.g. use $0.35$ for `person`, $0.50$ for `helmet`).
- **M3 (Frontend):** None.
- **M4 (Backend Lead):** Formatting evaluation summaries for academic project documentation.

---

## 7. Tasks
- [ ] Task 6.1: Author evaluation script `ai/src/evaluate.py` executing Ultralytics validation on the test split.
- [ ] Task 6.2: Compute aggregate and per-class metrics: Precision, Recall, F1, mAP@0.5, and mAP@0.5:0.95.
- [ ] Task 6.3: Generate normalized Confusion Matrix plotting predictions against ground truth.
- [ ] Task 6.4: Execute stress evaluation on unseen-scene clips (low-light, crowd rush, high elevation).
- [ ] Task 6.5: Document false positive and false negative error catalog in `ai/experiments/error_catalog.md`.
- [ ] Task 6.6: Author comprehensive Evaluation Report in `ai/experiments/evaluation_report.md`.

---

## 8. Detailed Implementation Activities

### 8.1 Distinction: Detection Accuracy vs. System-Level Violation Accuracy
> [!IMPORTANT]
> - **M1 Detection Accuracy:** Did the model detect the bounding box of a `person` with $\text{IoU} \ge 0.5$ and confidence $\ge 	heta$? Measured via Precision, Recall, and mAP.
> - **System Violation Accuracy:** Did the system correctly trigger a `RESTRICTED_ZONE_ENTRY` alert when a person crossed a polygon boundary for $\ge 2.0\text{s}$? Owned jointly by M2 and M4.
> - **M1 never declares a violation; M1 provides detections.**

### 8.2 Evaluation Script (`ai/src/evaluate.py`)
```python
import argparse
import yaml
from pathlib import Path
from ultralytics import YOLO

def evaluate_test_set(weights_path: str, data_yaml: str):
    print(f"=== Evaluating Model Checkpoint: {weights_path} ===")
    model = YOLO(weights_path)
    
    # Run validation on the test split
    metrics = model.val(
        data=data_yaml,
        split='test',
        imgsz=640,
        conf=0.25,
        iou=0.5,
        device='cuda:0',
        plots=True,
        project='ai/experiments/eval_results',
        name='test_split_eval'
    )
    
    print("
--- Aggregate Metrics ---")
    print(f"mAP@0.5:      {metrics.box.map50:.4f}")
    print(f"mAP@0.5:0.95: {metrics.box.map:.4f}")
    print(f"Mean Precision: {metrics.box.mp:.4f}")
    print(f"Mean Recall:    {metrics.box.mr:.4f}")
    
    print("
--- Per-Class Metrics ---")
    with open(data_yaml, 'r') as f:
        class_names = yaml.safe_load(f)['names']
        
    for cls_id, cls_name in class_names.items():
        p = metrics.box.p[cls_id]
        r = metrics.box.r[cls_id]
        ap50 = metrics.box.ap50[cls_id]
        f1 = (2 * p * r) / (p + r) if (p + r) > 0 else 0.0
        print(f"Class [{cls_name.upper()}]: Precision={p:.3f}, Recall={r:.3f}, F1={f1:.3f}, mAP@0.5={ap50:.3f}")

if __name__ == '__main__':
    evaluate_test_set("ai/models/checkpoints/yolov8n_surveillance_v1_best.pt", "ai/data/processed/data.yaml")
```

### 8.3 Stress Testing Environmental Matrix
| Environmental Condition | Challenge to Detector | Evaluation Procedure |
|---|---|---|
| **Low-Light / Evening** | Reduced contrast, motion blur, sensor grain. | Run test on 200 dusk corridor frames; measure recall degradation. |
| **Crowd Occlusion** | Inter-person overlap, partial visibility. | Benchmark on passing rush frames; measure person drop rate. |
| **Distant Subjects ($>12\text{m}$)** | Bounding box height $< 35$ pixels. | Evaluate precision on far-gate vehicle arrivals. |
| **Steep Overhead Angle ($>60^\circ$)** | Foreshortened person profile (head/shoulders only). | Evaluate top-down ceiling camera frames. |

---

## 9. Expected Technical Outputs
- Test split evaluation metrics summary table.
- Confusion matrix image (`confusion_matrix_normalized.png`).
- Precision-Recall curves per class (`PR_curve.png`).
- Error catalog (`ai/experiments/error_catalog.md`) with visual examples of misdetections.

---

## 10. Inputs
- Fine-tuned model checkpoint (`best.pt`).
- Held-out test set (`ai/data/processed/test/`).
- Stress test video benchmarks.

---

## 11. Outputs
- Quantified performance metrics (Precision, Recall, F1, mAP@0.5, mAP@0.5:0.95).
- Formal evaluation report document.

---

## 12. Files / Modules / Artifacts Expected to be Created
- `ai/src/evaluate.py`
- `ai/experiments/eval_results/`
- `ai/experiments/evaluation_report.md`
- `ai/experiments/error_catalog.md`

---

## 13. Interface / Handoff Information
- Handoff recommended per-class confidence thresholds to M2 to minimize downstream false alerts in the rule engine.

---

## 14. Acceptance Criteria
- [ ] Evaluation runs to completion on the official test set without errors.
- [ ] Per-class metrics are computed and recorded for all 4 classes.
- [ ] Confusion matrix is generated and analyzed for cross-class confusion.
- [ ] Evaluation report is documented without fabricated numbers.
- [ ] Performance on unseen test scenes demonstrates viable generalization ($\text{mAP@0.5} \ge 0.60$).

---

## 15. Tests
```bash
# Run test split evaluation
python ai/src/evaluate.py
```

---

## 16. Metrics to Measure
- **mAP@0.5 (Overall):** Target $\ge 0.65$.
- **Class `person` mAP@0.5:** Target $\ge 0.80$ (fundamental for tracking).
- **Class `motorcycle` mAP@0.5:** Target $\ge 0.75$.
- **Class `helmet` mAP@0.5:** Target $\ge 0.65$.
- **Class `phone` mAP@0.5:** Target $\ge 0.55$ (small object challenge).

---

## 17. What Can Be Developed in Parallel
- **M2 (Tracking / Rules):** Refining helmet-on-rider spatial association heuristics.
- **M3 (Frontend):** Connecting frontend API clients to backend mock endpoints.
- **M4 (Backend Lead):** Building WebSocket notification broadcast manager.

---

## 18. What This Phase Unblocks
- **Unblocks M1 Phase 07 (Detection Output & M2 Handoff):** Confirms model quality is sufficient for end-to-end integration.
- **Unblocks M1 Phase 08 (Model Improvement):** Provides the concrete error catalog for targeted retraining.

---

## 19. Potential Blockers
- **Low Recall on Small Objects (`phone`):** Phones severely degraded at distance.
  - *Mitigation:* Document camera installation distance limits (e.g. exam hall cameras must be mounted $\le 5\text{m}$ from student desks).

---

## 20. Fallback Strategy
- If `phone` detection mAP remains below acceptable threshold ($< 0.40$), prioritize Milestone 1 (Restricted Zone Person Detection) and Milestone 2 (Helmet Detection) while scheduling phone data hardening in Phase 08.

---

## 21. Documentation Required
- `ai/experiments/evaluation_report.md` recording all quantitative scores and environmental stress observations.

---

## 22. Completion / Definition of Done
Phase 06 is complete when the test split evaluation report and error catalog are compiled and reviewed with the team.
