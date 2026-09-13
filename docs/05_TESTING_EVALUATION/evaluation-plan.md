# System Evaluation & Quantitative Benchmarking Plan

**Evaluation Leads:** M1 (AI / Detection) & Vaibhav — M4 (Integration / Backend)  
**Primary References:** `dataset-and-data-plan.md`, `ai-tracking-rules-spec.md`, `testing-plan.md`

---


## 1. Evaluation Objectives

The objective of this evaluation plan is to establish a rigorous, scientifically grounded framework to measure **how well the system functions** across perception, tracking, rule reasoning, system engineering, and operator usability.

In academic computer vision and full-stack projects, evaluators scrutinize whether performance claims reflect empirical data or fabricated assertions. To ensure academic rigor and complete defensibility during university project viva:
1. **Separation of Concerns:** Evaluation is partitioned into five distinct analytical domains: Perception, Tracking, Behavioral Rules, System Engineering, and Human Usability.
2. **Empirical Measurement Mandate:** This document specifies **what** metrics to compute, **how** to calculate them, and the **benchmarking methodology**. Actual numerical values are populated exclusively from physical test runs, never pre-invented.
3. **Transparent Acknowledgement of Constraints:** Real-world surveillance systems face physical boundaries (occlusion, variable lighting, lack of 3D depth cameras). Explicitly documenting what the system can and cannot do demonstrates genuine engineering maturity.

---

## 2. AI Perception & Object Detection Evaluation

The perceptual foundation (Module 1) is evaluated using standard computer vision metrics across a dedicated $15\%$ held-out campus test dataset.

### 2.1 Benchmark Metrics & Definitions

1. **Precision ($P$):** The proportion of positive object detections that are correct:
   $$P = \frac{\text{True Positives (TP)}}{\text{True Positives (TP)} + \text{False Positives (FP)}}$$
   *Meaning:* High precision ensures the detector does not mistake backpacks for helmets or food/drinks for smoking cues.
2. **Recall ($R$):** The proportion of actual physical objects correctly detected:
   $$R = \frac{\text{True Positives (TP)}}{\text{True Positives (TP)} + \text{False Negatives (FN)}}$$
   *Meaning:* High recall ensures the detector does not miss students or vehicles present in the camera view.
3. **F1-Score:** Harmonic mean of precision and recall:
   $$F_1 = 2 \times \frac{P \times R}{P + R}$$
4. **Mean Average Precision (mAP@50):** Area under the precision-recall curve evaluated at an Intersection-over-Union (IoU) threshold of $0.50$.
5. **mAP@50:95:** The primary COCO metric, averaging mAP across 10 IoU thresholds from $0.50$ to $0.95$ with a step size of $0.05$.
6. **Inference Latency & FPS:** Average time required to execute model forward pass per frame on target hardware (evaluated in half-precision FP16 mode).
7. **Model Size:** Physical disk footprint of `.pt` and `.onnx` weight artifacts (MB).

### 2.2 Target Classes Under Evaluation
Only object classes directly utilized by the safety rule engine are evaluated:
- `person` (Pedestrians, students, staff)
- `helmet` (Safety helmets worn on head)
- `motorcycle` (Two-wheelers, scooters, motorbikes)
- `vehicle` (Cars, vans, trucks for driveway/parking zones)
- `smoking_cue` (Cigarettes, e-cigarettes, active smoking cues)

### 2.3 Detector Evaluation Recording Ledger

> [!IMPORTANT]
> The table below defines the evaluation schema. **Values are populated post-experimentation during M1 Phase 06.**

| Class Name | Test Images | Ground Truth Instances | Precision ($P$) | Recall ($R$) | F1-Score | mAP@50 | mAP@50:95 |
|---|---|---|---|---|---|---|---|
| **Person** | *[Measure]* | *[Measure]* | *[Measure]* | *[Measure]* | *[Measure]* | *[Measure]* | *[Measure]* |
| **Motorcycle** | *[Measure]* | *[Measure]* | *[Measure]* | *[Measure]* | *[Measure]* | *[Measure]* | *[Measure]* |
| **Helmet** | *[Measure]* | *[Measure]* | *[Measure]* | *[Measure]* | *[Measure]* | *[Measure]* | *[Measure]* |
| **Vehicle** | *[Measure]* | *[Measure]* | *[Measure]* | *[Measure]* | *[Measure]* | *[Measure]* | *[Measure]* |
| **Smoking Cue** | *[Measure]* | *[Measure]* | *[Measure]* | *[Measure]* | *[Measure]* | *[Measure]* | *[Measure]* |
| **Overall Model** | *[Measure]* | *[Measure]* | *[Measure]* | *[Measure]* | *[Measure]* | *[Measure]* | *[Measure]* |

---

## 3. Multi-Object Tracking Evaluation

Tracking evaluation (Module 2) assesses how reliably the ByteTrack engine maintains persistent identity associations across continuous video sequences without fragmentation.

### 3.1 Quantitative & Practical Tracking Metrics

1. **Identity Switches (IDSW):** The absolute count of times a tracker incorrectly reassigns a different `track_id` to the same physical person (e.g. following an occlusion or close crossing). Lower is better.
2. **Track Fragmentation (Frag):** The number of times a continuous trajectory is interrupted and discontinued.
3. **Track Purity / Consistency Ratio ($C_T$):** The percentage of frames in which a physical person is tracked under their dominant assigned `track_id`:
   $$C_T = \frac{\text{Frames with Dominant ID}}{\text{Total Ground Truth Frames of Person}} \times 100\%$$
4. **Kalman Coasting Recovery Rate:** The proportion of temporary detector dropouts ($\le 15$ frames) where the tracker successfully recovers and re-associates the original track ID upon re-emergence.

### 3.2 Qualitative Evaluation Methodology for Student Projects
Because generating full multi-object tracking ground-truth annotation files (MOT16 format) requires excessive manual labeling hours, the team employs a **Practical Video Sampling Protocol**:
- 5 standardized benchmark video clips (each 300 frames long) are manually inspected.
- The evaluator counts physical entities ($N_{entities}$), tracks generated ($N_{tracks}$), and observed identity swaps during crossings.
- Result is recorded in the **Tracking Benchmark Ledger**:

| Clip Scenario | Total Entities | Active Tracks Emitted | ID Switches Count | Fragmentation Count | Qualitative Stability Rating |
|---|---|---|---|---|---|
| Corridor Single Person | 1 | *[Measure]* | *[Measure]* | *[Measure]* | *[Excellent / Good / Fair]* |
| Corridor Two-Person Crossing | 2 | *[Measure]* | *[Measure]* | *[Measure]* | *[Excellent / Good / Fair]* |
| Hallway Occlusion Behind Pillar | 1 | *[Measure]* | *[Measure]* | *[Measure]* | *[Excellent / Good / Fair]* |
| Gate Motorcycle with Rider | 2 (Bike+Rider) | *[Measure]* | *[Measure]* | *[Measure]* | *[Excellent / Good / Fair]* |
| Driveway Vehicle Entry & Stop | 1 (Vehicle) | *[Measure]* | *[Measure]* | *[Measure]* | *[Excellent / Good / Fair]* |

---

## 4. Safety Rule Engine & Event Evaluation

Rule evaluation assesses the accuracy of the behavioral decision logic in transforming trajectories into structured **potential violation events**.

### 4.1 Evaluation Formulas

$$\text{Rule Precision} = \frac{\text{True Violations Correctly Flagged (TP)}}{\text{Total Incidents Flagged by Rule (TP + FP)}}$$

$$\text{Rule Recall} = \frac{\text{True Violations Correctly Flagged (TP)}}{\text{Actual Staged Violations in Test Footage (TP + FN)}}$$

$$\text{False Alarm Rate (FAR)} = \frac{\text{False Positive Alerts (FP)}}{\text{Total Test Video Minutes Evaluated}}$$

### 4.2 Comprehensive Rule-by-Rule Evaluation Matrix

| Rule ID & Name | Staged Violation Clips | Negative Control Clips | True Positives (TP) | False Positives (FP) | False Negatives (FN) | Rule Precision | Rule Recall |
|---|---|---|---|---|---|---|---|
| **Rule 01: Smoking (`SMOKING`)** | 10 events | 10 minutes | *[Measure]* | *[Measure]* | *[Measure]* | *[Calculate]* | *[Calculate]* |
| **Rule 02: Helmet Violation (`HELMET_VIOLATION`)** | 10 events | 10 minutes | *[Measure]* | *[Measure]* | *[Measure]* | *[Calculate]* | *[Calculate]* |
| **Rule 03: Restricted-Area Entry (`RESTRICTED_AREA`)** | 10 events | 10 minutes | *[Measure]* | *[Measure]* | *[Measure]* | *[Calculate]* | *[Calculate]* |
| **Rule 04: No-Parking (`NO_PARKING`)** | 10 events | 10 minutes | *[Measure]* | *[Measure]* | *[Measure]* | *[Calculate]* | *[Calculate]* |

### 4.3 Evaluation of Negative Control Clips (False Positive Suppression)
To rigorously prove the rule engine does not trigger on everyday campus activity, **at least 30 minutes of non-violating negative control footage** is evaluated across all 4 core rules:
- Students walking briskly past restricted doors without entering.
- Students holding sandwiches, pens, or water bottles near mouth without active smoking cues.
- Two-wheeler riders wearing standard safety helmets entering the gate.
- Vehicles driving through driveway drop-off zones without stopping ($V > 0.05$).
- *Evaluation Criterion:* False alarm rate must remain low ($\le 1$ false alert per 10 minutes of active monitoring).

---

## 5. System Engineering & Pipeline Performance

System evaluation measures the physical performance of the integrated software stack on target computing hardware.

### 5.1 Throughput, Latency & Pipeline Benchmarks

| Metric Name | Target Threshold | Measured Hardware | Measured Value | Operational Assessment |
|---|---|---|---|---|
| **YOLOv8 Inference Latency** | $\le 35\text{ms}$ / frame | NVIDIA RTX GPU | *[Record ms]* | *[Evaluated / Pending]* |
| **ByteTrack Tracking Latency** | $\le 10\text{ms}$ / frame | Multi-core CPU | *[Record ms]* | *[Evaluated / Pending]* |
| **Rule Engine Evaluation Latency** | $\le 5\text{ms}$ / frame | Multi-core CPU | *[Record ms]* | *[Evaluated / Pending]* |
| **End-to-End Pipeline FPS (GPU)** | $\ge 20\text{ FPS}$ | NVIDIA RTX GPU | *[Record FPS]* | *[Evaluated / Pending]* |
| **End-to-End Pipeline FPS (CPU)** | $\ge 10\text{ FPS}$ (strided) | 8-core CPU | *[Record FPS]* | *[Evaluated / Pending]* |
| **Keyframe Capture Latency** | $\le 150\text{ms}$ | NVMe SSD | *[Record ms]* | *[Evaluated / Pending]* |
| **10s Clip Transcoding Time (FFmpeg)**| $\le 4.0\text{s}$ | CPU H.264 Encoder | *[Record s]* | *[Evaluated / Pending]* |
| **WebSocket Alert Dispatch Latency** | $\le 500\text{ms}$ | Localhost / LAN | *[Record ms]* | *[Evaluated / Pending]* |
| **Total Physical Latency to Alert** | $\le 2.5\text{s}$ | Camera to UI Alert | *[Record s]* | *[Evaluated / Pending]* |

### 5.2 60-Minute Continuous System Soak Test
To evaluate system stability under sustained operational load, `pipeline_runner.py` executes a continuous 60-minute recorded video loop (processing approximately 90,000 frames at 25 FPS):
- **Memory Leak Assessment:** Monitored via `psutil`. Total process RAM consumption must not grow by more than $10\%$ between minute 5 and minute 60.
- **Thread Health:** Zero unhandled Python thread crashes or FFmpeg zombie subprocesses.
- **Database Connection Pool:** SQLite WAL log flushes cleanly without locking the main thread.

---

## 6. Backend REST API & Database Performance

Backend performance (Module 4) evaluates request latency and database response under simulated concurrent load.

### 6.1 API Latency Profiling
Evaluated using automated test scripts (`pytest-benchmark` / `locust`) executing 500 requests against core endpoints:

| Endpoint Path | Method | Expected Payload | Target p95 Latency | Measured p95 Latency |
|---|---|---|---|---|
| `/api/v1/violations` | GET | Paginated incident list (20 items) | $\le 50\text{ms}$ | *[Record ms]* |
| `/api/v1/violations/{id}` | GET | Incident details + telemetry | $\le 30\text{ms}$ | *[Record ms]* |
| `/api/v1/violations/{id}/review`| PATCH | Adjudication update + note | $\le 60\text{ms}$ | *[Record ms]* |
| `/api/v1/cameras` | GET | List of 4 camera stream metadata | $\le 25\text{ms}$ | *[Record ms]* |
| `/api/v1/statistics/overview` | GET | Aggregated KPI card counts | $\le 40\text{ms}$ | *[Record ms]* |
| `/api/v1/auth/login` | POST | Password verification + JWT issue | $\le 100\text{ms}$ (bcrypt)| *[Record ms]* |

### 6.2 Database Indexing & Query Latency
- Tested against an SQLite database pre-seeded with **10,000 historical violation records**.
- Aggregated query: `SELECT count(*) FROM violations WHERE status = 'PENDING_REVIEW' AND camera_id = 'CAM_01';`
- *Evaluation Criterion:* Query execution time must remain $\le 25\text{ms}$ utilizing composite B-Tree indexes on `(camera_id, status)`.

---

## 7. Frontend Web Application & Usability Evaluation

Frontend evaluation (Module 3) measures user interface responsiveness, media scrubbing smoothness, and operator workflow efficiency.

### 7.1 Web Performance Benchmarks (Google Lighthouse & Chrome DevTools)
- **Initial Load Time:** Time to Interactive (TTI) $\le 2.0\text{s}$ over local LAN.
- **Rendering Performance:** Dashboard maintains $\ge 55\text{ FPS}$ during real-time WebSocket alert feed animations.
- **Canvas Zone Editor Responsiveness:** Zero noticeable lag when dragging polygon vertices over high-resolution camera snapshots.
- **Video Scrubbing Smoothness:** HTML5 video element seeks to requested timestamp within $\le 200\text{ms}$ utilizing HTTP 206 byte-range streaming.

### 7.2 Human-in-the-Loop Operator Usability Testing
Surveillance efficacy depends on how rapidly and accurately human staff can review incidents. A standardized usability study is conducted with 3 student volunteers acting as campus proctors:
- **Triage Protocol:** Each volunteer reviews a queue of 10 unknown potential violations (5 true staged incidents, 5 negative control borderline events).
- **Usability Metrics Recorded:**
  - *Mean Review Duration:* Seconds elapsed from opening incident to clicking `CONFIRMED` or `DISMISSED` (Target: $\le 15\text{s}$).
  - *Adjudication Accuracy:* Percentage of incidents where proctor's decision matches ground truth.
  - *Ease-of-Use Rating:* Post-test survey score on a 1–5 scale regarding clarity of visual evidence and telemetry HUD.

| Volunteer ID | Incidents Reviewed | Mean Review Duration | Adjudication Accuracy | Usability Rating (1–5) |
|---|---|---|---|---|
| Proctor Volunteer 1 | 10 | *[Record s]* | *[Record %]* | *[Record 1–5]* |
| Proctor Volunteer 2 | 10 | *[Record s]* | *[Record %]* | *[Record 1–5]* |
| Proctor Volunteer 3 | 10 | *[Record s]* | *[Record %]* | *[Record 1–5]* |
| **Average** | **30 Total** | *[Calculate Mean]* | *[Calculate Mean]* | *[Calculate Mean]* |

---

## 8. Robustness & Environmental Edge Case Evaluation

Surveillance cameras in schools and colleges operate under diverse real-world environmental conditions. The system is evaluated under six critical operational stressors:

```
┌─────────────────┐   ┌─────────────────┐   ┌─────────────────┐
│ Lighting Stress │   │ Geometric Angle │   │ Distance Stress │
│(Shadow / Glare) │   │ (Oblique Mount) │   │ (Far / Near)    │
├─────────────────┼─────────────────┼─────────────────┤
│ Occlusion &     │   │ Crowd Density   │   │ Camera Motion / │
│ Path Crossing   │   │  (Scale Clutter)│   │ Minor Jitter    │
└─────────────────┘   └─────────────────┘   └─────────────────┘
```

1. **Lighting Variation (Direct Glare & Low Light):**
   - *Stress Condition:* Outdoor gate camera facing low evening sun (strong lens flare) and dimly lit evening corridor.
   - *Observed Performance:* Evaluates detector confidence degradation. Fallback logic: low-confidence detections flagged with `"LOW_CONFIDENCE"` alert tag.
2. **Camera Viewing Angle (Steep Oblique Perspectives):**
   - *Stress Condition:* High-ceiling corner camera viewing pedestrians from a steep $45^\circ$ downward angle.
   - *Observed Performance:* Bounding box aspect ratios change; validates that centroid ground-plane estimation $(x_{mid}, y_{max})$ correctly anchors inside polygons despite foreshortening.
3. **Distance & Scale Variation (Far-Field Small Objects):**
   - *Stress Condition:* Individual walking at the far end of a 40-meter hallway (person height $< 40$ pixels).
   - *Observed Performance:* Evaluates minimum detectable resolution boundary; documents spatial limits of YOLOv8 input size ($640 \times 640$).
4. **Severe Inter-Entity Occlusion:**
   - *Stress Condition:* Two students walking closely side-by-side, partially occluding each other for $> 20$ consecutive frames.
   - *Observed Performance:* Evaluates whether ByteTrack Kalman prediction preserves independent track IDs or causes ID merging.
5. **Dense Campus Multi-Person Scenes:**
   - *Stress Condition:* High-density class change bell ring ($> 15$ pedestrians in frame simultaneously).
   - *Observed Performance:* Measures FPS degradation under dense tracking and validates individual entity track stability across zones.

---

## 9. Privacy, Ethical & Security Evaluation

Educational environments require strict data privacy protections to prevent surveillance misuse:

1. **Strict Non-Punitive Classification:**
   - *Assertion:* Automated AI outputs are strictly labeled `POTENTIAL_VIOLATION` with initial review status `PENDING_REVIEW`.
   - *Verification:* Verified across all database records and frontend views; zero automated punishments, fines, or disciplinary actions can be triggered without human proctor review.
2. **Absence of Biometric Identification:**
   - *Assertion:* The system does not incorporate facial recognition, facial landmark feature extraction, or student ID database cross-referencing.
   - *Verification:* Codebase audit confirms bounding boxes track anonymous entities (`track_id = 1, 2, ...`), with zero biometric embedding vectors stored.
3. **Local Storage & Network Boundary Containment:**
   - *Assertion:* Video evidence and database records remain strictly within the institutional campus boundary (local network and on-premise storage).
   - *Verification:* Wireshark network capture during active operation confirms zero video frames, keyframes, or event payloads are transmitted to external third-party cloud APIs.
4. **Role-Based Access Control (RBAC) Integrity:**
   - *Assertion:* Unauthenticated external clients cannot access video evidence keyframes or video clips.
   - *Verification:* Direct HTTP requests to `/api/v1/evidence/*` without valid JWT bearer token are rejected with `401 Unauthorized`.

---

## 10. Realistic Project Limitations

To maintain absolute academic credibility, the team explicitly acknowledges the following engineering and physical boundaries of this undergraduate prototype:

1. **Absence of 3D Sensor Depth (Monocular Camera Constraints):** The system operates on standard 2D RGB video streams. Spatial rules (point-in-polygon) rely on image-space coordinate projections. Without multi-camera stereo calibration or LiDAR, severe perspective foreshortening can affect distant zone boundaries.
2. **2D Image-Space Ground-Contact Estimation:** No-Parking detection relies on vehicle bottom-center bounding box foot coordinates $[(x_1+x_2)/2, y_2]$ and smoothed pixel velocity ($V < 0.05$), which represents a stationary indicator in 2D image coordinates rather than an active physical speedometer.
3. **Small-Object Detection Limits at Long Range:** Detecting small object cues like cigarettes or distant safety helmets in wide-angle surveillance cameras remains challenging. Smoking cue detection requires the subject to be within reasonable camera resolution, and human review is required to confirm ambiguous cues.
4. **Lighting & Occlusion Degradation:** Extreme shadows, backlight glare, or complete occlusions lasting $> 30$ frames will cause tracker identity resets.
5. **Hardware Constraints:** High-throughput multi-camera real-time processing ($\ge 4$ concurrent streams at 25 FPS) requires dedicated server-grade GPUs. On standard developer laptops, real-time performance is demonstrated on 1 to 2 concurrent streams or using recorded file ingestion.

---

## 11. Final Academic Acceptance Criteria

In accordance with the project PRD and institutional assessment standards, final project acceptance is achieved when all of the following milestone criteria are satisfied:

- [ ] **End-to-End Perception Pipeline Operational:** YOLO detector and ByteTrack tracker process recorded campus video streams continuously at $\ge 15\text{ FPS}$ on GPU (or $\ge 6\text{ FPS}$ on CPU).
- [ ] **Four Core Operational Safety Rules Verified:** All 4 core institutional rules (Smoking, Helmet Violation, Restricted-Area Entry, No-Parking) demonstrate functional trigger capability on target video clips.
- [ ] **Automated Two-Phase Evidence Capture:** Incidents automatically capture a high-resolution JPEG keyframe and an asynchronous 10-second MP4 video clip.
- [ ] **Relational Persistence & Cooldown Enforcement:** Events are stored in SQLite/PostgreSQL with 30-second cooldown deduplication preventing alert spam.
- [ ] **Real-Time Interactive Dashboard:** React web application receives instant WebSocket alerts, provides interactive canvas zone editing, and renders dual-media evidence.
- [ ] **Human-in-the-Loop Review Workflow Complete:** Authorized proctors can inspect evidence, log mandatory review notes, and transition incidents to `CONFIRMED` or `DISMISSED`.
- [ ] **Security & RBAC Implemented:** JWT authentication separates `Admin`, `Operator`, and `Auditor` access privileges.
- [ ] **Zero Fabricated Results:** All reported evaluation metrics represent actual physical runs conducted on recorded campus benchmark clips.
- [ ] **Documentation Complete:** Project planning, architecture, technical specifications, track plans, timeline, and testing/evaluation guides fully synchronized.

---

## 12. Results Presentation & Academic Reporting Format

Empirical results gathered during testing will be compiled into the final project report, defense presentation slides, and viva demonstration as follows:

1. **Quantitative Evaluation Tables:** Direct inclusion of completed Section 2.3 (Detector mAP), Section 3.2 (Tracking Stability), Section 4.2 (Rule Precision/Recall), and Section 5.1 (System Latencies).
2. **Visual Confusion Matrices & Precision-Recall Curves:** Generated via Ultralytics evaluation scripts during M1 Phase 06 and embedded in the report.
3. **Live Demonstration Protocol:**
   - *Act I (The Walking Skeleton):* Ingest `corridor_test_01.mp4`, trigger restricted zone alert, inspect live WebSocket toast on React dashboard, and execute human proctor adjudication.
   - *Act II (Safety & Compliance Rules):* Demonstrate Smoking detection cue validation, Helmet Violation detection at the campus gate, and No-Parking stationary vehicle detection in driveway zones on staged test clips.
   - *Act III (Interactive Configuration):* Demonstrate live interactive zone drawing in the Canvas Zone Editor and observe dynamic polygon coordinate updates.
4. **Viva Defense Discussion Defense:** Articulate project strengths (spec-first design, decoupled architecture, non-punitive ethics) while transparently addressing known limitations (2D monocular perspective, lighting sensitivity) as planned avenues for future postgraduate work.
