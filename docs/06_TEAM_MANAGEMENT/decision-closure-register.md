# Canonical Project Decision Closure Register

**Project Title:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Document ID:** `DECISION_CLOSURE_REGISTER.md`  
**Current Status:** WORKING AUDIT & CANONICAL DECISION REGISTER  
**Audit Version:** 1.0.0  
**Target Horizon:** 12-Week B.Tech Major Project  
**Authoritative Scope:** Project-Wide (docs/01_PROJECT_PLANNING through docs/06_TEAM_MANAGEMENT)  
**Governance Model:** Shared Team Consensus (M1, M2, M3, M4 — Vaibhav)  

---

## 1. Executive Summary

This register serves as the authoritative, centralized inventory of every unresolved, provisional, contradictory, or implicitly assumed technical and product decision across the entire project documentation suite. Its purpose is to prepare the engineering team for a formal, synchronized Decision Freeze meeting before beginning full implementation sprints.

### 1.1 Decision Inventory Summary

| Metric | Count | Description / Scope |
| :--- | :--- | :--- |
| **Total Decisions Audited** | **28** | Total technical, architectural, and product choices evaluated |
| **Category A: Team Decision Required** | **3** | Critical decisions requiring formal team vote and consensus |
| **Category B: Documentation Cleanup** | **2** | Effectively decided choices with minor wording discrepancies |
| **Category C: Implicitly Decided — Freeze Required** | **18** | Downstream implementation already assumes choice; formal freeze needed |
| **Category D: Not Actually a Decision / Future Scope** | **5** | Implementation details, optional extensions, or post-MVP roadmap |
| **Contradictions Identified & Documented** | **5** | Direct discrepancies across upstream and downstream documents |
| **Decisions Blocking Core Implementation** | **3** | Core Rule Set (DEC-01), Model Variant (DEC-02), Video Auth (DEC-03) |
| **Decisions Resolvable During Sprints (Non-Blocking)** | **25** | Configurable defaults, fallback engines, or Phase 2 extensions |

---

### 1.2 Documentation Baseline & Implementation Readiness

```
========================================================================================
SYNOPSIS DOCUMENTATION READINESS: READY FOR SYNOPSIS
========================================================================================
IMPLEMENTATION READINESS: READY FOR IMPLEMENTATION BASELINE
(WITH OPERATIONAL BENCHMARKING CHECKPOINTS)
========================================================================================
```

#### Detailed Readiness Assessment:
1. **Synopsis & Project Proposal Status (READY):**  
   The primary project planning documents (`PRD.md`, `TECH_STACK.md`, and `SYSTEM_ARCHITECTURE.md`) have been fully harmonized and synchronized. The project narrative—from video ingestion, YOLOv8 detection, ByteTrack tracking, spatio-temporal rule evaluation, potential violation generation, two-phase evidence packaging, and FastAPI/SQLite persistence to React dashboard triage—is 100% coherent, ethically framed, and technically defensible for B.Tech synopsis submission, project proposals, and faculty presentations.
2. **Implementation Baseline Status (READY WITH BENCHMARKING CHECKPOINTS):**  
   The foundational architectural choices (Ultralytics YOLOv8, ByteTrack, SQLite WAL, React 18 + Vite, single-process pipeline runner, normalized coordinates) are frozen and confirmed. The 3 remaining Category A items are structured as empirical operational checkpoints scheduled during initial sprint execution:
   - `DEC-01`: Baseline evaluation centers on the **4 Core Mandatory Rules**, with Rules 5 & 6 as completed stretch demonstrations.
   - `DEC-02`: Dual-checkpoint strategy (`yolov8n` for baseline/CPU testing; `yolov8s` for fine-tuning) to be verified via empirical inference benchmarking on member laptops.
   - `DEC-03`: M3 and M4 video streaming interfaces to confirm query-token parameter authentication (`/api/v1/evidence/clips/{filename}?token=...`) during sprint integration.

---

## 2. Decision Classification Categories

Every item in this register is categorized under one of four strict classifications:

- **Category A: TEAM DECISION REQUIRED**  
  A genuine architectural, scope, or technology decision that is still open and requires explicit discussion, voting, and formal agreement from all affected team members.
- **Category B: DOCUMENTATION CLEANUP**  
  The engineering tracks have effectively agreed on and aligned with the solution, but earlier planning documents still use outdated, provisional, or conflicting language. Requires synchronizing upstream text.
- **Category C: IMPLICITLY DECIDED — FREEZE REQUIRED**  
  The downstream implementation plans, contracts, and ADRs have consistently and concretely implemented one specific option. The team should formally confirm and freeze this existing choice rather than reopening theoretical debates.
- **Category D: NOT ACTUALLY A DECISION (FUTURE / OUT OF SCOPE)**  
  Items that may appear unresolved at first glance but are actually configurable parameters, implementation details, optional enhancements, or explicit Phase 2 roadmap features.

---

## 3. Complete Decision Inventory

---

### DEC-01: Final Core Violation Rule Set for Evaluation Suite
- **Category:** **Category A: TEAM DECISION REQUIRED**
- **Current Status:** PENDING TEAM DECISION
- **Current Alternatives:**
  - *Option A (Recommended):* Exactly 4 Core Rules mandatory for MVP evaluation: (1) Restricted Zone Entry, (2) Mobile Phone Distraction, (3) Helmet Non-Compliance on Motorcycles, and (4) Overcrowding / Unauthorized Gathering. Rules 5 & 6 (Line Crossing & Rapid Movement) designated as completed bonus/secondary rules.
  - *Option B:* All 6 Rules treated as mandatory core evaluation deliverables.
- **What Existing Documents Currently Say:**  
  `PRD.md` Section 24.1 states: *"[TBD / Decision Required] Exact Final Rule Selection: Which specific 4 rules among the 6 candidates form the mandatory final evaluation suite?"*. `PROJECT_CONTEXT.md` Section 2 lists the 4 core campus rules. In contrast, M2 Implementation Plan includes dedicated phases for all 6 rules (Phases 05, 06, 07, 08, 11, and 12).
- **Recommended Option:** **Option A (4 Core Mandatory Rules + 2 Secondary Rules)**
- **Reason for Recommendation:** Focusing evaluation and testing on 4 core rules guarantees high precision ($\ge 85\%$) and robust demo performance within student hardware constraints, while keeping Rules 5 & 6 as high-value stretch demonstrations.
- **Documents Affected:** `PRD.md`, `00_MASTER_TIMELINE.md`, `CROSS_TRACK_RECONCILIATION.md`, `AI_TRACKING_RULES_SPEC.md`, `EVALUATION_PLAN.md`.
- **Modules / Members Affected:** M2 (Rule Engine Owner), M1 (Detection), M3 (UI Rule Badges), M4 (Vaibhav — Integration).
- **Consequence if Option A Selected:** Testing, data collection, and viva demonstration prioritize the 4 primary institutional scenarios. Rules 5 & 6 remain functional in code without failing evaluation if edge cases occur.
- **Consequence if Option B Selected:** Data collection must acquire verified campus footage for all 6 scenarios; testing matrix expands by 50%; higher risk of false alarms during live defense.
- **Team Agreement Required:** **YES (All Members: M1, M2, M3, M4)**
- **Decision Owner / Discussion Group:** Full Team Sync (Led by M2 & M4).
- **Final Decision:** `Final decision: PENDING TEAM DECISION`
- **Decision Date:** Scheduled for Team Decision Freeze Sync
- **Documents to Update After Freeze:** `PRD.md` Section 24.1, `00_MASTER_TIMELINE.md` Milestone 2 table, `AI_TRACKING_RULES_SPEC.md` Section 1.

---

### DEC-02: Specific YOLO Model Variant and Size (`yolov8n` vs `yolov8s` vs `yolov8m`)
- **Category:** **Category A: TEAM DECISION REQUIRED**
- **Current Status:** PENDING TEAM DECISION
- **Current Alternatives:**
  - *Option A (Recommended):* Dual-Checkpoint Strategy: `yolov8n` (nano, 3.2M params) as primary development, local CPU testing, and pipeline baseline; `yolov8s` (small, 11.2M params) for fine-tuning on custom campus dataset.
  - *Option B:* Standardize exclusively on `yolov8n` across all phases.
  - *Option C:* Standardize exclusively on `yolov8m` (medium, 25.9M params) for maximum recall.
- **What Existing Documents Currently Say:**  
  `TECH_STACK.md` Section 4.1 marks this as `[TBD / Decision Required] Specific YOLO Model Variant & Size`. M1 Phase 01 and Phase 03 code examples assume `yolov8n.pt`. M1 Phase 05 suggests fine-tuning `yolov8s.pt`.
- **Recommended Option:** **Option A (Dual Checkpoint: `yolov8n` for CPU/baseline, `yolov8s` for fine-tuning)**
- **Reason for Recommendation:** Allows teammates without dedicated NVIDIA GPUs (e.g. running on CPU) to execute the complete pipeline using `yolov8n` ($\ge 18	ext{ FPS}$), while the primary demo machine can run the fine-tuned `yolov8s` for superior small-object detection (phones and helmets).
- **Documents Affected:** `TECH_STACK.md`, `M1_AI_DETECTION.md`, `DATASET_AND_DATA_PLAN.md`.
- **Modules / Members Affected:** M1 (AI Engineer Owner), M4 (Vaibhav — Pipeline Orchestrator).
- **Consequence if Option A Selected:** Dual weights committed to repo/storage (`yolov8n.pt` and `best_campus_yolov8s.pt`); model selection controlled via `.env` parameter `YOLO_MODEL_PATH`.
- **Consequence if Option B Selected:** Lowest VRAM consumption, but risk of missing small mobile phones at distances $> 5	ext{ meters}$.
- **Team Agreement Required:** **YES (M1 and M4)**
- **Decision Owner / Discussion Group:** M1 (AI Detection Engineer) in coordination with M4 (Vaibhav).
- **Final Decision:** `Final decision: PENDING TEAM DECISION`
- **Decision Date:** Scheduled for Team Decision Freeze Sync
- **Documents to Update After Freeze:** `TECH_STACK.md` Section 4.1, `M1_AI_DETECTION/PHASE_01_SETUP_AND_REPRODUCIBILITY.md`.

---

### DEC-03: Static Media Authentication for HTML5 Evidence Video Streaming
- **Category:** **Category A: TEAM DECISION REQUIRED**
- **Current Status:** PENDING TEAM DECISION
- **Current Alternatives:**
  - *Option A (Recommended):* Query Parameter Token (`/api/v1/evidence/clips/{filename}?token=...`): Backend validates a short-lived query token or JWT in video streaming endpoints. Allows standard browser `<video src="...">` elements to stream media with byte-range scrubbing.
  - *Option B:* Public Static Media Path: Evidence clips served without authentication during local MVP/defense, protected only by obscure UUID filename.
  - *Option C:* Axios Blob Fetch: UI fetches video bytes via Axios with `Authorization: Bearer <token>`, converts to `URL.createObjectURL(blob)`, and mounts to player.
- **What Existing Documents Currently Say:**  
  `BACKEND_API_SPEC.md` Section 9.3 lists this as `[To Be Decided] Static Media Authentication`. M3 Phase 07 uses native `<video>` tag. M4 Phase 09 serves video via FastAPI `FileResponse` / `StreamingResponse` supporting HTTP 206 Partial Content.
- **Recommended Option:** **Option A (Query Parameter Token / Session Cookie with fallback to Direct Stream on localhost)**
- **Reason for Recommendation:** Standard HTML5 `<video>` tags cannot inject custom HTTP headers (`Authorization: Bearer ...`). Option C requires downloading the entire 10MB clip into browser memory before playback begins, completely breaking sub-second playback and progressive byte-range scrubbing.
- **Documents Affected:** `BACKEND_API_SPEC.md`, `FRONTEND_SPEC.md`, `M3_FRONTEND/PHASE_07_EVIDENCE_MEDIA_VIEWER_PLAYER.md`, `M4_INTEGRATION_BACKEND/PHASE_09_EVIDENCE_STORAGE_AND_MEDIA_SERVICE.md`.
- **Modules / Members Affected:** M3 (Frontend Owner), M4 (Vaibhav — Backend Owner).
- **Consequence if Option A Selected:** M4 adds query token validation middleware to media endpoints; M3 appends `?token=${jwt}` to media URLs. Progressive streaming works seamlessly.
- **Consequence if Option C Selected:** Full video file buffered in RAM before playback starts; severe playback delay on slow network connections.
- **Team Agreement Required:** **YES (M3 and M4)**
- **Decision Owner / Discussion Group:** M3 and M4 (Vaibhav).
- **Final Decision:** `Final decision: PENDING TEAM DECISION`
- **Decision Date:** Scheduled for Team Decision Freeze Sync
- **Documents to Update After Freeze:** `BACKEND_API_SPEC.md` Section 9.3, `FRONTEND_SPEC.md` Section 4.

---

### DEC-04: Object Detection Framework Family (Ultralytics YOLOv8 vs Older/Alternative Detectors)
- **Category:** **Category C: IMPLICITLY DECIDED — FREEZE REQUIRED**
- **Current Status:** IMPLICITLY DECIDED — AWAITING FORMAL FREEZE
- **Current Alternatives:**
  - *Option A (Canonical):* Ultralytics YOLOv8.
  - *Option B:* Faster R-CNN, SSD-MobileNet, or YOLOv5.
- **What Existing Documents Currently Say:**  
  `PROJECT_CONTEXT.md` Section 6 and `TECHNICAL_DECISION_LOG.md` Record ADR-001 confirm YOLOv8 as the accepted architecture. However, `TECH_STACK.md` Section 1 still describes it as *"Provisional Decision (YOLO Family — Ultralytics YOLOv8/YOLOv11)"*. All M1 phase files exclusively implement YOLOv8.
- **Recommended Option:** **Option A (Freeze Ultralytics YOLOv8)**
- **Reason for Recommendation:** YOLOv8 delivers the ideal trade-off of real-time multi-class inference, PyTorch ecosystem compatibility, and split-head anchor-free accuracy for small objects.
- **Documents Affected:** `TECH_STACK.md` Section 1 & 4.
- **Modules / Members Affected:** M1, M2, M4.
- **Consequence if Option A Selected:** Confirms all 10 M1 implementation phases without rework.
- **Consequence if Option B Selected:** Immediate multi-week project delay and complete rewrite of M1 perception pipeline.
- **Team Agreement Required:** **YES (Formal Freeze Confirmation)**
- **Decision Owner / Discussion Group:** Full Team.
- **Final Decision:** `Final decision: PENDING TEAM DECISION`
- **Decision Date:** Scheduled for Team Decision Freeze Sync
- **Documents to Update After Freeze:** `TECH_STACK.md` Section 1.3 (Change "Provisional" to "Confirmed Decision").

---

### DEC-05: Multi-Object Tracking Engine (ByteTrack vs BoT-SORT)
- **Category:** **Category C: IMPLICITLY DECIDED — FREEZE REQUIRED**
- **Current Status:** IMPLICITLY DECIDED — AWAITING FORMAL FREEZE
- **Current Alternatives:**
  - *Option A (Canonical):* ByteTrack (motion-based Kalman filtering and low-confidence detection association).
  - *Option B:* BoT-SORT (camera motion compensation and Re-ID appearance embeddings).
- **What Existing Documents Currently Say:**  
  `TECH_STACK.md` Section 1 & Section 4.2 list this as provisional. However, `TECHNICAL_DECISION_LOG.md` ADR-002, `AI_TRACKING_RULES_SPEC.md`, `MODULE_INTERFACE_CONTRACT.md`, and all 14 M2 implementation phases exclusively code and test ByteTrack.
- **Recommended Option:** **Option A (Freeze ByteTrack as Authoritative MVP Tracker)**
- **Reason for Recommendation:** ByteTrack achieves $> 60	ext{ FPS}$ on CPU, requires zero GPU VRAM for appearance embeddings, and handles static CCTV cameras without camera motion compensation overhead.
- **Documents Affected:** `TECH_STACK.md` Section 1.4 & Section 4.2.
- **Modules / Members Affected:** M2 (Owner), M1, M4.
- **Consequence if Option A Selected:** Confirms existing M2 implementation without alteration.
- **Consequence if Option B Selected:** Requires integrating camera motion compensation and feature extractors, cutting frame rates by $40\%$.
- **Team Agreement Required:** **YES (Formal Freeze Confirmation)**
- **Decision Owner / Discussion Group:** M2 and M4 (Vaibhav).
- **Final Decision:** `Final decision: PENDING TEAM DECISION`
- **Decision Date:** Scheduled for Team Decision Freeze Sync
- **Documents to Update After Freeze:** `TECH_STACK.md` Section 1.4 (Change "Provisional" to "Confirmed Decision").

---

### DEC-06: Database Persistence Engine (SQLite WAL Mode vs PostgreSQL)
- **Category:** **Category C: IMPLICITLY DECIDED — FREEZE REQUIRED**
- **Current Status:** IMPLICITLY DECIDED — AWAITING FORMAL FREEZE
- **Current Alternatives:**
  - *Option A (Canonical):* SQLite with Write-Ahead Logging (`WAL` mode) as default MVP engine, with SQLAlchemy 2.0 ORM maintaining 100% dialect compatibility for optional PostgreSQL hosting via `.env`.
  - *Option B:* Mandatory PostgreSQL container setup for all developers.
- **What Existing Documents Currently Say:**  
  `TECH_STACK.md` Section 4.3 lists database selection as an open decision. In contrast, `TECHNICAL_DECISION_LOG.md` ADR-003, `SYSTEM_ARCHITECTURE.md`, `DATABASE_SCHEMA.md`, and all M4 backend phases implement SQLAlchemy with SQLite (`sqlite+aiosqlite:///./surveillance.db`) in WAL mode.
- **Recommended Option:** **Option A (Freeze SQLite WAL as MVP Default, PostgreSQL as Configurable Target)**
- **Reason for Recommendation:** Zero setup friction for evaluation, grading, and local teammate laptops. WAL mode enables concurrent read access from FastAPI and asynchronous background writes without locking.
- **Documents Affected:** `TECH_STACK.md` Section 1.7 & Section 4.3, `PROJECT_CONTEXT.md`.
- **Modules / Members Affected:** M4 (Owner — Vaibhav), M3.
- **Consequence if Option A Selected:** Local evaluation runs instantly without installing or configuring Docker/Postgres services.
- **Consequence if Option B Selected:** Every teammate and project evaluator must run a local Docker daemon or PostgreSQL server instance.
- **Team Agreement Required:** **YES (Formal Freeze Confirmation)**
- **Decision Owner / Discussion Group:** M4 (Vaibhav).
- **Final Decision:** `Final decision: PENDING TEAM DECISION`
- **Decision Date:** Scheduled for Team Decision Freeze Sync
- **Documents to Update After Freeze:** `TECH_STACK.md` Section 1.7 & Section 4.3.

---

### DEC-07: Web Frontend Framework (React 18 + Vite + TypeScript vs Alternatives)
- **Category:** **Category C: IMPLICITLY DECIDED — FREEZE REQUIRED**
- **Current Status:** IMPLICITLY DECIDED — AWAITING FORMAL FREEZE
- **Current Alternatives:**
  - *Option A (Canonical):* React 18 with Vite, TypeScript, and TailwindCSS.
  - *Option B:* Vue 3, Svelte, or Vanilla JavaScript.
- **What Existing Documents Currently Say:**  
  `PROJECT_CONTEXT.md` and `TECH_STACK.md` Section 4.4 list frontend confirmation as open/provisional. However, `TECHNICAL_DECISION_LOG.md` ADR-006, `FRONTEND_SPEC.md`, `MODULE_INTERFACE_CONTRACT.md`, and all 16 M3 implementation phases are entirely authored in React 18, Vite, and TypeScript.
- **Recommended Option:** **Option A (Freeze React 18 + Vite + TypeScript)**
- **Reason for Recommendation:** Rich ecosystem of canvas drawing libraries, high component reusability, ultra-fast Hot Module Replacement (HMR) via Vite, and complete implementation plans already established.
- **Documents Affected:** `TECH_STACK.md` Section 1.9 & Section 4.4, `PROJECT_CONTEXT.md`.
- **Modules / Members Affected:** M3 (Frontend Owner), M4.
- **Consequence if Option A Selected:** Confirms all 16 M3 phase documents without rewrite.
- **Consequence if Option B Selected:** Total invalidation and rewriting of the entire M3 frontend engineering track.
- **Team Agreement Required:** **YES (Formal Freeze Confirmation)**
- **Decision Owner / Discussion Group:** M3 (Frontend Engineer) and Full Team.
- **Final Decision:** `Final decision: PENDING TEAM DECISION`
- **Decision Date:** Scheduled for Team Decision Freeze Sync
- **Documents to Update After Freeze:** `TECH_STACK.md` Section 1.9 & Section 4.4.

---

### DEC-08: Frontend Component Styling & Design System
- **Category:** **Category C: IMPLICITLY DECIDED — FREEZE REQUIRED**
- **Current Status:** IMPLICITLY DECIDED — AWAITING FORMAL FREEZE
- **Current Alternatives:**
  - *Option A (Canonical):* TailwindCSS + Lucide React Icons + Headless UI.
  - *Option B:* Material UI (MUI), Ant Design, or raw CSS Modules.
- **What Existing Documents Currently Say:**  
  `FRONTEND_SPEC.md` Section 4.1 recommends TailwindCSS. `TECHNICAL_DECISION_LOG.md` ADR-006 and M3 Phase 02 explicitly configure `tailwind.config.js` and custom color tokens (`gov-blue`, `alert-red`, `status-amber`).
- **Recommended Option:** **Option A (Freeze TailwindCSS + Lucide React)**
- **Reason for Recommendation:** Ensures a sleek, modern, professional dark/light UI aesthetic without bloated bundle sizes or rigid pre-styled component overrides.
- **Documents Affected:** `FRONTEND_SPEC.md` Section 4.1, `TECH_STACK.md`.
- **Modules / Members Affected:** M3 (Frontend Owner).
- **Consequence if Option A Selected:** Clean utility-first styling adhering to established design tokens.
- **Consequence if Option B Selected:** High CSS overhead and layout conflicts with custom canvas zone editor.
- **Team Agreement Required:** **NO (Module Internal — M3 Owner Confirms)**
- **Decision Owner / Discussion Group:** M3 (Frontend Engineer).
- **Final Decision:** `Final decision: PENDING TEAM DECISION`
- **Decision Date:** Scheduled for Team Decision Freeze Sync
- **Documents to Update After Freeze:** `FRONTEND_SPEC.md` Section 4.1.

---

### DEC-09: Frontend Automated Testing Framework (Vitest vs Jest)
- **Category:** **Category B: DOCUMENTATION CLEANUP**
- **Current Status:** IMPLICITLY DECIDED — DOCUMENTATION CLEANUP NEEDED
- **Current Alternatives:**
  - *Option A (Canonical):* Vitest + React Testing Library.
  - *Option B:* Jest + Babel.
- **What Existing Documents Currently Say:**  
  `TECH_STACK.md` Section 1.13 states: *"Frontend Testing: Browser Developer Tools and automated component testing (Jest / Vitest) [TBD / Decision Required: Dependent on frontend framework confirmation]"*. In contrast, M3 Phase 14 (`PHASE_14_UNIT_AND_COMPONENT_TESTING.md`) explicitly installs and configures `vitest`, `@testing-library/react`, and `jsdom`.
- **Recommended Option:** **Option A (Vitest + React Testing Library)**
- **Reason for Recommendation:** Vitest runs directly on Vite's transform pipeline, sharing the same `vite.config.ts` plugins and aliases without duplicate Babel configuration.
- **Documents Affected:** `TECH_STACK.md` Section 1.13 & Table 3.
- **Modules / Members Affected:** M3 (Frontend Owner).
- **Consequence if Option A Selected:** Seamless testing integrated with existing Vite build setup.
- **Consequence if Option B Selected:** Requires separate Babel/ts-jest configuration and duplicate path alias maintenance.
- **Team Agreement Required:** **NO (Documentation Cleanup Item)**
- **Decision Owner / Discussion Group:** M3.
- **Final Decision:** `Final decision: PENDING TEAM DECISION`
- **Decision Date:** Scheduled for Team Decision Freeze Sync
- **Documents to Update After Freeze:** `TECH_STACK.md` Section 1.13.

---

### DEC-10: End-to-End Concurrency & Pipeline Execution Model
- **Category:** **Category C: IMPLICITLY DECIDED — FREEZE REQUIRED**
- **Current Status:** IMPLICITLY DECIDED — AWAITING FORMAL FREEZE
- **Current Alternatives:**
  - *Option A (Canonical):* Single Process Architecture with Background Thread: M4 `PipelineRunner` launches OpenCV ingestion, M1 YOLO, and M2 ByteTrack in a dedicated worker thread, transferring violation events into FastAPI via thread-safe `asyncio.Queue`.
  - *Option B:* Dual Process over Localhost HTTP: M1/M2 runs as a standalone Python CLI script sending events to FastAPI via HTTP POST.
  - *Option C:* Redis Pub/Sub Message Broker.
- **What Existing Documents Currently Say:**  
  `SYSTEM_ARCHITECTURE.md` Section 14.1 and `TECH_STACK.md` Section 4.5 mark this as open/TBD. `BACKEND_API_SPEC.md` Section 9.1 recommends Option A. M4 Phase 07 (`Orchestrator`), M4 Phase 08 (`Event Ingestion`), and `CROSS_TRACK_RECONCILIATION.md` Section 3 implement Option A.
- **Recommended Option:** **Option A (Single Process with Threaded Vision Pipeline & In-Memory Queue)**
- **Reason for Recommendation:** Zero serialization latency, zero-copy frame buffer slicing for keyframe/clip extraction, zero external daemon requirements (no Redis/RabbitMQ), and simplest local deployment for students.
- **Documents Affected:** `SYSTEM_ARCHITECTURE.md` Section 14.1, `TECH_STACK.md` Section 4.5.
- **Modules / Members Affected:** M1, M2, M4 (Vaibhav — Lead Orchestrator).
- **Consequence if Option A Selected:** Entire system starts with a single command (`python -m app.main`); frame buffers reside in shared RAM.
- **Consequence if Option B Selected:** High CPU serialization cost converting raw NumPy video frames to HTTP payloads.
- **Team Agreement Required:** **YES (Formal Freeze Confirmation)**
- **Decision Owner / Discussion Group:** M4 (Vaibhav) in coordination with M1 and M2.
- **Final Decision:** `Final decision: PENDING TEAM DECISION`
- **Decision Date:** Scheduled for Team Decision Freeze Sync
- **Documents to Update After Freeze:** `SYSTEM_ARCHITECTURE.md` Section 14.1, `TECH_STACK.md` Section 4.5.

---

### DEC-11: Spatial Coordinate Convention Standard (Pixel vs Normalized)
- **Category:** **Category B: DOCUMENTATION CLEANUP**
- **Current Status:** IMPLICITLY DECIDED — DOCUMENTATION CLEANUP NEEDED
- **Current Alternatives:**
  - *Option A (Canonical Hybrid):* Normalized Coordinates $[0.0, 1.0]$ for Zone Polygons & Cross-Module Schemas; Pixel Coordinates for Internal M1/M2 Bounding Box Computations.
  - *Option B:* Strict pixel coordinates everywhere (tied to native frame resolution).
- **What Existing Documents Currently Say:**  
  `SYSTEM_ARCHITECTURE.md` Section 14.3 lists coordinate normalization as `[TBD / Decision Required]`. `TECHNICAL_DECISION_LOG.md` ADR-008, `FRONTEND_SPEC.md`, and `MODULE_INTERFACE_CONTRACT.md` mandate that polygon zones and bounding box metadata transmitted to backend/UI use normalized $[0.0, 1.0]$ coordinates. M2's Input Adapter handles conversion from M1's pixel outputs.
- **Recommended Option:** **Option A (Formalize Normalized $[0.0, 1.0]$ across all Contracts, API Payloads, and UI)**
- **Reason for Recommendation:** Resolution independence. Polygons defined on a $640 	imes 360$ canvas in browser match a $1920 	imes 1080$ camera stream without scaling bugs.
- **Documents Affected:** `SYSTEM_ARCHITECTURE.md` Section 14.3.
- **Modules / Members Affected:** All Members (M1, M2, M3, M4).
- **Consequence if Option A Selected:** Upstream architecture doc updated to reflect established contract.
- **Consequence if Option B Selected:** Canvas zone coordinates break whenever video stream resolution changes.
- **Team Agreement Required:** **NO (Documentation Cleanup Item)**
- **Decision Owner / Discussion Group:** Full Team.
- **Final Decision:** `Final decision: PENDING TEAM DECISION`
- **Decision Date:** Scheduled for Team Decision Freeze Sync
- **Documents to Update After Freeze:** `SYSTEM_ARCHITECTURE.md` Section 14.3.

---

### DEC-12: Bounding Box Geometric Representation Format
- **Category:** **Category C: IMPLICITLY DECIDED — FREEZE REQUIRED**
- **Current Status:** IMPLICITLY DECIDED — AWAITING FORMAL FREEZE
- **Current Alternatives:**
  - *Option A (Canonical):* `[x1, y1, x2, y2]` (top-left $x_1, y_1$, bottom-right $x_2, y_2$).
  - *Option B:* `[x_center, y_center, width, height]`.
- **What Existing Documents Currently Say:**  
  `MODULE_INTERFACE_CONTRACT.md` Section 8.1 lists this as `[TBD / Decision Required]`, with Vaibhav (M4) recommending `[x1, y1, x2, y2]`. All Pydantic models across M1, M2, and M4 implement `[x1, y1, x2, y2]`.
- **Recommended Option:** **Option A (Freeze `[x1, y1, x2, y2]` Corner Format)**
- **Reason for Recommendation:** Directly compatible with OpenCV drawing (`cv2.rectangle`), Shapely polygon operations, and ByteTrack IoU association matrices without repetitive center-to-corner math.
- **Documents Affected:** `MODULE_INTERFACE_CONTRACT.md` Section 8.1.
- **Modules / Members Affected:** M1, M2, M4.
- **Consequence if Option A Selected:** Confirms existing code across all modules.
- **Consequence if Option B Selected:** Requires converting bounding box coordinates in every frame pipeline iteration.
- **Team Agreement Required:** **YES (M1, M2, M4)**
- **Decision Owner / Discussion Group:** M1, M2, M4 (Vaibhav).
- **Final Decision:** `Final decision: PENDING TEAM DECISION`
- **Decision Date:** Scheduled for Team Decision Freeze Sync
- **Documents to Update After Freeze:** `MODULE_INTERFACE_CONTRACT.md` Section 8.1.

---

### DEC-13: Evidence Video Clip Transcoding Implementation
- **Category:** **Category C: IMPLICITLY DECIDED — FREEZE REQUIRED**
- **Current Status:** IMPLICITLY DECIDED — AWAITING FORMAL FREEZE
- **Current Alternatives:**
  - *Option A (Canonical):* Dual Fallback: Execute system `ffmpeg` binary via `subprocess` if installed in PATH; automatically fallback to Python `imageio-ffmpeg` bundled binary if missing.
  - *Option B:* Mandatory system FFmpeg installation required on host OS.
  - *Option C:* OpenCV `cv2.VideoWriter` (produces uncompressed/incompatible AVI/MJPEG in browsers).
- **What Existing Documents Currently Say:**  
  `SYSTEM_ARCHITECTURE.md` Section 14.2 lists this as `[TBD / Decision Required]`. M4 Phase 09 explicitly implements the automatic fallback pattern: checks `shutil.which('ffmpeg')` and falls back to `imageio_ffmpeg.get_ffmpeg_exe()`.
- **Recommended Option:** **Option A (Dual Strategy: System FFmpeg with automatic `imageio-ffmpeg` fallback)**
- **Reason for Recommendation:** Zero setup friction on student Windows laptops while taking advantage of system FFmpeg hardware acceleration if available. Guarantees browser-playable H.264 MP4 output.
- **Documents Affected:** `SYSTEM_ARCHITECTURE.md` Section 14.2, `EVIDENCE_ALERTING_SPEC.md`.
- **Modules / Members Affected:** M4 (Owner — Vaibhav).
- **Consequence if Option A Selected:** Eliminates "FFmpeg not found" crashes across diverse development environments.
- **Consequence if Option C Selected:** Browser HTML5 `<video>` player cannot stream or seek clips.
- **Team Agreement Required:** **NO (Module Internal — M4 Owner Confirms)**
- **Decision Owner / Discussion Group:** M4 (Vaibhav).
- **Final Decision:** `Final decision: PENDING TEAM DECISION`
- **Decision Date:** Scheduled for Team Decision Freeze Sync
- **Documents to Update After Freeze:** `SYSTEM_ARCHITECTURE.md` Section 14.2.

---

### DEC-14: Violation Detection Rule Default Thresholds
- **Category:** **Category C: IMPLICITLY DECIDED — FREEZE REQUIRED**
- **Current Status:** IMPLICITLY DECIDED — AWAITING FORMAL FREEZE
- **Current Alternatives:**
  - *Option A (Canonical):* Freeze Authoritative Baseline Defaults with Database Configurability:
    - Restricted Zone Dwell Time: $2.0	ext{ seconds}$
    - Phone Usage Persistence: $1.0	ext{ second}$ (30 frames at 30 FPS)
    - Overcrowding Threshold: $\ge 5	ext{ persons}$ for $\ge 3.0	ext{ seconds}$
    - Helmet Association: Centroid distance $\le 50	ext{ px}$ or IoU $\ge 0.25$ with motorcycle
  - *Option B:* Require manual tuning on every system startup.
- **What Existing Documents Currently Say:**  
  `AI_TRACKING_RULES_SPEC.md` Section 5 lists these as configurable. `MODULE_INTERFACE_CONTRACT.md` and M2 phase files code these exact numbers as factory defaults in rule evaluator constructors.
- **Recommended Option:** **Option A (Freeze Default Values as Baseline Factory Presets)**
- **Reason for Recommendation:** Provides stable, repeatable baseline evaluation metrics for the viva demo while enabling proctors to customize thresholds via `PATCH /api/v1/rules/{id}`.
- **Documents Affected:** `AI_TRACKING_RULES_SPEC.md` Section 5, `PRD.md`.
- **Modules / Members Affected:** M2 (Rule Engine Owner), M4.
- **Consequence if Option A Selected:** Evaluation plan tests against clear, fixed reference numbers.
- **Consequence if Option B Selected:** Unstable evaluation test runs.
- **Team Agreement Required:** **YES (M2 and M4)**
- **Decision Owner / Discussion Group:** M2 and M4 (Vaibhav).
- **Final Decision:** `Final decision: PENDING TEAM DECISION`
- **Decision Date:** Scheduled for Team Decision Freeze Sync
- **Documents to Update After Freeze:** `AI_TRACKING_RULES_SPEC.md` Section 5.

---

### DEC-15: Evidence Video Clip Buffer Durations
- **Category:** **Category C: IMPLICITLY DECIDED — FREEZE REQUIRED**
- **Current Status:** IMPLICITLY DECIDED — AWAITING FORMAL FREEZE
- **Current Alternatives:**
  - *Option A (Canonical):* $T_{	ext{pre}} = 3.0	ext{ seconds}$ pre-roll and $T_{	ext{post}} = 5.0	ext{ seconds}$ post-roll ($8.0	ext{ seconds}$ total clip duration, 240 frames at 30 FPS).
  - *Option B:* $T_{	ext{pre}} = 5.0	ext{s}$ and $T_{	ext{post}} = 5.0	ext{s}$ ($10.0	ext{s}$ total clip duration, 300 frames at 30 FPS).
- **What Existing Documents Currently Say:**  
  `PRD.md` Section 24.3 lists this as open. `EVIDENCE_ALERTING_SPEC.md` Section 7.1 and `TECHNICAL_DECISION_LOG.md` ADR-004 formalize $3.0	ext{s}$ pre-roll and $5.0	ext{s}$ post-roll as the baseline default, configurable in `.env`.
- **Recommended Option:** **Option A ($3.0	ext{s}$ Pre-Roll $+ 5.0	ext{s}$ Post-Roll)**
- **Reason for Recommendation:** Keeps rolling in-memory FIFO buffer compact ($pprox 240	ext{ frames} pprox 660	ext{ MB}$ at $1080	ext{p}$ raw or $pprox 250	ext{ MB}$ downscaled), preventing RAM exhaustion on laptops while providing sufficient context before and after the violation.
- **Documents Affected:** `PRD.md` Section 24.3, `EVIDENCE_ALERTING_SPEC.md` Section 7.1.
- **Modules / Members Affected:** M4 (Evidence Service Owner), M2.
- **Consequence if Option A Selected:** Slashes memory footprint by $20\%$ compared to a 10s buffer; clip transcoding finishes in $\le 2.0	ext{s}$.
- **Consequence if Option B Selected:** Higher memory draw and longer FFmpeg encoding latency before `CLIP_READY` event.
- **Team Agreement Required:** **YES (M4 and M2)**
- **Decision Owner / Discussion Group:** M4 (Vaibhav) and M2.
- **Final Decision:** `Final decision: PENDING TEAM DECISION`
- **Decision Date:** Scheduled for Team Decision Freeze Sync
- **Documents to Update After Freeze:** `PRD.md` Section 24.3, `EVIDENCE_ALERTING_SPEC.md` Section 7.1.

---

### DEC-16: Operator Alerting & Notification Channel Scope
- **Category:** **Category C: IMPLICITLY DECIDED — FREEZE REQUIRED**
- **Current Status:** IMPLICITLY DECIDED — AWAITING FORMAL FREEZE
- **Current Alternatives:**
  - *Option A (Canonical):* Web Dashboard Real-Time Feed (WebSocket alert cards) + Browser Audio Chime + Top-Navbar Badge Counter.
  - *Option B:* External Email (SMTP), Webhook, SMS, or WhatsApp integration.
- **What Existing Documents Currently Say:**  
  `PRD.md` Section 24.4 lists notification channels as an open decision. `TECH_STACK.md` Section 1.15 confirms in-app WebSocket alerts as core, marking audio as provisional. `FINAL_PROJECT_AUDIT.md` and `EVIDENCE_ALERTING_SPEC.md` explicitly designate external emails and SMS as Phase 2 / Out of Scope.
- **Recommended Option:** **Option A (In-App WebSocket Alerts + Audio Ping as Core MVP Scope)**
- **Reason for Recommendation:** Avoids reliance on paid third-party SMS/WhatsApp APIs or institutional SMTP mail servers that frequently block automated project emails during evaluation.
- **Documents Affected:** `PRD.md` Section 24.4, `TECH_STACK.md` Section 1.15.
- **Modules / Members Affected:** M3 (Frontend Owner), M4 (WebSocket Hub Owner).
- **Consequence if Option A Selected:** Reliable, self-contained offline evaluation without internet access.
- **Consequence if Option B Selected:** Fragile external dependencies; failure to demo if internet connection drops during presentation.
- **Team Agreement Required:** **YES (Formal Freeze Confirmation)**
- **Decision Owner / Discussion Group:** Full Team.
- **Final Decision:** `Final decision: PENDING TEAM DECISION`
- **Decision Date:** Scheduled for Team Decision Freeze Sync
- **Documents to Update After Freeze:** `PRD.md` Section 24.4.

---

### DEC-17: Video Ingestion Delivery for MVP Evaluation & Viva Demo
- **Category:** **Category C: IMPLICITLY DECIDED — FREEZE REQUIRED**
- **Current Status:** IMPLICITLY DECIDED — AWAITING FORMAL FREEZE
- **Current Alternatives:**
  - *Option A (Canonical):* Dual Delivery: Pre-staged recorded MP4 test clips on server file-system (`data/test_videos/`) accessed via camera `source_uri` + Web UI multipart file upload (`POST /api/v1/videos/upload`).
  - *Option B:* Pure Live RTSP Stream from physical CCTV cameras.
  - *Option C:* Only local CLI file path input.
- **What Existing Documents Currently Say:**  
  `PRD.md` Section 24.2 marks this as an open decision. `BACKEND_API_SPEC.md`, `FRONTEND_SPEC.md`, and M3/M4 phase files implement both pre-staged file path indexing and multipart upload, treating recorded video files as the primary viva deliverable.
- **Recommended Option:** **Option A (Pre-Staged Server Directory + Web Upload for Recorded MP4 Footage)**
- **Reason for Recommendation:** In a university viva examination room, access to live physical RTSP campus CCTV streams is rarely available. Recorded MP4 files guarantee deterministic, reproducible test runs across all evaluation scenarios.
- **Documents Affected:** `PRD.md` Section 24.2, `SYSTEM_ARCHITECTURE.md`.
- **Modules / Members Affected:** M4 (Vaibhav), M3.
- **Consequence if Option A Selected:** 100% reliable offline academic presentation.
- **Consequence if Option B Selected:** High probability of network failure and RTSP camera unavailability during examination.
- **Team Agreement Required:** **YES (Formal Freeze Confirmation)**
- **Decision Owner / Discussion Group:** Full Team.
- **Final Decision:** `Final decision: PENDING TEAM DECISION`
- **Decision Date:** Scheduled for Team Decision Freeze Sync
- **Documents to Update After Freeze:** `PRD.md` Section 24.2.

---

### DEC-18: Keyframe Annotation & Bounding Box Rendering Strategy
- **Category:** **Category C: IMPLICITLY DECIDED — FREEZE REQUIRED**
- **Current Status:** IMPLICITLY DECIDED — AWAITING FORMAL FREEZE
- **Current Alternatives:**
  - *Option A (Canonical):* Server-Side Burn-in on Static Keyframe: M4 burns labeled bounding box overlays directly onto the saved JPEG keyframe snapshot using OpenCV, while saving clean, unannotated MP4 video clips.
  - *Option B:* Client-Side Canvas Dynamic Overlay: M4 saves clean JPEG frame; M3 draws bounding boxes dynamically using canvas/SVG overlays.
- **What Existing Documents Currently Say:**  
  `MODULE_INTERFACE_CONTRACT.md` Section 8.3 lists this as an open decision, with Vaibhav (M4) recommending Option A. M4 Phase 09 and `EVIDENCE_ALERTING_SPEC.md` implement Option A.
- **Recommended Option:** **Option A (Server-Side Annotated Keyframe JPEG + Clean MP4 Video Clip)**
- **Reason for Recommendation:** A burned-in keyframe creates an immutable, tamper-evident audit artifact that displays correctly in standard image viewers, email attachments, and PDF reports without requiring client-side rendering engines.
- **Documents Affected:** `MODULE_INTERFACE_CONTRACT.md` Section 8.3, `EVIDENCE_ALERTING_SPEC.md`.
- **Modules / Members Affected:** M4 (Owner — Vaibhav), M3.
- **Consequence if Option A Selected:** Keyframe snapshot is self-contained and universally viewable anywhere.
- **Consequence if Option B Selected:** Keyframe appears as an unannotated image if viewed outside the dashboard UI.
- **Team Agreement Required:** **YES (M3 and M4)**
- **Decision Owner / Discussion Group:** M4 (Vaibhav) and M3.
- **Final Decision:** `Final decision: PENDING TEAM DECISION`
- **Decision Date:** Scheduled for Team Decision Freeze Sync
- **Documents to Update After Freeze:** `MODULE_INTERFACE_CONTRACT.md` Section 8.3.

---

### DEC-19: Multiple Track Association Strategy Under Dense Spatial Proximity
- **Category:** **Category C: IMPLICITLY DECIDED — FREEZE REQUIRED**
- **Current Status:** IMPLICITLY DECIDED — AWAITING FORMAL FREEZE
- **Current Alternatives:**
  - *Option A (Canonical):* Greedy Nearest-Centroid Association above IoU threshold $0.25$.
  - *Option B:* Probabilistic Multi-Candidate Association with Confidence Weights.
- **What Existing Documents Currently Say:**  
  `MODULE_INTERFACE_CONTRACT.md` Section 8.2 lists this as open, with Vaibhav (M4) recommending Option A. M2 Phase 06 (`PHONE_DISTRACTION`) and Phase 07 (`NO_HELMET_MOTORCYCLE`) implement nearest centroid matching.
- **Recommended Option:** **Option A (Greedy Nearest-Centroid Association above IoU $0.25$)**
- **Reason for Recommendation:** Fast, deterministic, and easily debugged during evaluation. Multi-candidate probabilistic graphs add computational overhead without significant recall gain on standard corridor CCTV feeds.
- **Documents Affected:** `MODULE_INTERFACE_CONTRACT.md` Section 8.2, `AI_TRACKING_RULES_SPEC.md`.
- **Modules / Members Affected:** M2 (Owner), M1.
- **Consequence if Option A Selected:** Clean, simple rule logic executing in $\le 1.0	ext{ms}$.
- **Consequence if Option B Selected:** High algorithmic complexity and harder edge-case tracking.
- **Team Agreement Required:** **YES (M2 and M1)**
- **Decision Owner / Discussion Group:** M2 (Rule Engine Owner) and M1.
- **Final Decision:** `Final decision: PENDING TEAM DECISION`
- **Decision Date:** Scheduled for Team Decision Freeze Sync
- **Documents to Update After Freeze:** `MODULE_INTERFACE_CONTRACT.md` Section 8.2.

---

### DEC-20: Database Schema Migration Tooling
- **Category:** **Category C: IMPLICITLY DECIDED — FREEZE REQUIRED**
- **Current Status:** IMPLICITLY DECIDED — AWAITING FORMAL FREEZE
- **Current Alternatives:**
  - *Option A (Canonical):* Alembic Migration Tooling with an automated seed script (`app/db/seed.py`) using `metadata.create_all()` as a fallback for fresh local setups.
  - *Option B:* Raw manual SQL scripts.
- **What Existing Documents Currently Say:**  
  `DATABASE_SCHEMA.md` Section 5.2 lists migration tooling as TBD. M4 Phase 03 explicitly sets up Alembic environment (`alembic/`) with automated revision generation and baseline migration.
- **Recommended Option:** **Option A (Alembic with Seed Script Fallback)**
- **Reason for Recommendation:** Industry standard for Python SQLAlchemy development; enables version-controlled schema evolution without breaking local databases.
- **Documents Affected:** `DATABASE_SCHEMA.md` Section 5.2.
- **Modules / Members Affected:** M4 (Owner — Vaibhav).
- **Consequence if Option A Selected:** Predictable, repeatable schema initialization across all team laptops.
- **Consequence if Option B Selected:** High likelihood of schema drift and SQL syntax divergence between SQLite and PostgreSQL.
- **Team Agreement Required:** **NO (Module Internal — M4 Owner Confirms)**
- **Decision Owner / Discussion Group:** M4 (Vaibhav).
- **Final Decision:** `Final decision: PENDING TEAM DECISION`
- **Decision Date:** Scheduled for Team Decision Freeze Sync
- **Documents to Update After Freeze:** `DATABASE_SCHEMA.md` Section 5.2.

---

### DEC-21: Campus Video Dataset Collection Scope & Volume
- **Category:** **Category C: IMPLICITLY DECIDED — FREEZE REQUIRED**
- **Current Status:** IMPLICITLY DECIDED — AWAITING FORMAL FREEZE
- **Current Alternatives:**
  - *Option A (Canonical):* 30 to 45 minutes of total campus video footage across the 4 core scenarios (approx. 200–300 annotated keyframes).
  - *Option B:* $> 2	ext{ hours}$ of footage (1,000+ keyframes).
- **What Existing Documents Currently Say:**  
  `DATASET_AND_DATA_PLAN.md` Section 10.1 lists total hours as recommended: 30–45 minutes. M1 Phase 02 plans for 30–45 minutes of staged and observed video footage.
- **Recommended Option:** **Option A (30–45 Minutes Total Footage)**
- **Reason for Recommendation:** Feasible for a student team to record and annotate within 1 to 2 weeks while providing sufficient diversity of lighting, angles, and subject distances.
- **Documents Affected:** `DATASET_AND_DATA_PLAN.md` Section 10.1, `M1_AI_DETECTION/PHASE_02_CAMPUS_DATASET_ACQUISITION.md`.
- **Modules / Members Affected:** M1 (AI Engineer Owner) and Full Team.
- **Consequence if Option A Selected:** Realistic annotation workload on CVAT / Roboflow completed within sprint schedule.
- **Consequence if Option B Selected:** Severe data collection bottleneck delaying model training.
- **Team Agreement Required:** **YES (Full Team — Shared Video Recording Effort)**
- **Decision Owner / Discussion Group:** Full Team (Led by M1).
- **Final Decision:** `Final decision: PENDING TEAM DECISION`
- **Decision Date:** Scheduled for Team Decision Freeze Sync
- **Documents to Update After Freeze:** `DATASET_AND_DATA_PLAN.md` Section 10.1.

---

### DEC-22: Mobile Phone Detection Confidence Floor & Spatial Overlap
- **Category:** **Category C: IMPLICITLY DECIDED — FREEZE REQUIRED**
- **Current Status:** IMPLICITLY DECIDED — AWAITING FORMAL FREEZE
- **Current Alternatives:**
  - *Option A (Canonical):* Confidence floor $0.35$ and phone-to-person IoU overlap threshold $0.20$.
  - *Option B:* High confidence floor ($0.60$) and exact bounding box intersection.
- **What Existing Documents Currently Say:**  
  `DATASET_AND_DATA_PLAN.md` Section 10.2 and `AI_TRACKING_RULES_SPEC.md` Section 5.1 list these as configurable ranges ($0.30$–$0.45$ confidence, $0.15$–$0.30$ IoU).
- **Recommended Option:** **Option A (Confidence Floor $0.35$, Upper-Body IoU $0.20$)**
- **Reason for Recommendation:** Small hand-held mobile phones captured at $1080	ext{p}$ often yield detection confidences between $0.35$ and $0.50$. A strict $0.60$ threshold causes massive false negatives.
- **Documents Affected:** `DATASET_AND_DATA_PLAN.md` Section 10.2, `AI_TRACKING_RULES_SPEC.md` Section 5.1.
- **Modules / Members Affected:** M1 (Detection), M2 (Rules).
- **Consequence if Option A Selected:** Balances recall against false alarms when paired with M2's 30-frame temporal persistence filter.
- **Consequence if Option B Selected:** Misses $> 70\%$ of phone usage events in practice.
- **Team Agreement Required:** **YES (M1 and M2)**
- **Decision Owner / Discussion Group:** M1 and M2.
- **Final Decision:** `Final decision: PENDING TEAM DECISION`
- **Decision Date:** Scheduled for Team Decision Freeze Sync
- **Documents to Update After Freeze:** `AI_TRACKING_RULES_SPEC.md` Section 5.1.

---

### DEC-23: Deployment Target Environment Strategy
- **Category:** **Category C: IMPLICITLY DECIDED — FREEZE REQUIRED**
- **Current Status:** IMPLICITLY DECIDED — AWAITING FORMAL FREEZE
- **Current Alternatives:**
  - *Option A (Canonical):* Local Workstation Execution (Python virtual environment + Node.js Vite dev server) as the primary development and examination presentation platform; Docker Compose provided as an optional reproducible package.
  - *Option B:* Mandatory Docker container deployment for all development and evaluation.
- **What Existing Documents Currently Say:**  
  `TECH_STACK.md` Section 1.16 confirms local execution as primary, with Docker Compose as a milestone provisional option. M4 Phase 16 builds Docker Compose, while M4 Phase 17 and local runbooks prioritize native terminal execution.
- **Recommended Option:** **Option A (Local Virtualenv + Vite Dev Server as Primary; Docker as Secondary)**
- **Reason for Recommendation:** Bypasses Docker Desktop licensing, GPU passthrough complexities on Windows (WSL2 CUDA drivers), and heavy resource overhead during classroom demonstrations.
- **Documents Affected:** `TECH_STACK.md` Section 1.16, `FINAL_PROJECT_AUDIT.md`.
- **Modules / Members Affected:** Full Team (Led by M4).
- **Consequence if Option A Selected:** Every teammate can run the system natively with standard Python and Node.js.
- **Consequence if Option B Selected:** Team members without Docker/WSL2 cannot run or test the system.
- **Team Agreement Required:** **YES (Formal Freeze Confirmation)**
- **Decision Owner / Discussion Group:** Full Team.
- **Final Decision:** `Final decision: PENDING TEAM DECISION`
- **Decision Date:** Scheduled for Team Decision Freeze Sync
- **Documents to Update After Freeze:** `TECH_STACK.md` Section 1.16.

---

### DEC-24: Automated Face Blurring in Exported Evidence Clips
- **Category:** **Category D: NOT ACTUALLY A DECISION (PHASE 2 ROADMAP EXTENSION)**
- **Current Status:** CLASSIFIED AS NON-BLOCKING / PHASE 2 EXTENSION
- **Current Alternatives:**
  - *Option A:* Deferred to Phase 2 / Post-Project Roadmap.
  - *Option B:* Mandatory deliverable for MVP viva demonstration.
- **What Existing Documents Currently Say:**  
  `PRD.md` Section 24.5 lists this as an open product decision. In contrast, `PROJECT_CONTEXT.md` Section 6, `EVIDENCE_ALERTING_SPEC.md` Section 7.2, and `FINAL_PROJECT_AUDIT.md` Section 23 explicitly classify face blurring as an **Optional / Phase 2 Post-MVP Extension**.
- **Recommended Option:** **Option A (Formally Defer to Phase 2)**
- **Reason for Recommendation:** Running secondary face detection and Gaussian blurring on every frame during FFmpeg encoding adds significant computational latency and risk of failure without impacting core violation detection logic.
- **Documents Affected:** `PRD.md` Section 24.5, `EVIDENCE_ALERTING_SPEC.md` Section 7.2.
- **Modules / Members Affected:** M4 (Evidence Owner), M1.
- **Consequence if Option A Selected:** Core evidence pipeline remains lean and fast; face blurring documented as an ethical future enhancement.
- **Consequence if Option B Selected:** Adds 2–3 weeks of OpenCV blurring integration and performance debugging to M4's critical path.
- **Team Agreement Required:** **NO (Confirmed as Non-Core by Authority Documents)**
- **Decision Owner / Discussion Group:** Full Team.
- **Final Decision:** `Final decision: DEFERRED TO PHASE 2 (NON-BLOCKING)`
- **Decision Date:** Documented Baseline
- **Documents to Update After Freeze:** `PRD.md` Section 24.5 (Close item as deferred).

---

### DEC-25: Pillion Rider Helmet Tracking on Motorcycles
- **Category:** **Category D: NOT ACTUALLY A DECISION (PHASE 2 ROADMAP EXTENSION)**
- **Current Status:** CLASSIFIED AS NON-BLOCKING / PHASE 2 EXTENSION
- **Current Alternatives:**
  - *Option A:* Evaluate primary motorcycle rider only (MVP baseline).
  - *Option B:* Detect and track multiple riders (driver + pillion) on a single motorcycle.
- **What Existing Documents Currently Say:**  
  `AI_TRACKING_RULES_SPEC.md` Section 5.2 explicitly classifies pillion rider tracking as **[Recommended for Phase 2]**. M2 Phase 07 (`NO_HELMET_MOTORCYCLE`) explicitly focuses on associating the nearest person track with the motorcycle bounding box.
- **Recommended Option:** **Option A (Primary Driver Only for MVP Baseline)**
- **Reason for Recommendation:** Tracking multiple closely overlapping human bounding boxes seated on a single moving motorcycle requires complex 3D spatial partitioning that frequently fails under standard 2D IoU tracking.
- **Documents Affected:** `AI_TRACKING_RULES_SPEC.md` Section 5.2.
- **Modules / Members Affected:** M2 (Rule Engine Owner).
- **Consequence if Option A Selected:** Reliable helmet detection demonstration with clear academic boundary.
- **Consequence if Option B Selected:** High rate of ID switches and false violation triggers on campus motorcycles.
- **Team Agreement Required:** **NO (Confirmed as Non-Core by Technical Spec)**
- **Decision Owner / Discussion Group:** M2.
- **Final Decision:** `Final decision: DEFERRED TO PHASE 2 (NON-BLOCKING)`
- **Decision Date:** Documented Baseline
- **Documents to Update After Freeze:** `AI_TRACKING_RULES_SPEC.md` Section 5.2.

---

### DEC-26: Advanced Action Recognition, Pose Estimation, and Violence Detection
- **Category:** **Category D: NOT ACTUALLY A DECISION (EXPLICITLY OUT OF SCOPE)**
- **Current Status:** EXPLICITLY OUT OF SCOPE
- **Current Alternatives:**
  - *Option A:* Excluded from project scope (Strictly 2D Object Detection + ByteTrack + Heuristic Rule Engines).
  - *Option B:* Integrate 3D skeleton pose models (YOLOv8-pose / MediaPipe) or action recognition models (SlowFast / VideoMAE).
- **What Existing Documents Currently Say:**  
  `PROJECT_CONTEXT.md` Section 2 and `PRD.md` Section 7 explicitly designate physical altercations, fighting detection, and skeleton pose estimation as **STRICTLY OUT OF SCOPE** due to excessive GPU compute requirements and high false-positive rates.
- **Recommended Option:** **Option A (Preserve Out-of-Scope Boundary)**
- **Reason for Recommendation:** Prevents fatal scope creep in a 12-week B.Tech project; monocular 2D object detection and bounding-box tracking are fully sufficient for institutional safety rules.
- **Documents Affected:** `PROJECT_CONTEXT.md`, `PRD.md`.
- **Modules / Members Affected:** All Members.
- **Consequence if Option A Selected:** Project stays strictly within achievable 12-week boundaries.
- **Consequence if Option B Selected:** Severe risk of incomplete delivery and failure during final university examination.
- **Team Agreement Required:** **NO (Already Frozen Baseline Constraint)**
- **Decision Owner / Discussion Group:** Full Team.
- **Final Decision:** `Final decision: OUT OF SCOPE (FROZEN)`
- **Decision Date:** Documented Baseline
- **Documents to Update After Freeze:** None (Already authoritative).

---

### DEC-27: Multi-Camera Person Re-Identification (Re-ID Across Non-Overlapping Views)
- **Category:** **Category D: NOT ACTUALLY A DECISION (EXPLICITLY OUT OF SCOPE)**
- **Current Status:** EXPLICITLY OUT OF SCOPE
- **Current Alternatives:**
  - *Option A:* Independent single-camera tracking (each camera maintains its own isolated `track_id` pool).
  - *Option B:* Global cross-camera Re-ID neural feature matching.
- **What Existing Documents Currently Say:**  
  `PROJECT_CONTEXT.md` Section 2 and `AI_TRACKING_RULES_SPEC.md` Section 1 explicitly restrict tracking to single-camera domains. Cross-camera Re-ID is documented as out of scope.
- **Recommended Option:** **Option A (Preserve Single-Camera Domain Boundary)**
- **Reason for Recommendation:** Cross-camera Re-ID across non-overlapping campus cameras requires deep metric learning feature extraction and gallery databases, which are outside major project deliverables.
- **Documents Affected:** `PROJECT_CONTEXT.md`, `AI_TRACKING_RULES_SPEC.md`.
- **Modules / Members Affected:** M2, M4.
- **Consequence if Option A Selected:** Clean, decoupled tracking per video stream.
- **Consequence if Option B Selected:** Enormous computational overhead and unachievable research complexity.
- **Team Agreement Required:** **NO (Already Frozen Baseline Constraint)**
- **Decision Owner / Discussion Group:** Full Team.
- **Final Decision:** `Final decision: OUT OF SCOPE (FROZEN)`
- **Decision Date:** Documented Baseline
- **Documents to Update After Freeze:** None.

---

### DEC-28: Mobile Responsive Viewport Support for Administrative Web UI
- **Category:** **Category D: NOT ACTUALLY A DECISION (PHASE 2 ROADMAP EXTENSION)**
- **Current Status:** CLASSIFIED AS NON-BLOCKING / PHASE 2 EXTENSION
- **Current Alternatives:**
  - *Option A:* Desktop browser target ($1920 	imes 1080$ and $1366 	imes 768$ monitors in proctorial control rooms) as primary MVP deliverable.
  - *Option B:* Full mobile responsive layout (smartphones / tablets).
- **What Existing Documents Currently Say:**  
  `FRONTEND_SPEC.md` Section 4.3 explicitly classifies mobile viewport support as **[Recommended for Phase 2]**, noting that control room monitoring is inherently a desktop monitor activity.
- **Recommended Option:** **Option A (Desktop Browser Target as MVP Baseline)**
- **Reason for Recommendation:** Complex canvas zone polygon editing and multi-camera grids are impractical on small mobile touchscreens and not requested by institutional evaluators.
- **Documents Affected:** `FRONTEND_SPEC.md` Section 4.3.
- **Modules / Members Affected:** M3 (Frontend Owner).
- **Consequence if Option A Selected:** M3 focuses on high-polish desktop UI, responsive grid layouts, and smooth HTML5 canvas performance.
- **Consequence if Option B Selected:** Substantial extra CSS media-query work with minimal presentation value.
- **Team Agreement Required:** **NO (Confirmed as Non-Core by Frontend Spec)**
- **Decision Owner / Discussion Group:** M3.
- **Final Decision:** `Final decision: DEFERRED TO PHASE 2 (NON-BLOCKING)`
- **Decision Date:** Documented Baseline
- **Documents to Update After Freeze:** `FRONTEND_SPEC.md` Section 4.3.

---

## 4. Contradiction Audit Across Project Documentation

The audit detected 5 specific contradictions across upstream planning documents, technical specifications, and downstream implementation plans:

### CONTR-01: Number of Core Violation Rules for Mandatory Evaluation
- **Documents Involved:** `PRD.md` Section 24.1 vs `PROJECT_CONTEXT.md` Section 2 vs M2 Implementation Plan (`docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/`).
- **Exact Issue:** `PRD.md` states: *"Which specific 4 rules among the 6 candidates form the mandatory final evaluation suite?"*, implying an unresolved choice. `PROJECT_CONTEXT.md` lists 4 specific campus rules. However, M2's implementation plan contains completed implementation phases for all 6 rules (Phases 05, 06, 07, 08, 11, 12).
- **Why It Matters:** Creates confusion during testing and final defense regarding whether the team is held accountable for evaluating 4 rules or 6 rules.
- **Authoritative Document After Resolution:** `CROSS_TRACK_RECONCILIATION.md` and `AI_TRACKING_RULES_SPEC.md`.
- **Required Follow-up Update:** Explicitly designate Rules 1–4 as the **Mandatory Core Evaluation Suite** and Rules 5 & 6 as **Completed Secondary / Extension Rules**.

---

### CONTR-02: Technology Status: "Confirmed Decision" vs "Provisional / Open"
- **Documents Involved:** `TECHNICAL_DECISION_LOG.md` (ADRs 001–009) vs `TECH_STACK.md` Section 4 vs `PROJECT_CONTEXT.md` Section 6.
- **Exact Issue:** `TECHNICAL_DECISION_LOG.md` records YOLOv8, ByteTrack, React 18, SQLite WAL, and Normalized Coordinates as formal "Accepted" ADRs. However, `TECH_STACK.md` still labels them as "Provisional" or "Technology Decisions Still To Be Finalized".
- **Why It Matters:** Gives external reviewers the false impression that foundational technical choices are still undecided when downstream code is already written.
- **Authoritative Document After Resolution:** `TECHNICAL_DECISION_LOG.md`.
- **Required Follow-up Update:** Update `TECH_STACK.md` Section 1 and Section 4 to mark all accepted ADR choices as "Confirmed Decisions".

---

### CONTR-03: Spatial Coordinate Normalization Standard Discrepancy
- **Documents Involved:** `SYSTEM_ARCHITECTURE.md` Section 14.3 vs `MODULE_INTERFACE_CONTRACT.md` Section 1.1 vs `FRONTEND_SPEC.md` Section 2.
- **Exact Issue:** `SYSTEM_ARCHITECTURE.md` describes coordinate normalization as an open choice between pixel coordinates and normalized $[0.0, 1.0]$ coordinates. `MODULE_INTERFACE_CONTRACT.md` outputs pixel coordinates from M1, while zone vertices in M3/M4 are normalized.
- **Why It Matters:** Risk of coordinate scaling bugs if developers do not know where conversion takes place.
- **Authoritative Document After Resolution:** `MODULE_INTERFACE_CONTRACT.md` Section 1 & `TECHNICAL_DECISION_LOG.md` ADR-008.
- **Required Follow-up Update:** Update `SYSTEM_ARCHITECTURE.md` Section 14.3 to explicitly state the hybrid standard: M1 outputs pixel bounding boxes, M2 Input Adapter converts them to normalized $[0.0, 1.0]$, and all zone definitions and downstream events use normalized $[0.0, 1.0]$.

---

### CONTR-04: Evidence Video Clip Buffer Duration Disparity
- **Documents Involved:** `PRD.md` Section 24.3 vs `EVIDENCE_ALERTING_SPEC.md` Section 7.1 vs high-level overview summaries.
- **Exact Issue:** Some summary sentences mention "5 seconds before and 5 seconds after", while `EVIDENCE_ALERTING_SPEC.md` formally defines $T_{	ext{pre}} = 3.0	ext{s}$ and $T_{	ext{post}} = 5.0	ext{s}$ ($8.0	ext{s}$ total).
- **Why It Matters:** Affects in-memory FIFO buffer frame allocation (240 frames vs 300 frames) and memory budgeting on student laptops.
- **Authoritative Document After Resolution:** `EVIDENCE_ALERTING_SPEC.md` Section 1 & Section 7.1.
- **Required Follow-up Update:** Harmonize all summary sentences across `PRD.md` and `PROJECT_CONTEXT.md` to reference the canonical $3.0	ext{s}$ pre-roll $+ 5.0	ext{s}$ post-roll ($8.0	ext{s}$ total) default.

---

### CONTR-05: HTML5 Video Streaming Authentication Strategy
- **Documents Involved:** `BACKEND_API_SPEC.md` Section 9.3 vs `FRONTEND_SPEC.md` Section 2 vs `BACKEND_API_SPEC.md` Section 2.
- **Exact Issue:** `BACKEND_API_SPEC.md` Section 9.3 lists static media authentication as an open decision. Section 2 states that all `/api/v1/*` endpoints require `Authorization: Bearer <token>`. Meanwhile, `FRONTEND_SPEC.md` mounts a native HTML5 `<video src="...">` element which cannot send custom HTTP authorization headers.
- **Why It Matters:** Video playback in the browser will fail with `401 Unauthorized` if M4 requires Bearer headers on video streaming routes.
- **Authoritative Document After Resolution:** `BACKEND_API_SPEC.md` Section 6 & Section 9.3.
- **Required Follow-up Update:** Formalize query token (`?token=...`) support on `/api/v1/evidence/clips/{filename}` in `BACKEND_API_SPEC.md` and update `M3_FRONTEND/PHASE_07_EVIDENCE_MEDIA_VIEWER_PLAYER.md`.

---

## 5. Hidden Assumptions Audit

This section documents where downstream implementation tracks have already implemented concrete options while upstream planning specifications still describe them as "provisional", "TBD", or "open":

1. **Downstream M1 Tracks Assume YOLOv8 (`yolov8n` / `yolov8s`):**  
   M1 Phases 01, 03, and 05 explicitly import `ultralytics` and load `yolov8n.pt`, while `TECH_STACK.md` Section 1.3 still marks YOLO family as "Provisional".
2. **Downstream M2 Tracks Assume ByteTrack:**  
   M2 Phases 02, 03, and 04 implement `byte_tracker.py` using 8-state Kalman filters and dual-threshold IoU matching, while `TECH_STACK.md` Section 4.2 still lists BoT-SORT under evaluation.
3. **Downstream M3 Tracks Assume React 18, Vite, and Vitest:**  
   All 16 M3 phase files use React JSX, Vite aliases, and Vitest test fixtures, while `TECH_STACK.md` Section 4.4 describes the frontend framework as open.
4. **Downstream M4 Tracks Assume SQLite WAL Mode & Single-Process Concurrency:**  
   M4 Phase 03 configures `aiosqlite` with WAL pragma and M4 Phase 07 configures the single-process `PipelineRunner` with background worker threads, while `SYSTEM_ARCHITECTURE.md` Section 14.1 still lists single vs dual process as open.
5. **Downstream M4 Tracks Assume Server-Side Burned Keyframe:**  
   M4 Phase 09 implements OpenCV bounding box drawing on JPEG keyframe export, while `MODULE_INTERFACE_CONTRACT.md` Section 8.3 marks keyframe annotation responsibility as open.

---

## 6. Decision Dependency Map

The following dependency graph illustrates the critical relationships between architectural choices and demonstrates which decisions must be closed first:

```
[DEC-01: Core Rule Set Selection]
        │
        ├──▶ [DEC-21: Campus Video Collection Scope] ──▶ [M1 Phase 02]
        │
        └──▶ [DEC-14: Rule Threshold Defaults] ────────▶ [M2 Phases 05-12]

[DEC-04: YOLOv8 Architecture Freeze]
        │
        └──▶ [DEC-02: Model Variant & Size (nano vs small)] ──▶ [M1 Phase 05 Training]
                    │
                    └──▶ [M1-to-M2 Ingestion Handoff]

[DEC-05: ByteTrack Tracker Freeze]
        │
        └──▶ [DEC-19: Track Association Strategy] ────▶ [M2 Tracking Sprints]

[DEC-07: React 18 + Vite Frontend Freeze]
        │
        ├──▶ [DEC-08: TailwindCSS Design System] ─────▶ [M3 UI Layouts]
        │
        ├──▶ [DEC-09: Vitest Testing Framework] ──────▶ [M3 Unit Testing]
        │
        └──▶ [DEC-03: HTML5 Video Authentication] ────▶ [M3/M4 Media Streaming]

[DEC-06: SQLite WAL Database Freeze]
        │
        └──▶ [DEC-20: Alembic Migration Tooling] ─────▶ [M4 Backend Services]

[DEC-10: Single-Process Execution Freeze]
        │
        ├──▶ [DEC-13: Evidence FFmpeg Mode] ──────────▶ [M4 Evidence Pipeline]
        │
        └──▶ [DEC-15: 3s+5s Buffer Durations] ────────▶ [M4 FIFO Buffer Size]
```

### Critical Path Sequence:
1. **Decision Gate 1 (Stack & Scope Confirmation):** DEC-01 (Rules) + DEC-04 (YOLO) + DEC-05 (Tracker) + DEC-07 (Frontend) + DEC-06 (Database).
2. **Decision Gate 2 (Interface & Media Alignment):** DEC-02 (Model Size) + DEC-03 (Video Auth) + DEC-11 (Coordinates) + DEC-12 (Bounding Box format).
3. **Decision Gate 3 (Runtime & Persistence Defaults):** DEC-10 (Concurrency) + DEC-13 (FFmpeg) + DEC-14 (Thresholds) + DEC-15 (Clip Buffers).

---

## 7. Separation of Core Decisions from Future Features

To protect project velocity and prevent scope creep, the following table formally separates mandatory core MVP decisions from non-blocking future roadmap extensions:

| Domain / Feature | MVP Core Scope (Must Freeze Now) | Phase 2 / Future Roadmap (Non-Blocking) |
| :--- | :--- | :--- |
| **Violation Rules** | 4 Core Rules (Restricted Area, Phone, Helmet, Crowd) | Rule 5 (Tripwire) & Rule 6 (Running) treated as extensions |
| **Object Detection** | 2D Bounding Boxes (`person`, `phone`, `motorcycle`, `helmet`) | Additional classes (`backpack`, `lab_coat`, `face_mask`) |
| **Tracking Domain** | Single-camera tracking per video stream | Cross-camera multi-camera person Re-Identification |
| **Action Recognition** | Bounding box spatial heuristics & centroid velocity | 3D skeleton pose estimation, fighting/violence detection |
| **Privacy / Ethics** | Non-punitive UI terminology & human review workflow | Automated OpenCV/YOLO face blurring on exported video |
| **Helmet Rule Scope** | Primary motorcycle driver compliance | Pillion rider multi-passenger helmet association |
| **Media Delivery** | In-app WebSocket alerts, keyframe snapshot, MP4 clip | External SMS, WhatsApp, institutional SMTP email alerts |
| **UI Responsiveness** | Desktop monitor viewports ($1920 	imes 1080$, $1366 	imes 768$) | Mobile touch smartphone / tablet responsive layouts |
| **Deployment** | Local workstation native execution (Python + Vite) | Mandatory multi-container Docker Compose / Kubernetes |

---

## 8. Vaibhav / M4 Technical Governance Boundaries

In accordance with institutional project guidelines and team collaboration protocols:

1. **Role Definition:**  
   Vaibhav is strictly designated as **M4 — Integration / Backend / System Engineer**.
2. **Technical Ownership Scope:**  
   Vaibhav owns the backend REST/WebSocket services, SQLite database schema, Alembic migrations, pipeline orchestrator runner, evidence clipping worker, repository Git coordination, reviewing/merging pull requests, and verifying cross-track interface compatibility.
3. **Shared Architectural Authority:**  
   Vaibhav is **NOT** the formal project manager, team manager, or sole technical authority. He does not possess unilateral veto power over team choices.
4. **All-Team Agreement Requirement:**  
   All team-level architecture, technology selection, scope reduction, or contract alteration choices (specifically Category A decisions: DEC-01, DEC-02, DEC-03) **require explicit consensus and formal agreement across all 4 members (M1, M2, M3, and Vaibhav — M4)**.

---

## 9. Team Decision Checklist

The following compact checklist contains **only the 3 critical decisions** that require explicit team discussion, voting, and unanimous agreement before the implementation baseline can be frozen:

---

### [ ] DEC-01: Core Violation Rule Set for Evaluation Suite
- **Current Options:**  
  - *Option A (Recommended):* Exactly 4 Core Rules mandatory for MVP evaluation: (1) Restricted Zone Entry, (2) Phone Distraction, (3) Helmet Violation, (4) Overcrowding. Rules 5 & 6 (Line Crossing, Running) designated as secondary stretch goals.  
  - *Option B:* All 6 Rules mandatory for core evaluation.
- **Recommended Option:** **Option A**
- **Why:** Guarantees $\ge 85\%$ detection accuracy and reliable demo performance under student hardware constraints while keeping Rules 5 & 6 as completed stretch demonstrations.
- **Affected Modules:** M2 (Owner), M1, M3, M4.
- **Who Must Agree:** **All Team Members (M1, M2, M3, M4 — Vaibhav)**
- **Blocking Implementation?** **YES**

---

### [ ] DEC-02: Specific YOLO Model Variant & Size
- **Current Options:**  
  - *Option A (Recommended):* Dual-Checkpoint Strategy: `yolov8n` for development, CPU testing, and baseline pipeline; `yolov8s` for fine-tuning on custom campus dataset.  
  - *Option B:* `yolov8n` exclusively across all phases.  
  - *Option C:* `yolov8m` exclusively.
- **Recommended Option:** **Option A**
- **Why:** Enables teammates without dedicated GPUs to run the full pipeline on CPU, while primary presentation workstation runs fine-tuned `yolov8s` for superior small-object detection (phones and helmets).
- **Affected Modules:** M1 (Owner), M4 (Vaibhav).
- **Who Must Agree:** **M1 (AI Engineer) and M4 (Vaibhav — Pipeline Lead)**
- **Blocking Implementation?** **YES**

---

### [ ] DEC-03: Static Media Authentication for HTML5 Evidence Video Streaming
- **Current Options:**  
  - *Option A (Recommended):* Short-Lived Query Token (`/api/v1/evidence/clips/{filename}?token=...`): Backend validates token or session cookie, allowing native browser `<video src="...">` elements to stream media with byte-range scrubbing.  
  - *Option B:* Public static media directory with obscure UUID filenames.  
  - *Option C:* Axios binary blob fetch with Bearer headers (requires buffering entire video before playback).
- **Recommended Option:** **Option A**
- **Why:** Standard HTML5 `<video>` tags cannot inject Bearer authorization headers; Option A preserves sub-second progressive video playback and native scrubber controls.
- **Affected Modules:** M3 (Frontend Owner), M4 (Backend Owner — Vaibhav).
- **Who Must Agree:** **M3 (Frontend Engineer) and M4 (Vaibhav — Backend Engineer)**
- **Blocking Implementation?** **YES**

---

## 10. Recommended Next Steps

1. **Conduct Formal Team Decision Freeze Sync:**  
   Convene a 4-member sync to vote on and freeze DEC-01, DEC-02, and DEC-03 using the checklist above.
2. **Execute Documentation Synchronization Pass:**  
   Once decisions are recorded, update `PRD.md`, `TECH_STACK.md`, `SYSTEM_ARCHITECTURE.md`, and `MODULE_INTERFACE_CONTRACT.md` to remove all provisional and TBD markers, elevating the status to:  
   `IMPLEMENTATION READINESS: READY — NO MATERIAL OPEN DECISIONS`.
3. **Begin Milestone 1 Development Sprints:**  
   Commence parallel coding across M1, M2, M3, and M4 with 100% frozen, unambiguous contracts.
