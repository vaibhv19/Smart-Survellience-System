# Team Technical Responsibilities & Collaboration Framework

**Project:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions
**Audience:** All team members (M1, M2, M3, M4)
**Parent:** [system-architecture.md](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/01_PROJECT_PLANNING/system-architecture.md), [module-interface-contract.md](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md)

---

## 1. Team Structure

Four technical members working as collaborative peers:

- **M1 — AI / Detection Engineer**
- **M2 — Tracking / Behavior / Rule Engine Engineer**
- **M3 — Frontend / Dashboard Engineer**
- **M4 — Integration / Backend / System Engineer (Vaibhav)**

### 1.1 Peer Collaboration (No Hierarchy)
> [!IMPORTANT]
> **Equal Partnership:** M4 is **not** a manager or supervisor. M4's repo and integration coordination role is an operational responsibility for cross-module compatibility, not administrative authority. Every member is an equal technical stakeholder.

### 1.2 Core Ownership Principle
> **"Ownership means responsibility for implementation and delivery, not isolation."**
> Owning a module means driving its design, writing its code, authoring its tests, and delivering it against agreed contracts. It does not mean working in secrecy. Members must review each other's code, communicate early, and help unblock one another.

---

## 2. Module 1: AI / Detection Engineer

### Mission
Build the ML vision foundation — sourcing, annotating, and curating datasets; training/fine-tuning YOLO detectors; evaluating metrics; and exporting standardized detection adapters.

### Responsibilities
- **Data Engineering:** Campus video collection, public benchmark curation (COCO, Open Images, Roboflow), quality scans.
- **Annotations:** Ground-truth bounding boxes in YOLO format for: `person`, `helmet`, `motorcycle`, `vehicle`, `smoking_cue`.
- **Training:** Fine-tune YOLOv8s/YOLOv11s; tune hyperparameters; evaluate quantization (FP16/INT8).
- **Evaluation:** Generate mAP@50, mAP@50-95, PR curves, confusion matrices, and inference latency benchmarks.
- **Inference Adapter:** Package `detect_frame(frame) → DetectionBatch` conforming to Contract 1.
- **Mock Provider:** Maintain `mock_detection_generator()` so M2 can develop immediately.

### Does NOT Own
- Tracking, Kalman filters, track IDs (M2)
- Spatial containment, tripwires, violation logic (M2)
- Web UI components (M3)
- Database schemas, REST APIs, FFmpeg clip generation (M4)
- Human-review workflow (M3/M4)

### Handoff (M1 → M2/M4)
1. **Detection Stream (Contract 1):** `DetectionBatch` with `camera_id`, `frame_index`, `pts_timestamp_ms`, and detections (`class_name`, `confidence`, `bbox_normalized`).
2. **Model Weights:** `best.pt` + `model_metadata.json` with mAP metrics, confidence thresholds, and known limitations.

---

## 3. Module 2: Tracking / Behavior / Rule Engine Engineer

### Mission
Transform single-frame detections into continuous spatial-temporal tracks, analyze multi-object relationships, and execute stateful campus safety rules to emit verified potential violation events.

### Responsibilities
- **Tracking:** ByteTrack/BoT-SORT with consistent `track_id` across occlusions and dropouts.
- **Track History:** Rolling trajectory queues ($K \approx 90$ frames) with centroid history and smoothed velocities.
- **Association:** Person↔Smoking Cue (upper 40%, IoU ≥ 0.30), Rider↔Motorcycle↔Helmet (IoU ≥ 0.35, head region top 25%), Vehicle↔Parking Zone.
- **Spatial Analysis:** Point-in-Polygon containment and tripwire crossing in normalized [0.0, 1.0] space.
- **Temporal Persistence:** Dwell timers and $M$-of-$N$ sliding window filters using Video PTS.
- **4 Core Rules:**
  1. `SMOKING` — HIGH
  2. `HELMET_VIOLATION` — HIGH
  3. `RESTRICTED_AREA` — MEDIUM
  4. `NO_PARKING` — LOW/MEDIUM
- **Violation Formulation:** Emit validated `PotentialViolationPayload` (Contract 5).
- **Mock Provider:** Maintain `generate_mock_violation()` for M4 parallel development.

### Does NOT Own
- Dataset collection, YOLO training (M1)
- Web UI dashboards, video players (M3)
- Database connections, SQL queries, ORM (M4)
- Authentication, JWT, RBAC (M4)
- H.264 clip transcoding, storage (M4)
- Does **NOT** declare student guilt — outputs are strictly *potential violations*.

### Handoff (M2 → M4)
Validated `PotentialViolationPayload` containing: `violation_id`, `camera_id`, `rule_id`, `rule_type`, `severity`, `review_status`, `primary_track_id`, `trigger_frame_index`, `trigger_pts_ms`, `confidence_score`, `spatial_context`, and `behavior_metadata`.

---

## 4. Module 3: Frontend / Dashboard Engineer

### Mission
Design and deliver a modern, responsive admin web dashboard enabling real-time monitoring, multi-media evidence review, interactive zone drawing, and auditable human-in-the-loop triage.

### Responsibilities
- **Architecture:** React 18+ SPA via Vite, with modular components, custom hooks, and state management.
- **8 Core Views:** Login, Dashboard, Live Monitoring, Violation History, Evidence Viewer, Analytics, Rule Config, Camera Management.
- **WebSocket Client:** Resilient subscriber to `/ws/alerts` handling `NEW_INCIDENT` and `CLIP_READY` events.
- **Evidence Viewer:** Side-by-side keyframe + HTML5 video player with scrubbing, seeking, and frame-stepping.
- **Zone Drawing:** Interactive Canvas/SVG polygon editor over camera snapshot JPEGs, auto-normalizing coordinates.
- **Triage Workflow:** Confirm/Dismiss/Under Investigation buttons + mandatory review notes textarea.
- **UI States:** Loading skeletons, empty states, error boundaries.

### Does NOT Own
- Deep learning models (M1)
- Tracking or rule algorithms (M2)
- Database design, SQL, ORM (M4)
- Backend business logic, JWT, video transcoding (M4)
- Communicates strictly via HTTP REST and WebSocket APIs.

### M3 ↔ M4 Boundary
- M4 provides: REST endpoints, authenticated video/image streaming with byte-range support, WebSocket channels.
- M3 provides: Client-side rendering, user input capture, structured request dispatch.

---

## 5. Module 4: Integration / Backend / System Engineer (Vaibhav)

### Mission
Architect the central backend, database persistence, evidence compilation, inter-module pipeline runner, and system coordination. Ensure M1, M2, and M3 converge into a unified, crash-resilient application.

### Responsibilities
- **Backend:** FastAPI application, dependency injection, CORS, async background workers.
- **Database:** SQLAlchemy ORM models, migrations, indexes, sessions (SQLite WAL / PostgreSQL ready) for `users`, `cameras`, `rule_configurations`, `violations`, `evidence`, `review_audit_logs`.
- **Evidence:** Two-phase lifecycle — keyframe rendering + async FFmpeg H.264 transcoding with FastStart.
- **Alerts:** WebSocket connection management and incident/clip broadcast.
- **Security:** JWT auth, bcrypt password hashing, role-based guards (ADMIN, OPERATOR).
- **Pipeline Runner:** `pipeline_runner.py` wiring video ingestion → M1 → M2 → frame buffering → DB.
- **Testing:** End-to-end integration tests verifying mock feeds → DB records → REST responses.
- **Repo Coordination:** Branch naming, PR reviews, merge conflict resolution, contract compliance.

### Anti-Overload Protection
> [!IMPORTANT]
> **No Rescue Implementation:** M4 must NOT implement another member's module because integration is complex or a deadline approaches.
> - M4 does NOT curate datasets or train YOLO models (M1).
> - M4 does NOT write tracking heuristics, polygon math, or rule state machines (M2).
> - M4 does NOT build React UI components or canvas tools (M3).
>
> If a subsystem is delayed, M4 provides **mock stubs, adapter interfaces, and diagnostic logging** — not replacement code.

---

## 6. Cross-Member Responsibility Matrix

- **P** = Primary Owner · **S** = Supporting · **R** = Reviewer/Consumer

| Task Area | M1 | M2 | M3 | M4 |
|---|:---:|:---:|:---:|:---:|
| Dataset Collection & Cleaning | **P** | R | R | R |
| Annotation & Label Quality | **P** | R | - | R |
| YOLO Training & Fine-Tuning | **P** | S | - | R |
| Model Evaluation Metrics | **P** | R | - | R |
| Inference Adapter & DetectionBatch | **P** | R | - | S |
| Multi-Object Tracking (ByteTrack) | S | **P** | - | R |
| Track History & Kinematics | - | **P** | - | R |
| Multi-Class Association (Smoking/Helmet/Vehicle) | S | **P** | - | R |
| Spatial Polygon & Tripwire Testing | - | **P** | R | R |
| Temporal State Machine & Rule Engine | - | **P** | - | R |
| Violation Event Formulation | - | **P** | - | R |
| Rolling Frame Buffer | S | S | - | **P** |
| Keyframe Annotation & Image Saving | - | S | R | **P** |
| FFmpeg H.264 Clip Transcoding | - | - | R | **P** |
| FastAPI REST & Route Handlers | - | - | R | **P** |
| WebSocket Broadcast Service | - | - | R | **P** |
| Database Schema & ORM | - | - | R | **P** |
| JWT Authentication & RBAC | - | - | R | **P** |
| Frontend SPA (React + Vite) | - | - | **P** | R |
| Dashboard & Alert Feed UI | - | - | **P** | R |
| Evidence Video Player UI | - | - | **P** | R |
| Canvas Zone Drawing Tool | - | S | **P** | R |
| Pipeline Runner | S | S | - | **P** |
| E2E System Testing | S | S | S | **P** |
| Git Repository & PR Reviews | S | S | S | **P** |

---

## 7. Input → Output Handoff Chain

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

## 8. Shared Responsibilities (All Members)

1. **Unit Tests:** Minimum 80% coverage on core logic.
2. **Git Discipline:** Conventional commits (`feat:`, `fix:`, `test:`, `docs:`), feature branches (`feature/mX-...`), PRs with test evidence.
3. **Code Reviews:** Review other members' PRs within 24 hours.
4. **Blocker Escalation:** Immediately notify the team if a contract can't be met.
5. **System Fluency:** Every member must understand the full architecture enough to explain and defend it during viva.
6. **Viva Prep:** Help collate diagrams, training charts, screenshots, and evaluation tables.

---

## 9. Decision-Making & Conflict Resolution

```mermaid
flowchart TD
    D1["Technical Decision Arises"] --> C1{"Decision Scope?"}
    
    C1 -->|"Internal to Module"| M_OWN["Module Owner Proposes & Implements<br/>(Informs team via PR)"]
    C1 -->|"Cross-Module Boundary"| TWO_M["Affected Members Meet & Agree<br/>(M4 verifies compatibility)"]
    C1 -->|"System Architecture"| ALL_M["Full Team Discussion<br/>(Consensus sought)"]
    
    ALL_M --> DIS{"Consensus Reached?"}
    DIS -->|"Yes"| LOG["Record in Technical Decision Log"]
    DIS -->|"No"| PROTO["Build Benchmark Test"]
    PROTO --> EVAL["Evaluate Data, Select Winner"]
    EVAL --> LOG
```

### Rules
- **No unilateral contract changes** without explicit agreement from affected members.
- **Evidence-based resolution:** Disagreements resolved by benchmark tests (FPS, accuracy, latency), not subjective debate.
- **Formal logging:** Deviations recorded in `docs/06_TEAM_MANAGEMENT/technical-decision-log.md`.

---

## 10. Backup & Fallback Protocol

If a member is unavailable or delayed:
1. **Mock Decoupling:** Downstream members switch to existing mock generators immediately.
2. **Temporary Pairing:** Another member can pair-program to debug, but authorship stays with the owner.
3. **Scope Fallbacks:**
   - *M1 delayed:* Use off-the-shelf COCO YOLOv8 weights (person + motorcycle) for E2E testing.
   - *M2 delayed:* Fall back to Restricted-Area Entry rule only.
   - *M3 delayed:* Focus on Evidence Viewer + Incident Feed only.
4. **Permanent Reassignment:** Only via **unanimous 4-member agreement** recorded in the project log.

---

## 11. Documentation Governance

Each member authors and maintains their module's documentation:
- **M1:** [dataset-and-data-plan.md](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/dataset-and-data-plan.md), [m1-ai-detection.md](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/03_WORK_SPLIT/m1-ai-detection.md)
- **M2:** [ai-tracking-rules-spec.md](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/ai-tracking-rules-spec.md), [m2-tracking-rules.md](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/03_WORK_SPLIT/m2-tracking-rules.md)
- **M3:** [frontend-spec.md](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/frontend-spec.md), [m3-frontend.md](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/03_WORK_SPLIT/m3-frontend.md)
- **M4:** [database-schema.md](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/database-schema.md), [backend-api-spec.md](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/backend-api-spec.md), [evidence-alerting-spec.md](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/evidence-alerting-spec.md), [m4-integration-backend.md](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/03_WORK_SPLIT/m4-integration-backend.md)

No single individual is the "designated documenter." Technical docs are authored by the engineer who designs and implements the code.
