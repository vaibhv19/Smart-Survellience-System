# Team Technical Responsibilities & Collaboration Framework

**Project Title:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Document ID:** `TEAM_RESPONSIBILITY.md`  
**Status:** Authoritative Work Allocation  
**Version:** 2.0.0  
**Target Audience:** Entire Engineering Team (M1, M2, M3, M4)  
**Parent Context References:** [Project Context (`PROJECT_CONTEXT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/PROJECT_CONTEXT.md), [Product Requirements Document (`PRD.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/01_PROJECT_PLANNING/PRD.md), [System Architecture Specification (`SYSTEM_ARCHITECTURE.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/01_PROJECT_PLANNING/SYSTEM_ARCHITECTURE.md), [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md)  

---

## 1. Team Structure & Operating Philosophy

The project engineering team comprises four technical members working as collaborative peers:

- **M1 — AI / Detection Engineer**
- **M2 — Tracking / Behavior / Rule Engine Engineer**
- **M3 — Frontend / Dashboard Engineer**
- **M4 — Integration / Backend / System Engineer (Vaibhav)**

### 1.1 Peer Collaboration Model (No Hierarchical Authority)
> [!IMPORTANT]
> **Equal Peer Partnership:** M4 is **not** an authoritative manager or supervisor over M1, M2, or M3. M4’s role regarding repository management and integration coordination is an operational responsibility to ensure cross-module compatibility, not an administrative hierarchy. Every member is an equal technical stakeholder who owns their domain and participates fully in architectural decisions.

### 1.2 The Core Ownership Principle
> **“Ownership means responsibility for implementation and delivery, not isolation.”**  
> Owning a module means driving its design, writing its code, authoring its unit tests, and delivering it against agreed interface contracts. It does not mean working in secrecy or rejecting assistance. Team members must review each other's code, communicate early about interface needs, and help unblock one another without silently taking over another member's domain.

---

## 2. Module 1: AI / Detection Engineer (M1)

### 2.1 Mission & Ownership Scope
M1 owns the machine learning vision foundation of the project: sourcing, annotating, and curating surveillance datasets; training and fine-tuning YOLO object detectors; evaluating model metrics; and exporting optimized inference adapters that output standardized, normalized bounding box streams.

### 2.2 Primary Responsibilities
- **Data Engineering:** Design and execute the campus video collection strategy; format public benchmarks (COCO subsets, Open Images, Roboflow); perform dataset quality scans (removing corrupted images, invalid annotations, and duplicate frames).
- **Annotation Standards:** Curate ground-truth bounding box labels adhering strictly to YOLO normalized format for all 4 target classes:
  - `person`
  - `phone`
  - `helmet`
  - `motorcycle`
- **Model Training & Optimization:** Train and fine-tune YOLO models (YOLOv8s / YOLOv11s baseline); tune hyperparameters (learning rate, mosaic augmentation, anchor box scaling); evaluate quantization options (FP16 vs. INT8).
- **Quantitative Model Evaluation:** Generate academic evaluation artifacts: mAP@50, mAP@50-95, precision-recall curves, confusion matrices, and inference latency benchmarks across available GPU and CPU hardware.
- **Inference Adapter Delivery:** Package a clean Python inference wrapper (`detect_frame(frame) -> DetectionBatch`) conforming strictly to Contract 1 of [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md).
- **Mock Provider:** Provide and maintain `mock_detection_generator()` so that M2 can develop tracking and rule logic without waiting for model training to finish.

### 2.3 What M1 Explicitly Does Not Own
- Does **NOT** implement multi-object tracking, Kalman filters, or persistent track ID assignment (owned by M2).
- Does **NOT** implement spatial containment (point-in-polygon), tripwire crossing, or violation decision state machines (owned by M2).
- Does **NOT** build web UI components or dashboards (owned by M3).
- Does **NOT** build database schemas, REST APIs, or FFmpeg video clip generators (owned by M4).
- Does **NOT** define the human-review workflow or administrative triage actions (owned by M3/M4).

### 2.4 Exact Handoff Package (M1 $\rightarrow$ M2/M4)
M1 delivers to M2 and M4:
1. **Detection Stream (Contract 1):** A validated `DetectionBatch` containing:
   - `camera_id`: string
   - `frame_index`: integer
   - `pts_timestamp_ms`: float
   - `detections`: array of objects containing `class_name` (`person`, `phone`, `helmet`, `motorcycle`), `confidence` (`0.0` to `1.0`), and normalized coordinates `bbox_normalized: [x1, y1, x2, y2]`.
2. **Model Weights & Metadata:** Published `best.pt` checkpoint accompanied by `model_metadata.json` documenting exact mAP metrics, recommended class confidence thresholds, and known limitations (e.g., detection drop rates on phones at distances $>8\text{ meters}$).

---

## 3. Module 2: Tracking / Behavior / Rule Engine Engineer (M2)

### 3.1 Mission & Ownership Scope
M2 owns the temporal, spatial, and behavioral reasoning engine: maintaining continuous object identities across frames, calculating kinematic movement, computing multi-class entity associations, evaluating configurable campus safety rules, and generating structured potential violation events.

### 3.2 Primary Responsibilities
- **Multi-Object Tracking:** Integrate and tune ByteTrack (or BoT-SORT) to maintain consistent numeric `track_id` assignments across occlusions and detector dropouts.
- **Track History & Memory:** Build rolling trajectory queues storing historical centroids, bounding box dimensions, and smoothed velocities over temporal sliding windows ($K \approx 90$ frames).
- **Multi-Class Association Heuristics:** Implement unambiguous, greedy spatial association logic:
  - *Person-Phone:* Associate a `phone` detection with the single `person` track having the highest IoU overlap within the upper 60% of the person's bounding box.
  - *Rider-Motorcycle-Helmet:* Associate a `person` with a `motorcycle` (IoU $\ge 0.35$), designate the primary rider, and evaluate the presence of an associated `helmet` detection in the rider's Head Region of Interest (top 25% of the bounding box).
- **Spatial Geometry Analysis:** Implement Point-in-Polygon containment tests for arbitrary $N$-point zones and vector cross-product tripwire line crossing using normalized coordinates `[0.0, 1.0]`.
- **Temporal Persistence State Machines:** Build persistence filters enforcing dwell times ($T_{\text{dwell}}$) and $M$-of-$N$ sliding window temporal filters using Video Presentation Timestamps (`pts_timestamp_ms`).
- **Rule Evaluators (6 Core Rules):**
  1. `RESTRICTED_AREA` (Primary Core Rule)
  2. `HELMET_VIOLATION` (Primary Core Rule)
  3. `PHONE_USAGE` (Secondary Rule)
  4. `CROWD_DENSITY` (Secondary Rule)
  5. `LINE_CROSSING` (Secondary Rule)
  6. `HIGH_SPEED_MOVEMENT` (Secondary Rule)
- **Potential Violation Formulation:** Formulate validated `PotentialViolationPayload` events (Contract 5) complete with spatial context, bounding boxes, and behavior metadata.
- **Mock Provider:** Provide and maintain `generate_mock_violation()` allowing M4 to build backend persistence and alert streaming without waiting for tracking algorithms.

### 3.3 What M2 Explicitly Does Not Own
- Does **NOT** collect datasets or train/fine-tune YOLO neural network weights (owned by M1).
- Does **NOT** build web UI dashboards, video players, or canvas drawing tools (owned by M3).
- Does **NOT** manage database connections, write SQL queries, or design ORM schemas (owned by M4).
- Does **NOT** manage user authentication, JWT tokens, or RBAC security guards (owned by M4).
- Does **NOT** transcode H.264 video clips or manage physical storage directories (owned by M4).
- Does **NOT** declare definitive student guilt—outputs are strictly *potential violations*.

### 3.4 Exact Handoff Package (M2 $\rightarrow$ M4)
M2 receives `DetectionBatch` from M1 and rule configurations from M4, and delivers to M4:
- **Potential Violation Event (Contract 5):** A validated payload containing:
  - `violation_id`: UUIDv4 string generated at trigger moment.
  - `camera_id`: string
  - `rule_id`: string
  - `rule_type`: string enum
  - `severity`: `'LOW'` | `'MEDIUM'` | `'HIGH'`
  - `review_status`: `'PENDING_REVIEW'`
  - `primary_track_id`: integer
  - `trigger_frame_index`: integer
  - `trigger_pts_ms`: float
  - `confidence_score`: float
  - `spatial_context`: zone ID, normalized trigger coordinates, bounding box
  - `behavior_metadata`: dwell time, associated classes, associated track IDs, contextual notes.

---

## 4. Module 3: Frontend / Dashboard Engineer (M3)

### 4.1 Mission & Ownership Scope
M3 owns the human-in-the-loop application experience: architecting a modern, responsive web dashboard (React + Vite) that provides real-time situational awareness, synchronized multi-media evidence review, interactive zone geometry drawing, and auditable triage workflows.

### 4.2 Primary Responsibilities
- **Web Application Architecture:** Build a Single-Page Application (SPA) using React 18+ and Vite, with clean modular component trees, custom hooks, and state management.
- **View Implementations:**
  - `Login View`: Secure authentication form with error handling and token persistence.
  - `Main Dashboard`: KPI summary cards (total violations, pending reviews, active cameras) and animated live alert feed.
  - `Live Monitoring`: Responsive camera grid with toggleable overlays (bounding boxes, zones, tripwires).
  - `Violation History`: Paginated table with multi-criteria filters (rule type, status, camera, date range) and search.
  - `Evidence Inspection Workspace`: Side-by-side view pairing the static annotated keyframe with a custom HTML5 video player (scrubbing timeline, play/pause, frame-stepping) and incident telemetry panel.
  - `Analytics View`: Visual trend charts (incidents by rule type, false positive ratios, camera breakdown).
  - `Rule Configuration View`: Interactive HTML5 Canvas / SVG tool allowing administrators to click and drag polygon vertices directly over camera snapshot JPEGs.
  - `Camera Management View`: Camera stream status list and source health indicators.
- **WebSocket Alert Client:** Resilient WebSocket subscriber to `/ws/alerts`, dynamically handling `NEW_INCIDENT` alerts and `CLIP_READY` status updates without full page reloads.
- **Human-in-the-Loop Triage UX:** Build the action bar enabling administrators to inspect evidence, select review statuses (`CONFIRMED`, `DISMISSED`, `UNDER_INVESTIGATION`), input mandatory review notes, and submit updates via REST API.
- **UI State Rigor:** Implement comprehensive loading skeletons, empty states, and error banners across all views.

### 4.3 What M3 Explicitly Does Not Own
- Does **NOT** train or execute deep learning models (owned by M1).
- Does **NOT** execute multi-object tracking or spatial/temporal rule algorithms (owned by M2).
- Does **NOT** design database tables, write SQL migrations, or manage database connections (owned by M4).
- Does **NOT** implement backend business logic, JWT issuance, or video transcoding (owned by M4).
- Does **NOT** couple directly to Python code—interacts strictly through HTTP REST and WebSocket APIs.

### 4.4 Boundary Between M3 and M4
- **M4 provides:** Documented REST endpoints (JSON), authenticated video/image streaming with byte-range support, and WebSocket push channels.
- **M3 provides:** The client-side visual components that render data, capture user triage input, and dispatch structured requests back to M4.

---

## 5. Module 4: Integration / Backend / System Engineer (Vaibhav — M4)

### 5.1 Mission & Ownership Scope
M4 (owned by Vaibhav) owns the central backend infrastructure, database persistence, evidence compilation, inter-module pipeline runner, and system-level coordination. M4 ensures that M1's detections, M2's rules, and M3's dashboard converge into a unified, crash-resilient application.

### 5.2 Primary Responsibilities
- **Backend Application Services:** Architect and maintain the FastAPI application, dependency injection, CORS middleware, and asynchronous background worker loops.
- **Relational Database Management:** Design SQLAlchemy ORM models, migrations, indexes, and session lifecycles (SQLite with WAL mode / PostgreSQL ready) for `users`, `cameras`, `rule_configurations`, `violations`, `evidence`, and `review_audit_logs`.
- **Evidence Compilation Subsystem:** Slices the rolling raw frame buffer upon receiving a `PotentialViolationPayload`, renders annotated keyframes (`.jpg`), and orchestrates FFmpeg (`imageio-ffmpeg`) transcoding to produce web-compatible H.264 `.mp4` video clips with FastStart (`-movflags +faststart`).
- **Real-Time Alert Dispatch:** Maintain active client WebSocket connections and broadcast incoming incidents and video-ready notifications to the frontend.
- **Security & RBAC:** Implement JWT authentication, bcrypt password hashing, and role-based endpoint guards (`ADMIN`, `OPERATOR`).
- **Master Pipeline Integration Runner:** Build the master execution loop (`pipeline_runner.py`) that wires video ingestion (M1), tracking/rules (M2), frame buffering (M4), and database storage (M4) into a cohesive runtime.
- **System-Level Testing Harness:** Build and maintain end-to-end integration test suites verifying data flow from mock video feeds to database records and REST responses.
- **Repository & PR Coordination:** Enforce branch naming rules, coordinate Pull Request reviews, resolve merge conflicts, and ensure interface contract compliance across all branches.

### 5.3 What M4 Explicitly Does Not Own (Anti-Overload Protection)
> [!IMPORTANT]
> **No Rescue Implementation:** M4 must **NOT** become responsible for implementing another member's core module simply because integration is complex or a deadline is approaching.
> - M4 does **NOT** curate datasets or train YOLO models (M1’s domain).
> - M4 does **NOT** write tracking heuristics, polygon math, or rule state machines (M2’s domain).
> - M4 does **NOT** build React UI components or canvas drawing tools (M3’s domain).
>
> If another member's subsystem is delayed, M4’s responsibility is to provide **mock stubs, adapter interfaces, and diagnostic logging** to isolate the issue—not to write the module on their behalf. The assigned member remains fully responsible for their deliverable.

---

## 6. Comprehensive Cross-Member Responsibility Matrix

The following matrix categorizes involvement across all project areas:
- **Primary Owner (P):** The single engineer responsible for designing, coding, testing, and delivering the component.
- **Supporting Member (S):** Provides essential algorithms, schemas, or helper code to assist the primary owner.
- **Reviewer / Consumer (R):** Consumes the component's output, reviews related Pull Requests, and validates interface compatibility.

| Technical Subsystem / Task Area | M1 (AI) | M2 (Rules) | M3 (Frontend) | M4 (Integration/Backend — Vaibhav) |
|---|:---:|:---:|:---:|:---:|
| **Dataset Collection & Cleaning** | **P** | R | R | R |
| **Annotation & Label Quality** | **P** | R | - | R |
| **YOLO Model Training & Fine-Tuning** | **P** | S | - | R |
| **Model Evaluation Metrics (mAP, PR Curves)** | **P** | R | - | R |
| **Inference Adapter & DetectionBatch Output** | **P** | R | - | S |
| **Multi-Object Tracking (ByteTrack) Engine** | S | **P** | - | R |
| **Track History Buffer & Kinematics** | - | **P** | - | R |
| **Multi-Class Spatial Association (Phone/Helmet)**| S | **P** | - | R |
| **Spatial Polygon & Tripwire Testing** | - | **P** | R | R |
| **Temporal State Machine & Rule Engine** | - | **P** | - | R |
| **Potential Violation Event Formulation** | - | **P** | - | R |
| **Rolling Frame Buffer Orchestration** | S | S | - | **P** |
| **Keyframe Annotation & Image Saving** | - | S | R | **P** |
| **FFmpeg H.264 Video Clip Transcoding** | - | - | R | **P** |
| **FastAPI REST Endpoints & Route Handlers** | - | - | R | **P** |
| **WebSocket Real-Time Broadcast Service** | - | - | R | **P** |
| **Database Schema, Migrations & ORM** | - | - | R | **P** |
| **JWT Authentication & RBAC Guards** | - | - | R | **P** |
| **Frontend SPA Architecture (React + Vite)** | - | - | **P** | R |
| **Main Dashboard & Alert Feed UI** | - | - | **P** | R |
| **Evidence Inspection Video Player UI** | - | - | **P** | R |
| **Interactive Canvas Zone Drawing Tool** | - | S | **P** | R |
| **Master Pipeline Runner (`pipeline_runner.py`)** | S | S | - | **P** |
| **End-to-End System Testing Harness** | S | S | S | **P** |
| **Git Repository, Branching & PR Reviews** | S | S | S | **P** |

---

## 7. Input $\rightarrow$ Output Handoff Chain

```
               Forward Pipeline (Vision & Alerts)
┌─────────────────────────────────────────────────────────────┐
│ M1: Video File ──▶ Ingestion & YOLO Inference               │
└──────────────────────────────┬──────────────────────────────┘
                               │ DetectionBatch (Contract 1)
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ M2: ByteTrack ──▶ Spatial/Temporal Logic ──▶ Rule Engine    │
└──────────────────────────────┬──────────────────────────────┘
                               │ PotentialViolationPayload (Contract 5)
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ M4: Frame Buffer Slicing ──▶ FFmpeg ──▶ DB ──▶ WebSockets   │
└──────────────────────────────┬──────────────────────────────┘
                               │ REST JSON & WebSocket Stream (Contract 7)
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ M3: Dashboard Feed ──▶ Evidence Player ──▶ Human Review     │
└─────────────────────────────────────────────────────────────┘

            Reverse Configuration Flow (Zones & Rules)
┌─────────────────────────────────────────────────────────────┐
│ M3: Admin draws polygon on canvas overlay                   │
└──────────────────────────────┬──────────────────────────────┘
                               │ POST /api/v1/rules/zones (Normalized Vertices)
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ M4: Validates coordinates & saves to SQLite Database        │
└──────────────────────────────┬──────────────────────────────┘
                               │ Reloads RuleConfiguration into memory
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ M2: Updates active spatial polygon registry dynamically     │
└─────────────────────────────────────────────────────────────┘
```

---

## 8. Shared Responsibilities Across All Four Members

Regardless of assigned module, every member shares the following non-negotiable responsibilities:
1. **Unit Testing Ownership:** Every member must write comprehensive unit and mock tests for their own components (minimum 80% coverage on core logic).
2. **Clean Code & Git Discipline:** Follow conventional commits (`feat:`, `fix:`, `test:`, `docs:`), work in dedicated feature branches (`feature/mX-...`), and submit PRs with clear test evidence.
3. **Peer Code Reviews:** Review PRs from other members promptly (within 24 hours).
4. **Early Blocker Escalation:** Immediately notify the team if an interface contract cannot be met or if external blockers arise.
5. **End-to-End System Fluency:** Every member must understand the complete system architecture, data flow, and ethical foundation sufficiently to explain, defend, and demonstrate the project during final university viva evaluations.
6. **Academic Viva Preparation:** Assist in collating diagrams, training charts, screenshots, and evaluation tables for the project report and slide deck.

---

## 9. Decision-Making & Conflict Resolution Model

To maintain engineering velocity while honoring the peer partnership model:

```mermaid
flowchart TD
    D1["Technical Decision Arises"] --> C1{"Decision Scope?"}
    
    C1 -->|"Internal to Module"| M_OWN["Module Owner Proposes & Implements<br/>(Informs team via PR)"]
    C1 -->|"Cross-Module Boundary (e.g. M1-M2, M3-M4)"| TWO_M["Affected Members Meet & Agree<br/>(M4 verifies compatibility)"]
    C1 -->|"System Architecture / Tech Stack (All members)"| ALL_M["Full Team Technical Discussion<br/>(Consensus sought)"]
    
    ALL_M --> DIS{"Consensus Reached?"}
    DIS -->|"Yes"| LOG["Record in Technical Decision Log<br/>(docs/06_TEAM_MANAGEMENT/)"]
    DIS -->|"No / Disagreement"| PROTO["Evidence & Prototype Test<br/>(Build simple benchmark script)"]
    PROTO --> EVAL["Evaluate Benchmark Data<br/>(Select objectively superior option)"]
    EVAL --> LOG
```

### Decision Rules
- **No Unilateral Contract Alterations:** No member may alter an interface contract schema (`MODULE_INTERFACE_CONTRACT.md`) without explicit written agreement from the consuming/producing member.
- **Evidence-Based Resolution:** When two members disagree on an architectural approach (e.g., ByteTrack vs. BoT-SORT, or SQLite vs. PostgreSQL), the decision must be resolved by running a concrete benchmark test measuring FPS, accuracy, or latency, rather than subjective debate.
- **Formal Decision Logging:** Any approved architectural deviation must be recorded in `docs/06_TEAM_MANAGEMENT/TECHNICAL_DECISION_LOG.md`.

---

## 10. Backup & Fallback Ownership Protocol

If a member becomes temporarily unavailable (illness, exams) or a module experiences technical delays:
1. **Mock Interface Decoupling:** Downstream members immediately switch to the existing mock generators (`mock_detection_generator()`, `generate_mock_violation()`, or mock REST servers) to continue development without stalling.
2. **Temporary Pairing:** Another member may pair-program to help debug specific blockers, but core authorship remains with the assigned owner.
3. **Scope Fallback Hierarchy:** If a deliverable cannot be completed before an academic milestone, the team activates the approved fallback:
   - *If M1 is delayed:* Use off-the-shelf COCO YOLOv8 weights (which detect `person` and `motorcycle` out-of-the-box) for end-to-end testing while custom training continues.
   - *If M2 is delayed on complex rules:* Fall back to evaluating strictly **Rule 1 (Restricted Area)**, deferring composite rules.
   - *If M3 is delayed on complex views:* Focus strictly on the **Evidence Viewer and Incident Feed**, deferring the interactive zone drawing canvas.
4. **Permanent Reassignment:** A module or feature may only be permanently reassigned to another member through an **unanimous 4-member team agreement** recorded in the project log.

---

## 11. Documentation Governance Rule

Every member is responsible for authoring and maintaining the technical documentation for their assigned module:
- **M1:** Author [Dataset & Data Plan (`DATASET_AND_DATA_PLAN.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/DATASET_AND_DATA_PLAN.md) and [M1 — AI Detection (`M1_AI_DETECTION.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/03_WORK_SPLIT/M1_AI_DETECTION.md).
- **M2:** Author [AI Tracking Rules Specification (`AI_TRACKING_RULES_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/AI_TRACKING_RULES_SPEC.md) and [M2 — Tracking Rules (`M2_TRACKING_RULES.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/03_WORK_SPLIT/M2_TRACKING_RULES.md).
- **M3:** Author [Frontend Specification (`FRONTEND_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/FRONTEND_SPEC.md) and [M3 — Frontend (`M3_FRONTEND.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/03_WORK_SPLIT/M3_FRONTEND.md).
- **M4:** Author [Database Schema Specification (`DATABASE_SCHEMA.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/DATABASE_SCHEMA.md), [Backend API Specification (`BACKEND_API_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md), [Evidence & Alerting Specification (`EVIDENCE_ALERTING_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/EVIDENCE_ALERTING_SPEC.md), and [M4 — Integration & Backend (`M4_INTEGRATION_BACKEND.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/03_WORK_SPLIT/M4_INTEGRATION_BACKEND.md).

No single individual is the "designated documenter." Technical documentation is authored directly by the engineer who designs and implements the code to prevent knowledge silos.
