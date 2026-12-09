# Phase 09: Optimization and Packaging

**Track:** M1 — AI / Detection
**Depends on:** Phase 07/08 (validated, frozen weights)
**Unblocks:** M4 pipeline runner integration

---

## Purpose

Package the final model checkpoint into a deployable artifact, profile inference across hardware targets, and optionally export to high-performance runtimes (ONNX/TensorRT). Only optimize after accuracy and integration are proven.

---

## Objectives

1. Freeze and version final weights (`model_v1.0.0.pt`).
2. Export to ONNX format (`model_v1.0.0.onnx`) with static input $(1, 3, 640, 640)$.
3. Benchmark: PyTorch FP32 vs. FP16 (CUDA) vs. ONNX Runtime.
4. Profile CPU fallback with frame-skipping recommendations.
5. Create immutable model package with `metadata.json`.
6. Hand off to M4 for `PipelineRunner` integration.

---

## Tasks

- [ ] 9.1: Freeze weights → `ai/models/exported/model_v1.0.0.pt`.
- [ ] 9.2: ONNX export via `ai/src/export.py`.
- [ ] 9.3: Latency benchmarks across formats.
- [ ] 9.4: CPU frame-skipping ratio (1 inference per 2–3 frames).
- [ ] 9.5: Generate `metadata.json` (SHA256, training commit, mAP, class map).
- [ ] 9.6: Author `ai/tests/test_exported_model.py` — assert PyTorch vs. ONNX IoU ≥ 0.98.
- [ ] 9.7: Deliver model package to M4.

---

## Model Package Contents

```
ai/models/exported/
├── model_v1.0.0.pt          # Frozen PyTorch weights
├── model_v1.0.0.onnx        # ONNX export (optional)
└── metadata.json            # Hash, metrics, class map, input dims
```

### `metadata.json` Example
```json
{
  "model_name": "yolov8s_surveillance_v1",
  "sha256": "abc123...",
  "input_shape": [1, 3, 640, 640],
  "classes": ["person", "helmet", "motorcycle", "vehicle", "smoking_cue"],
  "mAP_50": 0.74,
  "mAP_50_95": 0.48,
  "training_commit": "a1b2c3d",
  "recommended_thresholds": {"person": 0.50, "helmet": 0.40, "motorcycle": 0.50, "vehicle": 0.50, "smoking_cue": 0.35}
}
```

---

## Acceptance Criteria

- [ ] ONNX and PyTorch produce functionally identical outputs (IoU ≥ 0.98).
- [ ] FP16 inference achieves ≥20 FPS on target GPU.
- [ ] CPU frame-skipping maintains effective ≥10 FPS processing rate.
- [ ] `metadata.json` is complete and accurate.
- [ ] M4 successfully loads model in `PipelineRunner`.

---

## Metrics

- GPU FP16 target: ≥20 FPS
- ONNX speedup over PyTorch FP32: documented
- CPU fallback: documented with skip ratio

---

## Blockers & Fallbacks

- **No TensorRT:** ONNX Runtime is the portable fallback.
- **No NVIDIA GPU:** Standard PyTorch FP32 on CPU remains fully supported.
- **ONNX export fails:** Ship `best.pt` only — PyTorch inference is production-ready.

---

## Done When

Model package delivered to M4, `metadata.json` committed, and latency benchmarks documented.
