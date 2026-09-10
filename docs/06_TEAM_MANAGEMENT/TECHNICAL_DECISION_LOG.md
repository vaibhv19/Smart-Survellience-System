# Architectural Decision Records (ADR Log)

**Project Title:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Document ID:** `TECHNICAL_DECISION_LOG.md`  
**Status:** Authoritative Architecture & Technical Decision Record  
**Version:** 2.0.0  
**Target Horizon:** 12-Week Academic Semester Major Project  
**Integration Lead:** Vaibhav — M4: Integration / Backend / System Engineer  
**Parent Specifications & References:**
- [System Architecture Specification (`SYSTEM_ARCHITECTURE.md`)](../01_PROJECT_PLANNING/SYSTEM_ARCHITECTURE.md)
- [Technology Stack Specification (`TECH_STACK.md`)](../01_PROJECT_PLANNING/TECH_STACK.md)
- [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](../02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md)
- [Collaboration Workflow (`COLLABORATION_WORKFLOW.md`)](COLLABORATION_WORKFLOW.md)

---

## 1. Purpose & Decision-Making Governance

Architecture Decision Records (ADRs) document significant structural, technological, and design choices made across the project lifecycle. They explain not only **what** choice was made, but **why** it was selected over available alternatives, its operational trade-offs, and its impact across the four engineering tracks.

### 1.1 The 7-Step Team Decision-Making Protocol
Major technical choices are never decided casually in private chats or imposed unilaterally:

```
[1. Identify Need] ──▶ [2. Identify Stakeholders] ──▶ [3. Research Alternatives]
                                                              │
[7. Implement] ◀── [6. Update Contracts/Docs] ◀── [5. Record ADR] ◀── [4. Consensus Sync]
```

1. **Identify the Need:** A technical hurdle, performance bottleneck, or interface ambiguity arises requiring an architectural choice.
2. **Identify Affected Members:** Determine which subsystems and team members are impacted.
3. **Research Alternatives:** The proposing member prepares 2 or 3 viable options with pros, cons, and performance trade-offs.
4. **Consensus Discussion:** Discussed at the weekly Saturday sync. If opinions diverge, the team runs an objective benchmark script measuring FPS, memory, or latency.
5. **Record the Decision:** Document the agreed outcome in this ADR log.
6. **Update Dependent Specifications:** Synchronize `TECH_STACK.md`, `MODULE_INTERFACE_CONTRACT.md`, or relevant phase documents.
7. **Implement:** Execute the decision in code via peer-reviewed Pull Requests.

> [!IMPORTANT]
> **Shared Decision Authority:** Vaibhav (M4) coordinates architecture alignment, but **does not possess unilateral veto power** over technological choices. Module owners (M1, M2, M3) hold primary authority over tools and algorithms internal to their domains.

---

## 2. Standard ADR Structure

Every record in this log follows the standard 9-part template:
- **Decision ID:** Unique sequential identifier (e.g. `ADR-001`).
- **Date:** Date of team consensus.
- **Topic:** High-level subject area.
- **Status:** `Accepted` | `Superseded` | `Deprecated`.
- **Affected Members:** Modules impacted (M1, M2, M3, M4).
- **Context & Problem Statement:** What technical challenge prompted this decision?
- **Decision:** The chosen framework, library, format, or policy.
- **Alternatives Considered:** What other options were evaluated and why were they rejected?
- **Consequences & Trade-Offs:** Positive benefits and negative technical costs accepted.

---

## 3. Authoritative Project Decision Records

### Record ADR-001: Selection of YOLOv8 as Primary Detection Architecture
- **Date:** Semester Week 1 Baseline
- **Topic:** Deep Learning Perception Model
- **Status:** **Accepted**
- **Affected Members:** M1 (Owner), M2, M4 (Vaibhav)
- **Context:** The system requires real-time multi-class object detection (`person`, `phone`, `motorcycle`, `helmet`, `no_helmet`) on campus footage under limited student laptop GPU resources.
- **Decision:** Standardize on Ultralytics YOLOv8 (specifically `yolov8n` baseline and `yolov8s` fine-tuned).
- **Alternatives Considered:**
  - *Faster R-CNN (ResNet-50):* Higher theoretical accuracy for small objects, but severely high inference latency ($> 90\text{ms}$ per frame), making real-time multi-camera processing impossible on consumer laptops.
  - *YOLOv5:* Mature and stable, but lacks the anchor-free split-head architecture and improved mAP characteristics of YOLOv8.
  - *SSD-MobileNet:* Very fast, but exhibited poor small-object recall on mobile phones and helmet instances during initial smoke testing.
- **Consequences & Impact:** Achieves $\le 25\text{ms}$ inference latency on NVIDIA RTX laptops; native PyTorch export to ONNX supported; seamlessly unblocks M1 Phase 03 baseline benchmarks.

---

### Record ADR-002: Selection of ByteTrack over DeepSORT for Multi-Object Tracking
- **Date:** Semester Week 1 Baseline
- **Topic:** Multi-Object Tracking Engine
- **Status:** **Accepted**
- **Affected Members:** M2 (Owner), M1, M4 (Vaibhav)
- **Context:** The system must maintain persistent numeric identity assignments (`track_id`) across temporary occlusions and motion blur without dropping frames.
- **Decision:** Adopt ByteTrack utilizing 8-state Kalman filtering and dual-threshold spatial IoU matching.
- **Alternatives Considered:**
  - *DeepSORT:* Industry standard, but requires a secondary deep Re-ID appearance extraction neural network running per bounding box. This added $> 15\text{ms}$ latency and $1.5\text{ GB}$ VRAM overhead, choking low-end GPUs.
  - *Simple Centroid Tracker (Euclidean):* Very fast, but fails catastrophically when students cross paths or walk closely side-by-side.
  - *BoT-SORT:* Highly accurate with camera motion compensation, but unnecessary for fixed static CCTV cameras and heavier than ByteTrack.
- **Consequences & Impact:** ByteTrack associates both high- and low-confidence detections using motion prediction alone; runs at $> 60\text{ FPS}$ on CPU; eliminates GPU memory contention between M1 and M2.

---

### Record ADR-003: SQLite WAL Mode for Local Zero-Configuration Persistence
- **Date:** Semester Week 1 Baseline
- **Topic:** Database Persistence & Deployment Simplicity
- **Status:** **Accepted**
- **Affected Members:** M4 (Owner — Vaibhav), M3
- **Context:** The database must support zero-friction local development and offline evaluator grading while sustaining concurrent read/write transactions from the pipeline runner and REST API.
- **Decision:** Utilize SQLite configured with Write-Ahead Logging (`PRAGMA journal_mode=WAL`) managed via SQLAlchemy 2.0 ORM and Alembic migrations.
- **Alternatives Considered:**
  - *PostgreSQL (Dedicated Docker Container):* Industry standard for production concurrency, but introduces severe setup friction for non-technical evaluators, professors, and teammates lacking Docker.
  - *MongoDB (NoSQL):* Flexible schema, but lacks ACID transactional guarantees and relational foreign key constraints required for violation audit trails.
- **Consequences & Impact:** Zero setup required (single `.db` file); WAL mode permits unlimited concurrent readers while an asynchronous worker thread writes new violations; SQLAlchemy 2.0 models maintain 100% code compatibility with PostgreSQL via `DATABASE_URL` switch if production hosting is required.

---

### Record ADR-004: Two-Phase Asynchronous Evidence Delivery Strategy
- **Date:** Semester Week 1 Baseline
- **Topic:** Real-Time Alert Dispatch & Media Storage
- **Status:** **Accepted**
- **Affected Members:** M4 (Owner — Vaibhav), M3
- **Context:** Encoding a 10-second H.264 MP4 video clip via FFmpeg on student hardware requires 2.0 to 5.0 seconds. Awaiting video generation before firing alerts would severely violate the sub-second situational awareness requirement.
- **Decision:** Implement a **Two-Phase Evidence Strategy**:
  1. *Phase 1 (Instant Keyframe):* Ingestion worker captures and persists high-resolution JPEG keyframe immediately ($\le 150\text{ms}$) and broadcasts `NEW_INCIDENT` over WebSockets with `keyframe_url`.
  2. *Phase 2 (Asynchronous Clip):* FFmpeg clipping job runs in background worker; upon completion, updates database record and dispatches `CLIP_READY` notification.
- **Alternatives Considered:**
  - *Synchronous Video Encoding:* Wait for FFmpeg to finish before emitting the WebSocket alert. Rejected because alerts arrived 5 seconds after the physical violation occurred.
  - *Pure Live Stream Scrubbing (HLS/WebRTC Buffer):* Complex NVR infrastructure required; impractical for a student semester project.
- **Consequences & Impact:** Guarantees sub-second dashboard situational awareness; HTML5 video player gracefully displays a skeleton loader until `CLIP_READY` is received, then enables smooth byte-range scrubbing.

---

### Record ADR-005: Non-Punitive Educational Framing & Ethical Terminology
- **Date:** Semester Week 1 Baseline
- **Topic:** Institutional Ethics, AI Bias & UI Terminology
- **Status:** **Accepted**
- **Affected Members:** All Members (M1, M2, M3, M4)
- **Context:** AI models exhibit probabilistic error rates (false positives). Applying automated punitive labels (*"Guilty"*, *"Offender"*, *"Violation Confirmed"*) in an educational institution violates ethics and student privacy.
- **Decision:** Mandate non-punitive terminology across all code, database columns, UI labels, and presentations:
  - Events are strictly designated as **`"Potential Violations / Requires Review"`**.
  - Initial database status is always **`"PENDING_REVIEW"`**.
  - Authorized human proctors are the sole arbiters capable of marking an incident **`"CONFIRMED"`** or **`"DISMISSED"`**.
  - Facial recognition is strictly excluded.
- **Alternatives Considered:**
  - *Automated Disciplinary Flagging:* Rejected as ethically indefensible and legally non-compliant for educational institutions.
- **Consequences & Impact:** Protects students against algorithmic false accusations; creates an auditable human-in-the-loop review workflow praised by institutional evaluation committees.

---

### Record ADR-006: React 18 + Vite + TailwindCSS for Single-Page Application
- **Date:** Semester Week 1 Baseline
- **Topic:** Frontend Web Architecture
- **Status:** **Accepted**
- **Affected Members:** M3 (Owner), M4 (Vaibhav)
- **Context:** The administrative dashboard requires sub-second reactive updates, real-time WebSocket toast alerts, interactive HTML5 canvas drawing, and high performance across multiple browser resolutions.
- **Decision:** Build a Single-Page Application (SPA) utilizing React 18, TypeScript, Vite, TailwindCSS, and Lucide React icons.
- **Alternatives Considered:**
  - *Next.js (SSR):* Powerful, but Server-Side Rendering introduces unnecessary architectural complexity and server runtime dependencies for an internal control-room dashboard.
  - *Streamlit / Gradio:* Rapid prototyping tools, but lack the fine-grained DOM control required for interactive canvas polygon drawing, complex CSS layouts, and native HTML5 video player frame stepping.
  - *Plain HTML/JS (Vanilla):* High maintenance burden; lacks component modularity and reactive state management for WebSocket streams.
- **Consequences & Impact:** Vite delivers lightning-fast HMR and optimized production static bundles (`dist/`); TailwindCSS enforces consistent design tokens without CSS specificity conflicts; fully decoupled from backend via `mockApi.ts`.

---

### Record ADR-007: Image-Space Pixel Velocity for Movement Detection
- **Date:** Semester Week 2 Integration Sync
- **Topic:** Rule 06 (Rapid Movement / Running) Algorithm
- **Status:** **Accepted**
- **Affected Members:** M2 (Owner), M1, M4 (Vaibhav)
- **Context:** Rule 06 aims to flag individuals running down sensitive academic corridors. However, standard monocular CCTV cameras lack 3D depth sensors or calibrated radar.
- **Decision:** Measure rapid movement strictly via **smoothed 2D pixel-centroid displacement over time** ($\Delta \text{pixels} / \Delta t$) exceeding a camera-specific threshold. Prohibit claims of physical real-world metric speed (e.g. km/h).
- **Alternatives Considered:**
  - *Homography-Based Metric Speed Calculation:* Requires manual ground-plane calibration markers (e.g. measuring floor tiles) for every camera installation; prone to severe distortion on non-planar surfaces.
  - *Optical Flow (Farneback):* Extremely heavy CPU/GPU computation ($> 40\text{ms}$ per frame); impractical alongside YOLO and ByteTrack.
- **Consequences & Impact:** Computationally trivial ($\le 0.5\text{ms}$ vector arithmetic); provides a reliable qualitative indicator of rapid movement; maintains 100% academic defensibility during viva examination by avoiding unverified physical speed claims.

---

### Record ADR-008: Strict Normalized Coordinate System $[0.0, 1.0]$
- **Date:** Semester Week 1 Baseline
- **Topic:** Coordinate System Uniformity Across Perception, Rules, and UI
- **Status:** **Accepted**
- **Affected Members:** All Members (M1, M2, M3, M4)
- **Context:** Cameras stream in various native resolutions ($1920 \times 1080$, $1280 \times 720$, $640 \times 480$). Transmitting raw absolute pixel coordinates across module boundaries caused severe scaling bugs when viewing streams on different browser displays.
- **Decision:** Enforce normalized floating-point coordinates in the range $[0.0, 1.0]$ across all bounding boxes, polygon zone vertices, and tripwire lines.
  - Conversion: $x_{norm} = x_{pixel} / W_{frame}$, $y_{norm} = y_{pixel} / H_{frame}$.
- **Alternatives Considered:**
  - *Native Pixel Coordinates:* Rejected due to fragile coupling to specific video sensor dimensions.
- **Consequences & Impact:** Polygons drawn on an $800 \times 450$ canvas preview apply seamlessly to a $1920 \times 1080$ camera stream without recalculation; eliminated an entire class of coordinate transposition bugs.

---

### Record ADR-009: Decoupled Typed Mock Harness for Independent Track Development
- **Date:** Semester Week 1 Baseline
- **Topic:** Development Parallelization & Velocity
- **Status:** **Accepted**
- **Affected Members:** All Members (M1, M2, M3, M4)
- **Context:** In a 4-person student team, serial waterfall development (M2 waiting for M1; M4 waiting for M2; M3 waiting for M4) would cause catastrophic project delivery delays.
- **Decision:** Mandate that each upstream provider build and commit a typed mock generator during Week 1:
  - M1 provides `mock_detection_generator()` and precomputed JSON streams for M2.
  - M2 provides `generate_mock_violation()` for M4.
  - M4 provides typed OpenAPI schemas and M3 builds `mockApi.ts` mirroring all REST and WebSocket contracts.
- **Alternatives Considered:**
  - *Sequential Waterfall Development:* Build perception first, then tracking, then backend, then UI. Rejected as impossible within a 12-week semester.
- **Consequences & Impact:** All 4 team members begin active coding simultaneously on Day 1; eliminates idle waiting; allows frontend and backend to achieve high polish weeks before final ML weights are trained.
