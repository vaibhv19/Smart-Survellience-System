# Knowledge Sharing & Viva Defense Preparation Plan

**Project Title:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Document ID:** `KNOWLEDGE_SHARING.md`  
**Status:** Authoritative Viva & Knowledge Governance  
**Version:** 2.0.0  
**Target Horizon:** 12-Week Academic Semester Major Project  
**Integration Lead:** Vaibhav — M4: Integration / Backend / System Engineer  
**Parent Specifications & References:**
- [System Architecture Specification (`SYSTEM_ARCHITECTURE.md`)](../01_PROJECT_PLANNING/SYSTEM_ARCHITECTURE.md)
- [Team Responsibilities (`TEAM_RESPONSIBILITY.md`)](../03_WORK_SPLIT/TEAM_RESPONSIBILITY.md)
- [Master Timeline (`00_MASTER_TIMELINE.md`)](../04_IMPLEMENTATION_PLAN/00_MASTER_TIMELINE.md)
- [Architectural Decision Records (`TECHNICAL_DECISION_LOG.md`)](TECHNICAL_DECISION_LOG.md)
- [System Evaluation Plan (`EVALUATION_PLAN.md`)](../05_TESTING_EVALUATION/EVALUATION_PLAN.md)

---

## 1. The Core Viva Challenge: Individual vs. Collective Mastery

In a major B.Tech final-year engineering defense, academic review committees and external industry examiners evaluate students on two distinct dimensions:

```
┌─────────────────────────────────────────────────────────────┐
│ 1. SYSTEM-WIDE TECHNICAL LITERACY (Universal Baseline)      │
│ Every single member must fluently explain the complete      │
│ end-to-end architecture, dataflow, and design rationale.    │
├─────────────────────────────────────────────────────────────┤
│ 2. INDIVIDUAL MODULE MASTERY (Specialized Depth)            │
│ Each engineer must demonstrate deep, uncompromising mastery  │
│ over the specific code, algorithms, and tests they authored.│
└─────────────────────────────────────────────────────────────┘
```

A common failure mode in 4-person teams is when an examiner asks the frontend engineer how YOLO functions, or asks the AI engineer how SQLite handles concurrency, and the student replies *"I don't know, that was my teammate's job."* 

This document establishes a structured knowledge-sharing curriculum ensuring every teammate possesses both the universal system baseline and their specialized defense domain.

---

## 2. Universal Foundation: What Every Member Must Know

Regardless of role, **all four members (M1, M2, M3, M4 — Vaibhav)** must be capable of standing before the examination committee and clearly articulating:

1. **The Core Problem & Motivation:** Automated safety monitoring for schools and colleges, overcoming human operator fatigue across multiple CCTV cameras while strictly respecting student privacy.
2. **The Complete Pipeline Dataflow:**
   $$\text{Video Frame} \xrightarrow[\text{M1}]{\text{YOLOv8}} \text{Boxes} \xrightarrow[\text{M2}]{\text{ByteTrack + Rules}} \text{Event} \xrightarrow[\text{M4}]{\text{SQLite + FFmpeg}} \text{Evidence} \xrightarrow[\text{M3}]{\text{WebSocket + UI}} \text{Human Proctor Review}$$
3. **The Six Institutional Rules:** Restricted Zone Entry (01), Phone Usage (02), Helmet Violation (03), Crowd Gathering (04), Tripwire Line Crossing (05), and Rapid Movement (06).
4. **The First Vertical Slice (Milestone 1 Core):** How `corridor_test_01.mp4` processes through the entire pipeline to generate an end-to-end restricted zone alert by Week 5.
5. **Key Architectural Choices (The ADRs):**
   - Why YOLOv8 was chosen over Faster R-CNN (real-time speed on consumer hardware).
   - Why ByteTrack was chosen over DeepSORT (no heavy appearance Re-ID network; $> 60\text{ FPS}$ on CPU).
   - Why SQLite with WAL mode was chosen over external PostgreSQL (zero setup friction; instant portability).
   - Why Two-Phase Evidence was implemented (instant JPEG keyframe $\le 150\text{ms}$ + background MP4 transcoding).
6. **Ethical Non-Punitive Philosophy:** All automated flags are *"Potential Violations / Requires Review"*; zero automated convictions; zero facial recognition; human proctors retain sole adjudication authority.
7. **Realistic System Limitations:** 2D monocular perspective constraints; pixel-space movement vs. calibrated radar speed; lighting and occlusion sensitivity.

---

## 3. Module Teach-Back Sessions (Internal Knowledge Transfer)

To build universal confidence, the team conducts four 30-minute **Teach-Back Sessions** during Weeks 8 to 10. In each session, one member teaches their domain to the other three using simple diagrams and code walkthroughs:

```
Week 8: M1 Teaches Perception ──▶ Week 9: M2 Teaches Tracking & Rules
                                                │
Week 11: Viva Rehearsal       ◀── Week 10: M4 Teaches Backend / M3 Teaches UI
```

### 3.1 Session 1: M1 Teaches Deep Learning & Perception
- **Key Concepts Explained:**
  - How YOLOv8's single-stage anchor-free architecture predicts bounding boxes and class probabilities in a single forward pass.
  - The dataset engineering pipeline: campus video collection, Roboflow labeling, and why a leak-free 70/15/15 scene split is necessary.
  - What mAP@50 and mAP@50:95 mean mathematically (area under precision-recall curve).
  - How the `DetectionAdapter` normalizes box coordinates into $[0.0, 1.0]$.
- **Peers Practice Answering:** *"How did M1 ensure the model didn't overfit to sunny campus lighting?"*

### 3.2 Session 2: M2 Teaches Tracking & Spatial Math
- **Key Concepts Explained:**
  - The difference between object detection (single frame) and tracking (temporal trajectory linking across time).
  - How the 8-state Kalman filter predicts future bounding box locations and handles temporary occlusions (coasting).
  - How ByteTrack associates both high-confidence and low-confidence detections using spatial IoU.
  - The Ray-Casting algorithm for point-in-polygon containment (odd/even intersection rule).
  - Why Rule 06 measures pixel displacement over time ($\Delta \text{pixels} / \Delta t$) rather than physical km/h.
- **Peers Practice Answering:** *"Why does the tracking engine not assign a new track ID when a student walks behind a pillar?"*

### 3.3 Session 3: M3 Teaches Frontend Dashboard & Human Review UX
- **Key Concepts Explained:**
  - The Single-Page Application (SPA) architecture using React 18, Vite, and TailwindCSS.
  - How the dashboard consumes backend APIs using Axios and receives real-time incident toasts via WebSockets.
  - How the HTML5 Canvas Zone Editor translates mouse clicks into normalized coordinates $[0.0, 1.0]$.
  - The dual-media evidence viewer: synchronized JPEG keyframe display and frame-stepping MP4 video scrubbing.
  - Role-based UI gating: hiding administrative configuration from standard operators.
- **Peers Practice Answering:** *"How does the frontend handle network drops when the backend restarts?"*

### 3.4 Session 4: M4 (Vaibhav) Teaches Backend, Persistence & System Pipeline
- **Key Concepts Explained:**
  - The FastAPI ASGI framework, dependency injection, and Pydantic request/response validation.
  - The relational database schema: tables for `cameras`, `rule_configurations`, `violations`, `evidence`, and `review_audit_logs`.
  - How SQLite's Write-Ahead Logging (`WAL`) mode permits concurrent background writes without blocking dashboard queries.
  - The asynchronous evidence clipping pipeline: extracting 10-second MP4 clips using background FFmpeg subprocesses.
  - How the master pipeline runner (`pipeline_runner.py`) orchestrates frame ingestion, detection, tracking, and event dispatch.
- **Peers Practice Answering:** *"How do we prevent duplicate alerts if someone stays in a restricted zone for 10 minutes?"*

---

## 4. Master Viva Question & Answer Bank

The team rehearses the following 12 foundational questions. Answers reflect **real engineering decisions and genuine code implementation**, strictly avoiding fabricated claims:

### Q1: "What exact problem does your system solve, and who are the target users?"
- **Model Answer:** *"Commercial CCTV surveillance suffers from severe operator fatigue; security personnel miss up to 90% of incidents after 20 minutes of continuous screen monitoring. Our system provides automated, real-time safety monitoring for educational institutions (schools and colleges). It detects safety policy violations—such as unauthorized server room access, mobile phone usage in quiet study halls, two-wheeler helmet non-compliance, and corridor crowd gathering—and packages actionable evidence for human proctors to review."*

### Q2: "Why did you choose YOLOv8 over other object detection models like Faster R-CNN or SSD?"
- **Model Answer:** *"We evaluated the Pareto trade-off between accuracy and inference latency on consumer laptop GPUs. Faster R-CNN utilizes a two-stage regional proposal network which achieves high accuracy but runs at over 90ms per frame, making multi-camera real-time processing impossible. SSD-MobileNet is fast but struggled with small objects like mobile phones in our campus footage. YOLOv8n/s provided the optimal balance, achieving sub-30ms inference while detecting small objects reliably with an anchor-free split-head architecture."*

### Q3: "Why did you need ByteTrack if YOLO already detects objects?"
- **Model Answer:** *"Object detectors process frames independently with zero temporal memory; on frame 10, a student is just 'person', and on frame 11, another 'person'. To evaluate institutional rules—such as dwelling in a restricted room for $\ge 2.0$ seconds or crossing a tripwire—we must link detections across time into continuous trajectories with persistent IDs. ByteTrack uses Kalman filtering to predict entity motion and matches detections using spatial overlap, maintaining tracking continuity even through brief occlusions."*

### Q4: "Why did you choose ByteTrack instead of DeepSORT?"
- **Model Answer:** *"DeepSORT runs a secondary deep appearance feature extraction neural network for every single detected bounding box to compute Re-ID embeddings. On our target hardware, this added over 15ms of latency and significant GPU VRAM overhead. ByteTrack eliminates the appearance network entirely, performing bipartite matching using motion prediction and spatial IoU on both high- and low-confidence detections. It runs at over 60 FPS on CPU, leaving GPU capacity dedicated to YOLO perception."*

### Q5: "How does an algorithmic detection become an official violation in your system?"
- **Model Answer:** *"An algorithmic detection is never an automatic violation. When tracking heuristics satisfy a rule threshold—such as a student remaining inside a restricted polygon for $\ge 2.0$ seconds—the engine emits a `PotentialViolationPayload` with status `PENDING_REVIEW`. This triggers automated keyframe capture, 10-second video clipping, database persistence, and a real-time WebSocket alert. An authorized human proctor inspects the evidence on the web dashboard, inputs mandatory review notes, and decides whether to mark it `CONFIRMED` or `DISMISSED`. Only human proctors make final determinations."*

### Q6: "How do you handle video evidence without causing browser playback delays?"
- **Model Answer:** *"We developed a Two-Phase Evidence Strategy (ADR-004). Transcoding a 10-second H.264 MP4 video clip takes 2 to 4 seconds on student laptops, which would unacceptably delay alert dispatch. Therefore, our backend extracts a high-resolution JPEG keyframe immediately ($\le 150\text{ms}$) and dispatches the WebSocket alert. The 10-second video clip is extracted asynchronously by an FFmpeg worker thread. The web dashboard displays the keyframe instantly, and seamlessly loads the video clip with HTTP 206 byte-range scrubbing once generated."*

### Q7: "How does the backend handle concurrent operations without database locking?"
- **Model Answer:** *"We use SQLite configured in Write-Ahead Logging mode (`PRAGMA journal_mode=WAL`) via SQLAlchemy 2.0 ORM. In standard rollback journal mode, SQLite locks the entire database during writes. WAL mode separates reads from writes: readers read directly from the main database file while the event ingestion worker writes transactions to a separate WAL log file. This allows our FastAPI dashboard queries to run concurrently without lock contention."*

### Q8: "How does your system prevent alert spam if someone stands in a restricted area for 10 minutes?"
- **Model Answer:** *"We implemented a 30-second sliding-window cooldown deduplication filter in the backend event service. When a potential violation is received for a specific `(camera_id, rule_type, track_id)` combination, the backend verifies whether an incident was logged for that entity within the past 30 seconds. If so, the duplicate payload is acknowledged and dropped, preventing database bloat and alert spamming on the dashboard."*

### Q9: "Why does Rule 06 not report physical speed in kilometers per hour (km/h)?"
- **Model Answer:** *"Our system operates on standard 2D monocular surveillance cameras without 3D LiDAR or multi-camera stereo calibration. Converting 2D pixel displacement to physical real-world speed requires camera lens focal length calibration and planar homography mapping for every specific camera position. Claiming physical km/h speed without physical calibration would be scientifically inaccurate. Instead, Rule 06 measures smoothed 2D pixel-centroid velocity ($\Delta \text{pixels} / \Delta t$) as a reliable heuristic indicator of rapid running."*

### Q10: "What happens if the camera stream disconnects or a video frame is corrupted?"
- **Model Answer:** *"The master pipeline runner wraps frame decoding in defensive exception guards. If a frame is corrupted, OpenCV returns `ret == False`; the pipeline skips the frame, increments a dropped frame counter, and continues without crashing. If an RTSP camera disconnects, the ingestion thread enters an exponential backoff reconnection loop (1s, 2s, 4s... up to 30s) while the frontend displays a clear 'Camera Stream Offline' placeholder card. When the stream recovers, the pipeline automatically resumes."*

### Q11: "What privacy safeguards exist to protect students from surveillance misuse?"
- **Model Answer:** *"Our system incorporates three strict privacy protections: First, our deep learning models perform general object detection (`person`, `phone`, `helmet`); we do not extract facial recognition landmarks or connect to student biometric databases. Second, all data remains strictly within the institutional campus boundary on local network storage; zero video or telemetry data is transmitted to external cloud APIs. Third, all automated outputs are explicitly framed as non-punitive potential events, ensuring no student is ever penalized by an algorithm."*

### Q12: "What did YOU personally implement on this project?"
*(Each member provides their specific, honest, technical answer):*
- **M1 (AI Detection):** *"I curated our 4-class campus dataset, structured the 70/15/15 leak-free split, trained and evaluated our custom YOLOv8 model, conducted confusion matrix error analysis, and authored the `DetectionAdapter` with normalized coordinate clamping."*
- **M2 (Tracking / Rules):** *"I integrated the ByteTrack tracking engine, implemented the 8-state Kalman filtering math, developed the Ray-Casting Point-in-Polygon spatial algorithm, built the temporal dwell accumulators, and implemented the multi-rule evaluation orchestrator."*
- **M3 (Frontend UI):** *"I built the React 18 Single-Page Application using Vite and TailwindCSS, developed the interactive HTML5 Canvas Zone Editor for polygon drawing, implemented the dual-media evidence viewer with frame scrubbing, and built the proctor human-review triage workflow."*
- **M4 (Integration / Backend — Vaibhav):** *"I architected the FastAPI backend services, designed the SQLAlchemy relational database models and Alembic migrations, implemented JWT authentication and RBAC security guards, built the asynchronous FFmpeg evidence clipping worker, and engineered the master pipeline runner integrating all subsystems."*

---

## 5. Pre-Recorded Demonstration Backup Strategy

Live software demonstrations during academic viva defense frequently face external failures (university Wi-Fi dropouts, camera power supply disconnects, or unexpected GPU thermal throttling).

To guarantee a seamless presentation under any circumstances, the team maintains a **Triple-Tier Demonstration Fallback Protocol**:

```
Tier 1: Live Pipeline on Recorded Video ('corridor_test_01.mp4')
                 │ (If GPU or Python environment encounters runtime glitch)
                 ▼
Tier 2: Pre-Populated Database & Mock Server Demonstration (Vite + SQLite)
                 │ (If machine hardware completely fails during defense)
                 ▼
Tier 3: High-Resolution Pre-Recorded Video Repertoire & Slide Deck
```

1. **Tier 1 (Primary Live Demo):** The team executes `python pipeline_runner.py --video data/benchmark_videos/corridor_test_01.mp4` live. The examiner observes detection bounding boxes, tracking trajectories, real-time WebSocket alert dispatch, and interactive proctor review on the web dashboard.
2. **Tier 2 (Database State Fallback):** If local machine ML execution is sluggish on low battery, the backend boots with pre-seeded database records (`surveillance_demo.db`). The team demonstrates the full React dashboard, incident filtering, evidence video scrubbing, and human adjudication instantly.
3. **Tier 3 (Pre-Recorded Video Reel):** A dedicated directory on a USB flash drive contains 6 pre-recorded 30-second screen recordings (one for each rule) capturing the exact terminal execution, alert delivery, and review flow.

---

## 6. Viva Presentation Roles & Speaking Order

During the 15-minute committee project presentation, speaking duties are divided equitably:

| Presentation Segment | Duration | Assigned Speaker | Core Topics Covered |
|---|---|---|---|
| **Introduction & Motivation** | 2.5 min | **Vaibhav (M4)** | Institutional problem statement, project scope, ethical non-punitive philosophy, high-level architecture. |
| **Perception Subsystem (M1)** | 3.0 min | **M1** | YOLOv8 architecture, campus dataset curation, multi-class fine-tuning, mAP@50 evaluation results. |
| **Tracking & Rule Engine (M2)** | 3.0 min | **M2** | ByteTrack Kalman filtering, Ray-Casting spatial math, dwell time persistence, 6 safety rule heuristics. |
| **Frontend & Human Review (M3)**| 3.0 min | **M3** | React SPA dashboard, Canvas Zone Editor, dual-media evidence scrubbing, proctor review workflow. |
| **System Integration & Backend**| 2.5 min | **Vaibhav (M4)** | FastAPI services, SQLite WAL concurrency, asynchronous FFmpeg evidence worker, end-to-end integration. |
| **Live Demonstration & Q&A** | 1.0 min + Q&A| **All Members** | Activating live Walking Skeleton demonstration; each member answers questions on their domain. |
