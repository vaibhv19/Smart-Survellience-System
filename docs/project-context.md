# Project Context & Authoritative Baseline

> [!NOTE]
> Solo demo build, see [DEMO_SCOPE.md](DEMO_SCOPE.md). Sections below describe the full-scope design; deferred items are marked [DEFERRED].

**Project:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions
**Level:** B.Tech Final-Year Major Project
**Integration Lead:** Vaibhav — M4: Integration / Backend / System Engineer

---

## 1. What This Project Does

This project builds an AI-powered video surveillance system for educational campuses (corridors, exam halls, parking areas, entry/exit gates). The system watches video feeds, detects potential rule violations, collects visual evidence, and flags incidents to campus administrators through a web dashboard.

### The Cardinal Rule: Human-in-the-Loop
> [!IMPORTANT]
> **The system detects POTENTIAL violations, never definitive guilt.**
> The system never issues automatic penalties or labels anyone guilty. Every flagged incident is a notification to help authorized staff. Final judgment and any action are always made by a human administrator.

---

## 2. Core Pipeline

The system processes data through this sequence:

```mermaid
flowchart LR
    A["Video Source<br/>(Recorded Video / CCTV)"] --> B["Video Processing<br/>(Frame Ingestion / Slicing)"]
    B --> C["YOLO Object Detection<br/>(person, helmet, motorcycle, vehicle, smoking cue)"]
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

### Pipeline Steps Explained
1. **Video Ingestion** — Reads video streams (starting with pre-recorded files).
2. **Frame Processing** — Decodes frames, resizes, normalizes, and drops frames if needed.
3. **Object Detection** — Finds objects (people, helmets, motorcycles, vehicles, smoking cues) with bounding boxes and confidence scores.
4. **Tracking** — Assigns consistent track IDs to objects across consecutive frames.
5. **Association** — Links related objects (e.g., smoking cue → person, helmet absence → motorcycle rider, vehicle → parking zone).
6. **Spatial & Temporal Analysis** — Computes trajectories, zone intersections, dwell times, and proximity.
7. **Rule Engine** — Checks stateful conditions against campus policies over time windows.
8. **Violation Event** — Emits a formal event when persistence thresholds are met.
9. **Evidence Generation** — Packages keyframes and short video clips as proof.
10. **Backend/API** — Receives violation payloads, validates them, and stores in database.
11. **Database/Alerts** — Stores incident metadata and triggers operator notifications.
12. **Dashboard** — Shows real-time alerts, incident feeds, camera status, and search tools.
13. **Administrator Review** — Human triage interface for confirming, dismissing, or escalating incidents.

---

## 3. What the AI Detects

### 3.1 Target Object Classes
The detection model looks for:
- `person`
- `helmet` `[DEFERRED / OPTIONAL — manual weights]`
- `motorcycle`
- `vehicle` (cars, vans, trucks)
- `smoking_cue` / `cigarette` `[DEFERRED]`

*Additional classes (backpacks, lab coats, etc.) are out-of-scope for the core baseline.*

### 3.2 Core Violations (4 Rules)
1. **Smoking — HIGH** `[DEFERRED]` — Detects smoking behavior associated with a person in prohibited zones, confirmed over time.
2. **Helmet Violation — HIGH** `[DEFERRED / OPTIONAL]` — Detects motorcycle riders without a helmet (person + motorcycle, no helmet; requires manual helmet weights).
3. **Restricted-Area Entry — MEDIUM** — Detects unauthorized people inside restricted zones (server rooms, staff areas, closed labs) who stay beyond a dwell time threshold.
4. **No-Parking — LOW/MEDIUM** — Detects vehicles or motorcycles parked in restricted zones (fire lanes, no-parking areas) beyond a time threshold.

*Stretch rules (line crossing, rapid movement) and future concepts (phone detection, overcrowding) are non-core and optional `[DEFERRED]`.*

### 3.3 No Single-Frame Triggers
> [!NOTE]
> A single frame can never trigger a violation on its own. Rules require **temporal persistence** (condition sustained across multiple frames or seconds) and **spatial containment** (object centroid inside a defined polygon zone). This prevents false alarms from detector jitter, brief occlusions, or passing gestures.

### 3.4 Pose Estimation
- **Status:** Optional / advanced feature.
- The core pipeline must work completely without pose estimation.

---

## 4. Development Strategy

### 4.1 "Walking Skeleton" First
Build **one complete end-to-end rule** before adding more rules:

$$\text{Video} \longrightarrow \text{Detection} \longrightarrow \text{Tracking} \longrightarrow \text{Rule} \longrightarrow \text{Violation Event} \longrightarrow \text{Evidence} \longrightarrow \text{Database} \longrightarrow \text{Dashboard}$$

This validates that all module contracts, data formats, and integrations work before expanding scope.

### 4.2 Video Source Progression
1. **Phase 1 (Baseline):** Pre-recorded campus video files (`.mp4`, `.avi`).
2. **Phase 2 (Later):** Live RTSP/CCTV feeds `[DEFERRED]` — only after the recorded-video pipeline is stable.

---

## 5. Privacy & Ethics

1. **No Facial Recognition** — The system uses temporary anonymous track IDs (e.g., `Track #1042`). No face databases or biometric matching.
2. **Visual Privacy** — Optional face-blurring for non-flagged individuals `[DEFERRED]`.
3. **Access Control (RBAC)** — Only authorized personnel can view violation records and evidence.
4. **Data Retention** — Configurable evidence retention limits with immutable audit logging for all review actions.

---

## 6. Team Structure

| Module | Role | Key Responsibilities |
|---|---|---|
| **M1** | **AI / Detection Engineer** | Dataset curation, YOLO training/fine-tuning, inference pipeline, model evaluation (mAP@50, precision, recall), model optimization |
| **M2** | **Tracking / Behavior / Rule Engine Engineer** | Multi-object tracking, track ID management, object association, spatial analysis (polygon containment, IoU), temporal analysis (dwell timers), rule engine design, violation event dispatch |
| **M3** | **Frontend / Dashboard Engineer** | Web dashboard, live monitoring, incident feed, evidence viewer, analytics, camera management UI, zone drawing, human review workflow |
| **M4** | **Integration / Backend / System Engineer (Vaibhav)** | Repo management, cross-module integration, FastAPI backend, database schema, evidence storage, alert dispatch, authentication/RBAC, E2E testing, deployment |

---

## 7. Technology Stack

| Component | Technology | Status |
|---|---|---|
| **Language (Backend/AI)** | Python 3.10+ | Finalized |
| **Computer Vision** | OpenCV | Finalized |
| **Object Detection** | YOLO family (YOLOv8 pretrained COCO for demo; custom fine-tuning `[DEFERRED]`) | Direction finalized |
| **Tracking** | Ultralytics built-in ByteTrack (demo); BoT-SORT `[DEFERRED]` | Direction finalized |
| **Backend** | FastAPI | Finalized |
| **Database** | SQLite (WAL mode) for demo; PostgreSQL migration path `[DEFERRED]` | Direction finalized |
| **Frontend** | Web app (React/Vue/Vanilla) | Direction finalized (specific framework: TBD) |
| **Inter-Process Transport** | In-process queue / message broker | TBD |
| **Evidence Storage** | File-system directory + database URI indexing | TBD |

---

## 8. Documentation Rules

1. **Follow this baseline** — All documents in `docs/01_*` through `docs/06_*` must align with this document's scope, terminology, and pipeline.
2. **Don't invent requirements** — If something isn't settled here or by team consensus, tag it `[TBD / Decision Required]` instead of making it up.
3. **Respect module boundaries** — Specs can't violate the team boundaries in Section 6 or the pipeline order in Section 2.
4. **Change management** — Any change to this baseline needs an ADR in `technical-decision-log.md` with M4 (Vaibhav) integration sign-off.
