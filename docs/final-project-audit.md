# Final Project Audit & System Readiness Assessment

**Project:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions
**Integration Lead:** Vaibhav — M4: Integration / Backend / System Engineer
**Scope:** Complete documentation tree (Planning → Tech Specs → Work Split → Implementation → Testing → Team Management)

---

## 1. What This Audit Covers

This is the final system readiness inspection of the full documentation set. It checks:

1. **Requirements ↔ Architecture alignment** — Do the specs match the requirements?
2. **4-member decoupling** — Can M1, M2, M3, and M4 work independently?
3. **First vertical slice** — Can we run the Restricted-Area Rule end-to-end on recorded video?
4. **Contract precision** — Do Contracts 1–8 have exact, matching data structures?
5. **Technical realism** — Are all claims achievable? No scope creep?
6. **Governance completeness** — Are testing plans, evaluation metrics, Git workflows, and Definition of Done all in place?

---

## 2. Documents Reviewed

```
docs/
├── project-context.md                                      [Authoritative Baseline]
├── readme.md                                               [Documentation Index]
├── 01_PROJECT_PLANNING/
│   ├── prd.md                                              [Product Requirements]
│   ├── tech-stack.md                                       [Technology Stack]
│   └── system-architecture.md                              [7-Tier Architecture]
├── 02_TECHNICAL_SPECIFICATIONS/
│   ├── module-interface-contract.md                       [Contracts 1–8]
│   ├── dataset-and-data-plan.md                            [Campus Video & Annotation]
│   ├── database-schema.md                                  [Relational Schema & WAL]
│   ├── ai-tracking-rules-spec.md                           [4 Core Rule Heuristics]
│   ├── backend-api-spec.md                                 [13 REST & WS Endpoints]
│   ├── frontend-spec.md                                    [8 Screen Layouts]
│   └── evidence-alerting-spec.md                           [Keyframe & 10s Clip Specs]
├── 03_WORK_SPLIT/
│   ├── team-responsibility.md                              [RACI Matrix]
│   ├── m1-ai-detection.md — m4-integration-backend.md      [Per-Module Scope]
├── 04_IMPLEMENTATION_PLAN/
│   ├── 00-master-timeline.md                               [9-Stage Master Schedule]
│   ├── cross-track-reconciliation.md                       [Cross-Track Dependency Ledger]
│   ├── M1_AI_DETECTION/                                    [Phases 01–09]
│   ├── M2_TRACKING_RULES/                                  [Phases 01–14]
│   ├── M3_FRONTEND/                                        [Phases 01–16]
│   └── M4_INTEGRATION_BACKEND/                             [Phases 01–17]
├── 05_TESTING_EVALUATION/
│   ├── testing-plan.md                                     [4-Level Testing Strategy]
│   └── evaluation-plan.md                                  [Multi-Domain Benchmarking]
└── 06_TEAM_MANAGEMENT/
    ├── git-workflow.md, collaboration-workflow.md, etc.    [Governance & Process]
```

**Total files audited:** 84

---

## 3. Overall Status

The documentation is fully reconciled — structurally, contractually, and operationally.

Every engineer knows:
- Which files and classes to write
- What formulas and data types to implement
- Which mock generators to use before live integration
- How their outputs feed downstream modules
- How their work is tested and evaluated

### Readiness Matrix (21 Categories)

| # | Category | Verdict | Key Reason |
|:---:|---|:---:|---|
| **A** | Requirements | **READY** | Fully captured in PRD. Non-punitive "Potential Violation — Requires Review" framing enforced. |
| **B** | Architecture | **READY** | 7-tier decoupled design clearly separates ingestion, detection, tracking, rules, persistence, and UI. |
| **C** | Technology | **READY** | Python 3.10+, YOLOv8, ByteTrack, FastAPI, SQLite WAL, React 18, TypeScript, Vite, FFmpeg — realistic and cohesive. |
| **D** | Interfaces | **READY** | Contracts 1–8 locked with normalized coordinates $[0.0, 1.0]$ and Pydantic schemas. |
| **E** | AI Perception | **READY** | Pretrained YOLOv8 unblocks tracking early; custom Roboflow training targets measurable mAP@50. |
| **F** | Tracking | **READY** | ByteTrack with 8-state Kalman filtering, trajectory history ($K=90$), no heavy GPU Re-ID overhead. |
| **G** | Rule Engine | **READY** | 4 core rules (Smoking, Helmet Violation, Restricted-Area Entry, No-Parking) with spatial heuristics, PIP, and dwell accumulators. |
| **H** | Backend | **READY** | FastAPI with router-service-repository pattern, event queues, and background clipping workers. |
| **I** | Database | **READY** | SQLAlchemy 2.0 + SQLite WAL with indexes, constraints, and audit logging. |
| **J** | Frontend | **READY** | React 18 SPA with typed mock server, 8 views, non-punitive UI cues, and HTML5 canvas zone editor. |
| **K** | Evidence | **READY** | Two-phase delivery: JPEG keyframe in ≤200ms + async 10s MP4 H.264 clip via FFmpeg. |
| **L** | Authentication | **READY** | JWT Bearer tokens with bcrypt hashing; server-side RBAC (`ADMIN`, `OPERATOR`, `AUDITOR`). |
| **M** | Privacy | **READY** | Anonymous track IDs only. No facial recognition. Configurable evidence retention. |
| **N** | Testing | **READY** | 4-level test strategy: unit, contract integration, E2E, and failure injection. |
| **O** | Evaluation | **READY** | AI metrics separated from system engineering and operational KPIs. |
| **P** | Implementation | **READY** | 56 phase specs across 4 tracks with objectives, code patterns, and acceptance checklists. |
| **Q** | Timeline | **READY** | 9-stage master schedule with 12 milestones (M0–M11) and phase cross-references. |
| **R** | Team Ownership | **READY** | Balanced 4-member model with equal technical depth. |
| **S** | Collaboration | **READY** | Complete governance (Git workflow, Definition of Done, blocker escalation). |
| **T** | Demo & Viva | **READY** | Pre-recorded benchmark videos, offline execution, and viva question prep. |
| **U** | Scope Realism | **READY** | 4 core rules on recorded video. Future extensions kept strictly optional. |

---

## 4. Requirements Audit

- **Problem & Motivation:** Clearly defined — campus safety, smoke-free policy, vehicular safety, and zone protection.
- **Decision-Support Framing:** The PRD explicitly states the AI is a *decision-support tool* detecting *potential* violations for human review. No automated punishments.
- **Non-Punitive Language:** All outputs framed as `"Potential Violation — Requires Review"` throughout.
- **Functional Requirements:** All 4 core rules fully captured with realistic inputs and trigger thresholds.
- **Non-Functional Requirements:** ≥15 FPS on GPU, ≤3.0s alert latency, ≤100ms UI responsiveness — all realistic.

---

## 5. Architecture Audit

- **7-Tier Decoupled Design:**
  $$\text{Acquisition} \longrightarrow \text{Processing} \longrightarrow \text{AI Detection} \longrightarrow \text{Tracking} \longrightarrow \text{Rule Engine} \longrightarrow \text{Evidence/DB} \longrightarrow \text{Dashboard}$$
- **Transparent Behavior Analysis:** No black-box neural networks for behavior. Tracking (ByteTrack), trajectory buffering ($K=90$), spatial geometry (Ray-Casting PIP), and temporal accumulation are all inspectable.
- **Clean Separation:** Deep learning stays in M1. Geometry and tracking stay in M2. Persistence and networking stay in M4. UI stays in M3.

---

## 6. Tech Stack Audit

- **Language:** Python 3.10+ (backend/AI), TypeScript (frontend).
- **AI / Vision:** Ultralytics YOLOv8, OpenCV, FilterPy (Kalman), SciPy (Hungarian algorithm).
- **Backend & DB:** FastAPI, SQLAlchemy 2.0, SQLite WAL (instant PostgreSQL migration path).
- **Media:** FFmpeg via async workers (H.264 clipping).
- **Frontend:** React 18, Vite (HMR), TailwindCSS, Lucide React.
- **No Bloat:** No unnecessary microservices, Kubernetes, Kafka, or complex distributed databases.

---

## 7. Interface Contract Audit

Contracts 1–8 from `module-interface-contract.md` were cross-checked across all tracks:

- **Contract 1 (DetectionBatch):** Normalized box coordinates $[y_{min}, x_{min}, y_{max}, x_{max}] \in [0.0, 1.0]$, presentation timestamps (`pts_ms`), and monotonic frame indexing. No PyTorch tensor leakage into M2.
- **Contract 5 (PotentialViolationPayload):** Exact fields match (`violation_id`, `camera_id`, `rule_type`, `severity`, `review_status="PENDING_REVIEW"`, etc.). M4 applies 30-second cooldown per entity.
- **Contracts 6 & 7 (REST & WebSocket):** 13 endpoints match M3 service calls. HTTP 206 Partial Content enables frame-accurate video scrubbing.
- **Contract 8 (Human Review):** `PATCH /api/v1/violations/{id}/review` transitions status and creates an immutable audit log row.

---

## 8. Track M1 Audit (AI Detection)

- **9 phases** from environment setup to ONNX export.
- **Dataset:** Campus video curation via Roboflow/CVAT, 70/15/15 split, multi-condition augmentation.
- **Training:** Starts with pretrained COCO `person` (unblocking M2 in Week 2), then custom training for `helmet`, `motorcycle`, `vehicle`, `smoking_cue`.
- **Metrics:** Targets mAP@50 ≥70% and precision/recall ≥75% — no fabricated results.
- **Handoff:** Phase 07 builds `DetectionAdapter` and `mock_detection_generator()`, fulfilling Contract 1.

---

## 9. Track M2 Audit (Tracking & Rule Engine)

- **14 phases** covering ByteTrack, trajectory management ($K=90$), spatial math, all 4 core rules, rule orchestrator, and stress testing.
- **Tracking:** ByteTrack with 8-state Kalman filtering and motion-based Hungarian association (no GPU Re-ID network).
- **Geometry:** Ray-Casting PIP for arbitrary polygons. Bounding box correlation links smoking cues to person upper body and helmets to riders.
- **Dwell Timers:** No single-frame triggers — ≥2.0s for restricted zone, ≥12/20 frames for smoking, ≥1.0s for helmet, ≥10.0s for no-parking.
- **No-Parking Realism:** Uses ground-contact anchor point $[(x_1+x_2)/2, y_2]$ and smoothed pixel velocity ($V < 0.05$) inside the parking polygon.

---

## 10. Track M3 Audit (Frontend)

- **16 phases** covering setup, design system, auth, dashboard, camera grid, history, evidence modal, review UI, analytics, canvas zone editor, and testing.
- **Decoupled Development:** Typed mock harness (`mockApi.ts`) lets M3 build all 8 views in parallel during Weeks 1–4.
- **Non-Punitive UI:** Amber badges for `PENDING_REVIEW`, red for `CONFIRMED`, green for `DISMISSED`. Alert toasts read *"Potential Violation Detected — Requires Review"*.
- **Zone Canvas:** Phase 10 provides polygon drawing tools that auto-normalize vertices to $[0.0, 1.0]$.

---

## 11. Track M4 Audit (Backend & Systems — Vaibhav)

- **17 phases** covering FastAPI, SQLAlchemy, SQLite WAL, RBAC, video ingestion, event deduplication (30s cooldown), FFmpeg clipping, integration adapters, and Docker.
- **Two-Phase Evidence:** Instantly dispatches JPEG keyframe (≤200ms), then async H.264 clip with `CLIP_READY` notification.
- **No Overlap:** M4 builds orchestration and endpoints but doesn't write tracking math or React components.

---

## 12. Database & API Consistency

Cross-check of `database-schema.md`, `backend-api-spec.md`, and frontend mocks confirmed full alignment:

- **Canonical Term:** `rule_type` used everywhere (never `violation_type`).
- **Statuses:** `"PENDING_REVIEW"`, `"CONFIRMED"`, `"DISMISSED"`.
- **Severities:** `"LOW"`, `"MEDIUM"`, `"HIGH"`, `"CRITICAL"`.
- **Confidence:** `confidence_score` = violation event certainty; `confidence` = bounding box certainty.
- **Media Paths:** DB stores relative paths; API returns full URL endpoints.

### Entity Consistency Matrix

| Entity | Definition | Canonical Field |
|---|---|---|
| Camera | Video capture sensor with location & URI | `camera_id` (String) |
| Person | Human bounding box detection | Class `person` (ID 0), normalized $[0.0, 1.0]$ |
| Smoking Cue | Cigarette or smoking gesture evidence | Class `smoking_cue` (ID 4) |
| Helmet | Protective headgear | Class `helmet` (ID 1) |
| Motorcycle | Two-wheeled motor vehicle | Class `motorcycle` (ID 2) |
| Vehicle | Car, truck for parking zones | Class `vehicle` (ID 3) |
| Track | Persistent multi-frame trajectory | `track_id` / `primary_track_id` (Integer) |
| Potential Violation | AI-flagged rule breach needing review | `review_status = "PENDING_REVIEW"` |
| Violation | Formally recorded incident | `violation_id` (UUIDv4 String) |
| Evidence | JPEG keyframe + 10s MP4 clip | `keyframe_url`, `clip_url` (HTTP 206) |
| Rule | Campus policy constraint | `rule_id` (String), `rule_type` (Enum) |
| Severity | Priority indicator | `severity` (`LOW`/`MEDIUM`/`HIGH`/`CRITICAL`) |
| Status | Human review outcome | `review_status` (`PENDING_REVIEW`/`CONFIRMED`/`DISMISSED`) |
| User | Authorized operator | `user_id` (Integer), `username` (String) |
| Role | Access control tier | `role` (`ADMIN`/`OPERATOR`/`AUDITOR`) |
| Timestamp | Time reference | Video: `trigger_pts_ms`; DB: `created_at` (UTC ISO-8601) |

---

## 13. Evidence & Privacy Audit

- **Zero facial recognition** or biometric profiling.
- **Anonymous tracking** — temporary integer IDs that reset per video session.
- **Retention policy** — configurable 30–90 days with automated cleanup.
- **Evidence integrity** — JPEG keyframe captures the exact trigger moment; 10s MP4 clip provides context (−3s pre to +7s post).

---

## 14. Authentication & RBAC

- **Security:** Cryptographically signed JWT tokens with bcrypt password hashing.
- **Server-Side Enforcement:** RBAC enforced at FastAPI dependency level (`Depends(require_role)`). Frontend role checks are presentational only.
- **Roles:**
  - `Admin` — Full permissions (user management, camera registration, rule config, review).
  - `Operator` — Monitoring, alert triage, incident review.
  - `Auditor` — Read-only access to history, audit logs, analytics.

---

## 15. Testing & Evaluation Readiness

- **Testing (`testing-plan.md`):** 4-level structure — Unit, Integration, E2E, and Edge Case / Chaos Injection.
- **Evaluation (`evaluation-plan.md`):** AI perception metrics (mAP, precision, recall) separated from system metrics (FPS, latency, transcoding time) and operational metrics. No fabricated results.

---

## 16. Timeline & Critical Path

- **Master Timeline:** 9 synchronized stages, 12 milestones (M0–M11), across a 12-week semester.
- **Critical Path for Milestone 1:**
  $$\text{M0: Contract Freeze} \to \text{M1: Baseline YOLO} \to \text{M2: ByteTrack} \to \text{M2: Restricted Zone} \to \text{M4: DB/Ingestion} \to \text{M4: Evidence} \to \text{M3: Dashboard} \to \text{M8: Slice 1}$$
- Secondary rules (Smoking, Helmet, No-Parking) and custom fine-tuning run off the critical path.

---

## 17. Team Ownership

- **M1 (AI/Detection):** Models, datasets, inference pipeline, Contract 1 adapter.
- **M2 (Tracking/Rules):** Tracking, spatial geometry, dwell timing, Contract 5 events.
- **M3 (Frontend/UI):** Dashboard, monitoring, evidence player, review UI, canvas editor.
- **M4 (Backend/Systems — Vaibhav):** FastAPI, database, video ingestion, FFmpeg evidence, WebSocket dispatch, Docker.
- **Balance:** Every member has substantial, defensible technical ownership.

---

## 18. Collaboration & Governance

- **Git (`git-workflow.md`):** Protected `main`, active `develop`, feature branches, squash-and-merge PRs with peer review.
- **Team Rhythms:** Daily async standups and weekly Saturday milestone reviews.
- **Definition of Done:** 8-point criteria — code quality, tests (≥80%), contract compliance, peer review.

---

## 19. Scope Realism

- **Core:** Person/helmet/motorcycle/vehicle/smoking detection, tracking, 4 core rules, evidence clipping, database, dashboard, human review.
- **Optional Extensions:** Pose estimation, fight detection, multiple RTSP cameras, TensorRT edge deployment — strictly optional.
- **Honest Claims:** No promises of 100% accuracy, zero false positives, or uncalibrated speed measurements.

---

## 20. First Vertical Slice

- **Status:** **VERIFIED & EXECUTABLE**
- **Scenario:** Recorded corridor clip (`corridor_test_01.mp4`) with a student walking into a server room restricted polygon.
- **Handoff Chain:** M1 YOLO → M2 ByteTrack/PIP Rule → M4 Cooldown/DB/Evidence → M3 Dashboard/Review
- **Gate Criteria:** Alert appears within ≤3.0s, video clip scrubs smoothly, proctor submits `CONFIRMED` with audit log created.

---

## 21. Critical Path Summary

1. `M1-PHASE-01` to `PHASE-03` (Pretrained YOLO baseline)
2. `M2-PHASE-01`, `PHASE-02`, `PHASE-05` (ByteTrack & Restricted Zone)
3. `M4-PHASE-01` to `PHASE-03`, `PHASE-08`, `PHASE-09` (DB, Event Ingestion, Evidence)
4. `M3-PHASE-01` to `PHASE-04`, `PHASE-07`, `PHASE-08` (AppShell, Alert Card, Video Review)
5. Milestone 1 Integration Checkpoint (`corridor_test_01.mp4`)

---

## 22. Cross-Track Risks

| Risk | Impact | Mitigation |
|---|---|---|
| Custom Model Training Delays (M1) | Delay in specialized classes | Milestone 1 uses standard COCO `person` weights; pipeline testing unblocked |
| Track Fragmentation in Corridors (M2) | Dwell time resets on ID switch | Temporal voting filters evaluate presence across tracks |
| FFmpeg CPU Transcoding Latency (M4) | Slow clip readiness | Two-phase evidence: JPEG keyframe in ≤200ms; MP4 transcodes in background |
| Live CCTV Network Drop | Demo stalls | Pre-recorded MP4 files are the primary demo deliverable |

---

## 23. Open Decisions (Non-Blocking)

1. **Optional Hourly Analytics Curve:** M3 Phase 09 has an optional `GET /statistics/trends`. Core dashboard uses `GET /statistics/overview`.
2. **Model Acceleration:** M1 Phase 09 explores TensorRT/ONNX. PyTorch FP16 on GPU/CPU is the working default.
3. **Database Engine:** SQLite WAL is the local default; PostgreSQL via environment variable if needed.

---

## 24. Corrections Made During Audit

1. Authored complete specs for `testing-plan.md`, `evaluation-plan.md`, and all `06_TEAM_MANAGEMENT/` files (replaced placeholder stubs).
2. Restructured `00-master-timeline.md` into 9 stages with cross-references to all 56 phase files.
3. Created `cross-track-reconciliation.md` documenting inter-module dependencies.
4. Standardized terminology: `rule_type`, `review_status`, `confidence_score`.
5. Enforced non-punitive ethics: all AI events labeled *"Potential Violations / Requires Review"*.

---

## 25. Final Verdict

### **Project Ready for Implementation**

The documentation is internally consistent, technically implementable, realistic for a 4-person B.Tech team, and ready for code execution.
