# Project Context & Authoritative Baseline

**Project Title:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Document ID:** `PROJECT_CONTEXT.md`  
**Status:** Authoritative Baseline (Frozen for Pre-Implementation Planning)  
**Version:** 1.0.0  
**Target Academic Level:** B.Tech Final-Year Major Project  
**Lead Coordinator / Integration Lead:** Vaibhav — M4: Integration / Backend / System Engineer  

---

## 1. Project Overview & Mission

### 1.1 Purpose
The objective of this project is to design and develop an AI-powered automated video surveillance system tailored specifically for educational institution environments (campuses, corridors, examination halls, parking areas, entry/exit gates). The system continuously processes video feeds to identify predefined **potential rule violations**, aggregates relevant visual evidence, and flags incidents to authorized administrators via a centralized web dashboard.

### 1.2 Cardinal System Principle: Human-in-the-Loop
> [!IMPORTANT]
> **The system detects POTENTIAL violations, never definitive guilt.**  
> Under no circumstances does the system execute autonomous disciplinary actions, issue automatic penalties, or label students definitively guilty. Every flagged incident is strictly an evidentiary notification designed to assist authorized institutional personnel. Final judgment, review, and any subsequent action remain solely within the purview of human administrators.

---

## 2. Core End-to-End Pipeline

The end-to-end data and processing flow proceeds sequentially through the following pipeline stages:

```mermaid
flowchart LR
    A["Video Source<br/>(Recorded Video / CCTV)"] --> B["Video Processing<br/>(Frame Ingestion / Slicing)"]
    B --> C["YOLO Object Detection<br/>(person, phone, helmet, etc.)"]
    C --> D["Multi-Object Tracking<br/>(ByteTrack / BoT-SORT)"]
    D --> E["Track History &<br/>Object Association"]
    E --> F["Spatial & Temporal<br/>Analysis"]
    F --> G["Rule Engine<br/>(Stateful Logic Checks)"]
    G --> H["Potential Violation Event<br/>(Incident Packet Trigger)"]
    H --> I["Evidence Generation<br/>(Keyframes / Clip Capture)"]
    I --> J["Backend API Service<br/>(FastAPI Ingestion)"]
    J --> K["Database & Alert Store<br/>(Relational DB / Dispatch)"]
    K --> L["Web Dashboard<br/>(Operator View)"]
    L --> M["Administrator Review<br/>(Human Judgment / Triage)"]
```

### Pipeline Flow Breakdown
1. **Video Ingestion:** Ingests video streams (starting with recorded video test sets).
2. **Video Processing:** Frame decoding, resizing, normalization, and frame dropping/skipping if required.
3. **Object Detection:** Localizes predefined institutional object classes with bounding boxes and confidence scores.
4. **Multi-Object Tracking:** Assigns and maintains consistent spatial-temporal track IDs across consecutive frames.
5. **Track History & Association:** Correlates objects with subjects (e.g., associating a phone with a person track; associating a helmet with a motorcycle/rider track).
6. **Spatial & Temporal Analysis:** Computes trajectory vectors, bounding-box velocities, polygon-zone intersections, dwell times, and proximity metrics.
7. **Rule Engine:** Evaluates stateful conditions against defined campus policies over temporal sliding windows.
8. **Potential Violation Event:** Emits a formal event payload when persistence thresholds are met.
9. **Evidence Generation:** Packages context images, annotated keyframes, and video buffer clips (pre/post violation).
10. **Backend/API:** Receives violation payloads, validates schemas, orchestrates persistence, and manages notifications.
11. **Database / Alerts:** Stores incident metadata, relations, audit logs, and triggers operator notifications.
12. **Web Dashboard:** Surfaces real-time alerts, incident feeds, camera health, and violation query tools.
13. **Administrator Review:** Human-in-the-loop triage interface allowing verified status changes (Confirm / Dismiss / Escalate).

---

## 3. Scope of AI & Detection Rules

### 3.1 Initial Object Classes
The detection module will focus strictly on the following initial object classes:
- `person`
- `phone`
- `helmet`
- `motorcycle`

*Note:* Additional classes (e.g., backpacks, laboratory coats) are out-of-scope for the initial baseline and marked as **[TBD / Future Expansion]**.

### 3.2 Core Rule Categories Under Consideration
The rule engine will evaluate the following campus rule categories:
1. **Restricted-Area Entry:** Unauthorized person presence inside designated polygonal zones (e.g., server rooms, staff-only areas, closed labs, rooftop access).
2. **Mobile-Phone Usage:** Detection of mobile phone use in designated prohibited zones (e.g., examination halls, silent library reading rooms).
3. **Helmet Violation:** Detection of motorcycle riders operating without a helmet within campus premises (association of `person` + `motorcycle` - `helmet`).
4. **Crowd Detection:** Density threshold violations (e.g., clustering of more than $N$ people within a defined perimeter for greater than $T$ seconds).
5. **Line Crossing / Virtual Tripwire:** Tracking movement across forbidden virtual boundaries in specific directional vectors (e.g., wrong-way traffic, perimeter wall crossing).
6. **High-Speed Movement / Running:** Trajectory velocity thresholds indicating potential running in hallways or panic situations.

### 3.3 Temporal & Spatial Reasoning Mandate
> [!NOTE]
> Single-frame detections must **never** trigger a violation event on their own. Rule triggers must employ temporal persistence (e.g., condition sustained across $M$ of $N$ consecutive frames or $> T$ seconds) and spatial containment (bounding box centroids within calibrated polygon zones) to prevent false positives from transient occlusion, detector jitter, or passing gestures.

### 3.4 Pose Estimation Policy
- **Status:** Advanced / Optional feature.
- **Dependency Rule:** Pose estimation is **not** a mandatory dependency of the core pipeline. Core detection, tracking, spatial rules, and human review must function completely without requiring a pose estimation backbone.

---

## 4. Development Strategy & Sequencing

### 4.1 "Thin-Slice" Walking Skeleton
Development must strictly prioritize building **one complete end-to-end rule first** before attempting parallel feature expansion:
$$\text{Video} \longrightarrow \text{Detection} \longrightarrow \text{Tracking} \longrightarrow \text{Rule} \longrightarrow \text{Violation Event} \longrightarrow \text{Evidence} \longrightarrow \text{Database} \longrightarrow \text{Dashboard}$$

*Rationale:* Validates inter-module data contracts, schema compatibility, latency budgets, and end-to-end integration early.

### 4.2 Ingestion Source Progression
1. **Phase 1 (Mandatory Baseline):** Pre-recorded video files (`.mp4`, `.avi`) recorded in representative campus settings.
2. **Phase 2 (Follow-on Milestone):** Live streaming via RTSP / CCTV network feeds, enabled only after the recorded-video pipeline, persistence, and dashboard are stable.

---

## 5. Privacy, Ethics & Data Governance

Educational surveillance requires heightened privacy considerations:
1. **No Facial Recognition:** The system relies strictly on **temporary anonymous track IDs** (e.g., `Track #1042`). No facial biometric matching, facial feature embedding databases, or identity databases will be maintained.
2. **Visual Privacy Measures:** Consideration of automated face-blurring on non-flagged individuals or public views.
3. **Role-Based Access Control (RBAC):** Strict authentication barriers ensuring only designated administrative personnel have access to violation records and evidence files.
4. **Data Retention & Auditability:** Explicit evidence retention limits and immutable audit logging for all review actions performed by administrators.

---

## 6. Team Structure & Module Ownership

The project team consists of 4 members with clear boundaries:

| Module | Role | Assigned Responsibilities |
|---|---|---|
| **M1** | **AI / Detection Engineer** | • Dataset curation, scraping, synthesis, and staging<br>• Data annotation and label verification<br>• YOLO model training, fine-tuning, and hyperparameter tuning<br>• Detection inference pipeline and bounding box output formatting<br>• Model evaluation metrics (mAP@50, mAP@50-95, precision, recall)<br>• Inference speed and model quantization/optimization |
| **M2** | **Tracking / Behavior / Rule Engine Engineer** | • Multi-object tracking integration and tracker parameter tuning<br>• Consistent track ID management and occlusion recovery<br>• Track history buffering and temporal smoothing<br>• Object-to-person and object-to-vehicle association logic<br>• Spatial analysis (polygon containment, IoU overlap, velocity vectors)<br>• Temporal analysis (dwell time counters, sliding window filters)<br>• Rule engine design, zone definitions, and violation event payload dispatch |
| **M3** | **Frontend / Dashboard Engineer** | • Web-based administrative dashboard application<br>• Live / playback monitoring viewport with overlay toggles<br>• Incident feed, violation history table, and search/filter interface<br>• Evidence viewer (synchronized keyframe and video clip playback)<br>• Campus analytics, rule violation heatmaps, and trend charts<br>• Camera management interface and virtual zone/tripwire drawing UI<br>• Administrator review workflow UI (Approve / Dismiss / Note) |
| **M4** | **Integration / Backend / System Engineer (Vaibhav)** | • Repository management, branch protection, and Pull Request reviews<br>• Cross-module integration and schema contract enforcement<br>• Backend application services and REST / WebSocket API design<br>• Relational database schema design, migrations, and ORM integration<br>• Evidence storage management (video clips, thumbnail artifacts)<br>• Alert dispatch pipelines and notification handlers<br>• System-wide authentication, authorization, and RBAC<br>• End-to-end integration testing and automated test harnesses<br>• Demo integration, containerization/packaging, and deployment orchestration |

---

## 7. Technology Stack & Decision Register

In accordance with project guidance, decisions are documented by category without premature technology lock-in:

| Layer / Component | Technology Direction | Status / Notes |
|---|---|---|
| **Core Programming Language** | Python (Backend & Vision Pipeline) | **Finalized** |
| **Computer Vision Engine** | OpenCV | **Finalized** |
| **Object Detection Framework** | YOLO family (e.g., YOLOv8 / YOLOv9 / YOLOv11) | **Direction Finalized** (Exact model size/variant: *[TBD / Decision Required]* based on hardware benchmarks) |
| **Multi-Object Tracking** | ByteTrack or BoT-SORT | **Direction Finalized** (Final selection between ByteTrack and BoT-SORT: *[TBD / Decision Required]* based on tracking benchmark on campus data) |
| **Backend Framework** | FastAPI | **Finalized** (Async capabilities, OpenAPI spec generation, WebSockets support) |
| **Database Engine** | Relational Database (e.g., PostgreSQL or SQLite for prototyping) | **Direction Finalized** (Specific production RDBMS choice: *[TBD / Decision Required]*) |
| **Web Frontend** | Web Application (Modern JS/TS Framework) | **Direction Finalized** (Specific framework: React / Vue / Vanilla: *[TBD / Decision Required]*) |
| **Inter-Process Transport** | In-process queue / Message broker | **[TBD / Decision Required]** (Decide between direct Python multiprocessing, Redis queue, or zero-broker pipeline) |
| **Evidence Storage Format** | File-system directory tree with database URI indexing | **[TBD / Decision Required]** |

---

## 8. Documentation Principles & Downstream Authoring Rules

1. **Adherence to Baseline:** All subsequent documents inside `docs/01_*` through `docs/06_*` must strictly align with the scope, terminology, and pipeline defined in this document.
2. **No Invention of Requirements:** If a requirement, parameter value, or architectural choice is not settled in this document or by consensus, authors must explicitly tag it as **`[TBD / Decision Required]`** rather than inventing arbitrary specs.
3. **Contract Freezing:** Module specifications cannot violate the team boundaries outlined in Section 6 or the pipeline order in Section 2.
4. **Change Management:** Any modification to this baseline must be proposed via an Architecture Decision Record (ADR) logged in `docs/06_TEAM_MANAGEMENT/TECHNICAL_DECISION_LOG.md` and approved by the team with integration sign-off from M4 (Vaibhav).
