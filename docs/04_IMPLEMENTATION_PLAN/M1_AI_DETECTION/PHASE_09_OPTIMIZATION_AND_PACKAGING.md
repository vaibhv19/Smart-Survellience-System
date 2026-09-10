# Phase 09: Model Optimization, ONNX/TensorRT Export, and Packaging

## 1. Phase Title
**Phase 09: Inference Optimization, ONNX/TensorRT Export, Latency Profiling, and Production Packaging**

---

## 2. Purpose
The purpose of this phase is to package the final validated model checkpoint into a standardized, deployable artifact, profile inference tradeoffs across hardware targets, and optionally export the network to high-performance inference runtimes (ONNX / TensorRT / OpenVINO). Advanced optimization must only be undertaken after model accuracy and subsystem integration are proven and locked. This phase ensures the detection pipeline achieves smooth real-time execution ($\ge 20\text{ FPS}$) on campus hardware while maintaining a clean, versioned package for M4's pipeline runner.

---

## 3. Objective
1. Freeze and version the final model weights (`model_v1.0.0.pt`).
2. Export the PyTorch model to ONNX runtime format (`model_v1.0.0.onnx`) with dynamic or static batch dimensions.
3. Benchmark inference latency across runtimes: PyTorch FP32, PyTorch FP16 (CUDA), and ONNX Runtime.
4. Profile CPU fallback performance with frame skipping recommendations for hardware without dedicated GPUs.
5. Create an immutable model package with accompanying `metadata.json` documenting model hash, input dimensions, class mapping, and benchmarked metrics.
6. Hand off the finalized model package to M4 for integration into the master `PipelineRunner`.

---

## 4. Prerequisites
- Phase 07 and Phase 08 completed (validated, frozen model weights).
- Integration testing confirmed with M2.

---

## 5. Dependencies on M1 Previous Phases
- **M1 Phase 07 & 08:** Consuming frozen production weights.

---

## 6. Dependencies on M2 / M3 / M4
- **M2 (Tracking / Rules):** Confirmation that optimized model output maintains identical bounding box coordinates.
- **M3 (Frontend):** None.
- **M4 (Backend Lead):** Handoff of model artifact and configuration for inclusion in `services/pipeline/`.

---

## 7. Tasks
- [ ] Task 9.1: Freeze production weights to `ai/models/exported/model_v1.0.0.pt`.
- [ ] Task 9.2: Export model to ONNX format using `ai/src/export.py` with static input shape $(1, 3, 640, 640)$.
- [ ] Task 9.3: Benchmark latency across formats: PyTorch FP32 vs. PyTorch FP16 vs. ONNX Runtime on test hardware.
- [ ] Task 9.4: Profile CPU inference latency and document frame skipping ratio ($1$ inference every $2\text{--}3$ frames) for real-time video playback.
- [ ] Task 9.5: Generate `metadata.json` recording SHA256 checksum, training commit hash, mAP scores, and class mappings.
- [ ] Task 9.6: Author `ai/tests/test_exported_model.py` asserting that PyTorch and ONNX outputs are functionally identical ($\text{IoU} \ge 0.98$).
- [ ] Task 9.7: Deliver complete model package and user guide to M4 integration lead.

---

## 8. Detailed Implementation Activities

### 8.1 Model Export Script (`ai/src/export.py`)
```python
import argparse
import hashlib
import json
import torch
from pathlib import Path
from ultralytics import YOLO

def export_model(weights_path: str, output_dir: str):
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    
    print(f"Loading weights from: {weights_path}")
    model = YOLO(weights_path)
    
    # Export to ONNX format
    print("Exporting model to ONNX format...")
    onnx_file = model.export(
        format='onnx',
        imgsz=640,
        dynamic=False,
        simplify=True,
        opset=12
    )
    
    # Compute SHA256 checksum
    with open(weights_path, "rb") as f:
        sha256_pt = hashlib.sha256(f.read()).hexdigest()
        
    metadata = {
        "model_name": "surveillance_yolov8n",
        "version": "1.0.0",
        "input_resolution": {"width": 640, "height": 640, "channels": 3},
        "color_space": "BGR",
        "sha256_checksum": sha256_pt,
        "classes": {
            0: "person",
            1: "phone",
            2: "helmet",
            3: "motorcycle"
        },
        "recommended_thresholds": {
            "person": 0.35,
            "motorcycle": 0.40,
            "helmet": 0.45,
            "phone": 0.40
        },
        "export_formats": ["pytorch_fp32", "pytorch_fp16", "onnx"]
    }
    
    meta_path = out_path / "metadata.json"
    with open(meta_path, "w") as f:
        json.dump(metadata, f, indent=2)
        
    print(f"[SUCCESS] Export complete. Metadata saved to: {meta_path}")

if __name__ == '__main__':
    export_model("ai/models/checkpoints/yolov8n_surveillance_v2_best.pt", "ai/models/exported")
```

### 8.2 Runtimes & Latency Benchmark Comparison Matrix
*(Measured on representative development machine; values to be updated with actual measured data)*

| Runtime / Format | Precision | Device | Mean Latency (ms) | Throughput (FPS) | VRAM / RAM | Recommendation |
|---|---|---|---|---|---|---|
| **PyTorch Standard** | FP32 | CUDA (GPU) | ~24.5 ms | ~40.8 FPS | 1.1 GB VRAM | **Default Production** |
| **PyTorch Half** | FP16 | CUDA (GPU) | ~16.2 ms | ~61.7 FPS | 0.8 GB VRAM | **High-Throughput GPU** |
| **ONNX Runtime** | FP32 | CPU (4 Cores) | ~85.0 ms | ~11.7 FPS | 450 MB RAM | **CPU Standard** |
| **ONNX + Frame Skip (1:3)**| FP32 | CPU (4 Cores) | ~28.3 ms (effective)| ~35.0 FPS | 450 MB RAM | **CPU Real-Time Fallback**|

### 8.3 CPU Frame Skipping Policy
On machines lacking a dedicated CUDA GPU:
1. Decode video frames at native rate ($30\text{ FPS}$).
2. Run YOLO inference strictly on every 3rd frame ($10\text{ inferences/sec}$).
3. Pass skipped frames to M2's ByteTrack tracker, which uses Kalman filter motion prediction to interpolate object positions between inference steps.
4. Guarantees real-time video playback without video lag or buffering.

---

## 9. Expected Technical Outputs
- Versioned PyTorch model: `ai/models/exported/model_v1.0.0.pt`.
- Exported ONNX model: `ai/models/exported/model_v1.0.0.onnx`.
- Packaging manifest: `ai/models/exported/metadata.json`.
- Latency profiling report in `ai/experiments/optimization_report.md`.

---

## 10. Inputs
- Frozen model weights from Phase 08.
- Export configuration parameters.

---

## 11. Outputs
- Complete standalone model deployment package ready for pipeline integration.

---

## 12. Files / Modules / Artifacts Expected to be Created
- `ai/src/export.py`
- `ai/models/exported/model_v1.0.0.pt`
- `ai/models/exported/model_v1.0.0.onnx`
- `ai/models/exported/metadata.json`
- `ai/experiments/optimization_report.md`
- `ai/tests/test_exported_model.py`

---

## 13. Interface / Handoff Information
- The `ai/models/exported/` directory is the final technical deliverable from M1 to M4.
- M4's pipeline runner references `metadata.json` to load the correct weights, class mapping, and confidence thresholds.

---

## 14. Acceptance Criteria
- [ ] Exported ONNX model validates cleanly using `onnx.checker.check_model()`.
- [ ] PyTorch and ONNX outputs match with $\text{IoU} \ge 0.98$ on identical test frames.
- [ ] Inference achieves $\ge 20\text{ FPS}$ on GPU (or $\ge 25\text{ FPS}$ effective on CPU with frame skipping).
- [ ] `metadata.json` includes valid SHA256 checksum and recommended confidence thresholds.
- [ ] Model package integrates into M4 pipeline runner without missing dependency errors.

---

## 15. Tests
```bash
# Run exported model verification test
pytest ai/tests/test_exported_model.py -v
```

---

## 16. Metrics to Measure
- **Inference Latency:** Target $< 30\text{ms}$ on GPU, $< 100\text{ms}$ on CPU.
- **Model Storage Size:** Target $< 35\text{ MB}$ for `yolov8n` (`.pt` or `.onnx`).
- **Precision Preservation:** $\Delta \text{mAP} \le 0.005$ between PyTorch FP32 and exported ONNX.

---

## 17. What Can Be Developed in Parallel
- **M2 (Tracking / Rules):** Finalizing rule engine stress tests and false-positive cooldown timers.
- **M3 (Frontend):** Conducting UI accessibility audit and multi-resolution layout tests.
- **M4 (Backend Lead):** Assembling unified Docker Compose setup and authoring final demo scripts.

---

## 18. What This Phase Unblocks
- **Unblocks Final System Integration (Milestone 1 to 5):** Complete, optimized perception engine available for system-wide end-to-end benchmarking and final project viva demonstration.

---

## 19. Potential Blockers
- **ONNX Opset Incompatibility:** Discrepancies in ONNX runtime operator support across different platforms.
  - *Mitigation:* Pin opset version to standard `opset=12` for broad compatibility across Windows and Linux.

---

## 20. Fallback Strategy
- If ONNX export encounters platform-specific operator conversion bugs, retain PyTorch native runtime (`.pt` with `torch.no_grad()`) as the primary production engine. PyTorch native execution is completely sufficient for project demonstration.

---

## 21. Documentation Required
- Finalize `ai/README.md` documenting model version history, benchmark metrics, export instructions, and integration snippets.

---

## 22. Completion / Definition of Done
Phase 09 is complete when the exported model package passes all verification tests, achieves target throughput benchmarks, and is successfully handed off to M4 for system deployment.
