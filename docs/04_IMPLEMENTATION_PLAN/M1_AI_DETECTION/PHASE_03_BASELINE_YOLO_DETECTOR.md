# Phase 03: Baseline Pretrained YOLO Model Evaluation and Benchmark

## 1. Phase Title
**Phase 03: Pretrained Baseline YOLO Model Evaluation, Hardware Profiling, and Qualitative Failure Analysis**

---

## 2. Purpose
The purpose of this phase is to establish an empirical performance and latency baseline using an off-the-shelf pretrained YOLOv8 model before executing any custom transfer learning. In academic engineering projects, teams frequently jump into fine-tuning without understanding what standard weights can already detect, what hardware throughput is achievable, or what specific failure modes exist. This phase profiles inference speed, memory footprint, and detection quality on representative campus benchmark clips.

---

## 3. Objective
1. Download and evaluate off-the-shelf `yolov8n.pt` and `yolov8s.pt` models on campus benchmark video.
2. Quantify baseline capabilities for out-of-the-box COCO classes (`person` [cls 0], `motorcycle` [cls 3], `cell phone` [cls 67]) and document the complete absence of a dedicated `helmet` class.
3. Measure execution metrics: frame-by-frame inference latency (ms), overall throughput (FPS), and GPU/CPU resource utilization.
4. Systematically catalog qualitative failure modes (false negatives on phones due to small scale, confusion between headwear and helmets, distant person misses).
5. Establish a formal baseline benchmark against which Phase 05/06 custom models will be compared.

---

## 4. Prerequisites
- Phase 01 completed (working PyTorch and Ultralytics environment).
- Sample campus benchmark video (`campus_benchmark_01.mp4`) placed in `ai/data/benchmark/`.

---

## 5. Dependencies on M1 Previous Phases
- **M1 Phase 01:** Utilizing configuration loader and seed management.

---

## 6. Dependencies on M2 / M3 / M4
- **M2 (Tracking / Rules):** Providing M2 with baseline detection outputs from `campus_benchmark_01.mp4` so M2 can begin testing ByteTrack integration on real video data.
- **M3 (Frontend):** None.
- **M4 (Backend Lead):** None.

---

## 7. Tasks
- [ ] Task 3.1: Download official Ultralytics weights for `yolov8n.pt` (nano) and `yolov8s.pt` (small).
- [ ] Task 3.2: Author benchmark evaluation script `ai/src/benchmark_baseline.py` to process video frame-by-frame.
- [ ] Task 3.3: Execute baseline inference on `campus_benchmark_01.mp4` recording per-frame latency, preprocess time, inference time, and postprocess (NMS) time.
- [ ] Task 3.4: Profile hardware performance on development machine (GPU VRAM usage, CPU core load).
- [ ] Task 3.5: Run inference with CPU-only mode (`device='cpu'`) to establish minimum hardware baseline.
- [ ] Task 3.6: Save annotated visual inspection frames into `ai/experiments/baseline_visuals/` highlighting success and failure cases.
- [ ] Task 3.7: Compile `ai/experiments/baseline_report.md` documenting quantitative benchmarks and qualitative failure analysis.

---

## 8. Detailed Implementation Activities

### 8.1 Baseline Benchmark Script (`ai/src/benchmark_baseline.py`)
```python
import time
import cv2
import torch
import numpy as np
import yaml
from ultralytics import YOLO

def run_baseline_benchmark(video_path: str, model_weights: str, device: str = 'cuda:0'):
    print(f"--- Running Baseline Benchmark: {model_weights} on {device} ---")
    model = YOLO(model_weights)
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open benchmark video: {video_path}")
        
    native_fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    print(f"Video Loaded: {total_frames} frames @ {native_fps:.2f} FPS")
    
    latencies = []
    frame_count = 0
    
    # Warmup
    dummy = np.zeros((640, 640, 3), dtype=np.uint8)
    for _ in range(10):
        _ = model.predict(dummy, device=device, verbose=False)
        
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
            
        t0 = time.perf_counter()
        results = model.predict(frame, conf=0.25, iou=0.45, device=device, verbose=False)
        t1 = time.perf_counter()
        
        latencies.append((t1 - t0) * 1000.0) # milliseconds
        frame_count += 1
        
    cap.release()
    latencies = np.array(latencies)
    avg_latency = np.mean(latencies)
    p95_latency = np.percentile(latencies, 95)
    fps = 1000.0 / avg_latency
    
    print(f"Processed {frame_count} frames.")
    print(f"Average Inference Latency: {avg_latency:.2f} ms ({fps:.1f} FPS)")
    print(f"P95 Latency: {p95_latency:.2f} ms")
    return {
        "model": model_weights,
        "device": device,
        "avg_latency_ms": float(avg_latency),
        "p95_latency_ms": float(p95_latency),
        "throughput_fps": float(fps)
    }

if __name__ == '__main__':
    run_baseline_benchmark("ai/data/benchmark/campus_benchmark_01.mp4", "models/pretrained/yolov8n.pt")
```

### 8.2 Qualitative Failure Taxonomy Observed with Off-the-Shelf Weights
1. **Distant Persons Missed:** Persons further than 15 meters from the camera in high-angle corridor views have bounding box heights $< 40$ pixels and are frequently dropped by `yolov8n` at default confidence 0.25.
2. **Phone False Negatives:** In exam hall footage, hand-held mobile phones held at desk level are almost completely missed because standard COCO models are trained on close-up selfies/portraits, not elevated surveillance views.
3. **Absence of Helmet Detection:** Off-the-shelf COCO weights possess no `helmet` category. Standard weights occasionally classify a helmet as a `sports ball` or miss it entirely.
4. **Heavy Occlusion Drops:** In crowded corridor passages, overlapping students result in merged or dropped bounding boxes under default NMS IoU threshold 0.45.

---

## 9. Expected Technical Outputs
- Pretrained weights downloaded and verified (`yolov8n.pt`, `yolov8s.pt`).
- `ai/src/benchmark_baseline.py` benchmark harness.
- Baseline benchmark results logged in `ai/experiments/baseline_report.md`.
- Visual artifact folder with annotated sample frames depicting detected failure cases.

---

## 10. Inputs
- `campus_benchmark_01.mp4` (standardized 30-second 1080p campus surveillance clip).
- Pretrained weights from Ultralytics release repository.

---

## 11. Outputs
- Benchmark metrics dictionary (latency, FPS, VRAM usage).
- Saved detection bounding boxes for frame 0 through 900 of the benchmark video.

---

## 12. Files / Modules / Artifacts Expected to be Created
- `ai/models/pretrained/yolov8n.pt`
- `ai/models/pretrained/yolov8s.pt`
- `ai/src/benchmark_baseline.py`
- `ai/experiments/baseline_report.md`
- `ai/experiments/baseline_visuals/*.jpg`

---

## 13. Interface / Handoff Information
- The benchmark detection output from `campus_benchmark_01.mp4` can be exported as a JSON file and handed directly to M2 to test tracking association before M1's custom model training is completed.

---

## 14. Acceptance Criteria
- [ ] Benchmark script executes cleanly across all frames of `campus_benchmark_01.mp4`.
- [ ] Quantitative measurements (mean latency, P95 latency, FPS) are recorded for both GPU and CPU execution modes.
- [ ] Baseline failure modes are categorized in `baseline_report.md` with visual frame evidence.
- [ ] Team confirms that fine-tuning is mandatory for `helmet` and `phone` detection in surveillance geometry.

---

## 15. Tests
```bash
# Run baseline benchmark
python ai/src/benchmark_baseline.py
```

---

## 16. Metrics to Measure
- **Mean Inference Latency:** Target $< 35\text{ms}$ on GPU ($> 28\text{ FPS}$), $< 120\text{ms}$ on CPU.
- **P95 Latency:** Latency jitter under peak load ($< 50\text{ms}$ on GPU).
- **GPU VRAM Usage:** Target $< 1.5\text{ GB}$.

---

## 17. What Can Be Developed in Parallel
- **M2 (Tracking / Rules):** Consuming baseline detections to evaluate tracker ID stability during pedestrian crossings.
- **M3 (Frontend):** Developing authentication UI and role-based route guards.
- **M4 (Backend Lead):** Building REST API contracts and stub router endpoints (`BACKEND_API_SPEC.md`).

---

## 18. What This Phase Unblocks
- **Unblocks M1 Phase 04 (Detection Inference Pipeline):** Informs pre/post-processing requirements and coordinate scaling logic.
- **Provides Ground-Truth Baseline for Phase 06:** Ensures the team can rigorously demonstrate the exact mAP improvement achieved by custom transfer learning over the baseline.

---

## 19. Potential Blockers
- **Benchmark Video Lacks High Density:** If the benchmark video contains only isolated individuals, crowded occlusion failure modes cannot be characterized.
  - *Mitigation:* Ensure benchmark clip includes at least one passing rush in a corridor.

---

## 20. Fallback Strategy
- If GPU is unavailable, record baseline metrics exclusively on CPU using `yolov8n` and document CPU-only performance characteristics.

---

## 21. Documentation Required
- `ai/experiments/baseline_report.md` containing:
  - Hardware specifications of test machine.
  - Latency and throughput comparison table (`yolov8n` vs `yolov8s`, GPU vs CPU).
  - List of confirmed failure modes justifying custom training in Phase 05.

---

## 22. Completion / Definition of Done
Phase 03 is complete when `baseline_report.md` is authored with empirical latency measurements on both GPU and CPU, and sample visual failure frames are documented.
