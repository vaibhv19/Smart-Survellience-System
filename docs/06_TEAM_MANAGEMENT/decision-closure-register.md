# Canonical Project Decision Closure Register

**Integration Lead:** Vaibhav — M4  
**Scope:** Project-Wide (`docs/01_PROJECT_PLANNING` through `docs/06_TEAM_MANAGEMENT`)  
**Governance:** Shared Team Consensus (M1, M2, M3, M4 — Vaibhav)

---

## 1. Executive Summary

This register is the authoritative inventory of all technical, architectural, and scope decisions across the project. It clarifies choices, resolves contradictions, and records the frozen baseline for implementation sprints.

### 1.1 Decision Inventory Summary

| Metric | Count | Details |
|---|---|---|
| **Total Decisions Audited** | **28** | All technical, architectural, and scope choices evaluated |
| **Category A: Team Decision Required** | **3** | Critical decisions requiring formal team vote and consensus |
| **Category B: Documentation Cleanup** | **2** | Already agreed in code; docs updated to reflect alignment |
| **Category C: Implicitly Decided — Freeze Required** | **18** | Downstream code already built this way; formal freeze needed |
| **Category D: Future Scope / Non-Blocking** | **5** | Explicitly out of scope or deferred to Phase 2 |
| **Contradictions Identified & Resolved** | **5** | Discrepancies between upstream specs and downstream code |

### 1.2 Readiness Assessment

- **Synopsis & Proposal:** **READY** — Core narrative (YOLOv8 → ByteTrack → Spatio-temporal rules → FastAPI/SQLite → React dashboard) is synchronized across PRD, Tech Stack, and Architecture docs.
- **Implementation Baseline:** **READY** — Core choices (YOLOv8, ByteTrack, SQLite WAL, React 18 + Vite, single-process runner) are confirmed.

---

## 2. Decision Categories

- **Category A (Team Decision Required):** Critical choices needing explicit team vote (DEC-01, DEC-02, DEC-03).
- **Category B (Documentation Cleanup):** Team already aligned; documentation synchronized.
- **Category C (Implicitly Decided — Freeze Required):** Implemented in code; formally confirmed as baseline.
- **Category D (Future / Non-Blocking):** Out of scope or deferred to Phase 2.

---

## 3. Critical Category A Decisions (Team Vote Required)

### DEC-01: Core Violation Rule Set for Evaluation Suite
- **Category:** Category A — **RESOLVED / FROZEN**
- **Decision:** **Option A Adopted — Exactly 4 Core Rules:**
  1. Smoking Cue (`HIGH`)
  2. Helmet Violation (`HIGH`)
  3. Restricted-Area Entry (`MEDIUM`)
  4. No-Parking (`LOW/MEDIUM`)
- **Rationale:** Mobile-phone usage and crowd gathering are non-core extensions. Focusing on 4 rules ensures $\ge 85\%$ accuracy and reliable live demo under student hardware constraints.
- **Affected:** M1, M2, M3, M4 | `prd.md`, `ai-tracking-rules-spec.md`, `evaluation-plan.md`.

### DEC-02: YOLO Model Variant & Size (`yolov8n` vs `yolov8s` vs `yolov8m`)
- **Category:** Category A — **RESOLVED / FROZEN**
- **Decision:** **Option A Adopted — Dual-Checkpoint Strategy:**
  - `yolov8n` (nano, 3.2M params): Local CPU testing, development baseline, fast iteration.
  - `yolov8s` (small, 11.2M params): Custom fine-tuning for presentation workstation (better detection of small cues like cigarettes and helmets).
- **Rationale:** Allows team members without GPUs to run the full pipeline on CPU while providing high accuracy for final viva presentation.
- **Affected:** M1, M4 | `tech-stack.md`, M1 Phase docs.

### DEC-03: Media Authentication for HTML5 Evidence Video Streaming
- **Category:** Category A — **RESOLVED / FROZEN**
- **Decision:** **Option A Adopted — Short-Lived Query Token:**
  - URL format: `/api/v1/evidence/clips/{filename}?token=...`
- **Rationale:** Standard browser `<video src="...">` elements cannot send HTTP `Authorization: Bearer` headers. Query tokens allow progressive MP4 streaming, byte-range seeking, and authenticated access.
- **Affected:** M3, M4 | `backend-api-spec.md`, `frontend-spec.md`.

---

## 4. Complete Decisions Register (DEC-04 to DEC-28)

| ID | Topic | Category | Adopted Decision | Rationale | Owner / Docs |
|---|---|---|---|---|---|
| **DEC-04** | Object Detection Framework | Cat C | **Ultralytics YOLOv8** | Anchor-free split-head, PyTorch ecosystem, fast inference. | M1 (`tech-stack.md`) |
| **DEC-05** | Multi-Object Tracking Engine | Cat C | **ByteTrack** | CPU real-time (>60 FPS), zero GPU VRAM for Re-ID, ideal for static CCTV. | M2 (`tech-stack.md`) |
| **DEC-06** | Database Engine | Cat C | **SQLite with WAL Mode** (PostgreSQL-ready via SQLAlchemy) | Zero install friction for evaluators; WAL handles concurrent async writes. | M4 (`tech-stack.md`, `database-schema.md`) |
| **DEC-07** | Frontend Framework | Cat C | **React 18 + Vite + TypeScript** | Rich canvas ecosystem, fast HMR, strong typing. | M3 (`tech-stack.md`, `frontend-spec.md`) |
| **DEC-08** | Component Styling | Cat C | **TailwindCSS + Lucide Icons** | Lightweight, utility-first styling; clean custom color tokens. | M3 (`frontend-spec.md`) |
| **DEC-09** | Frontend Unit Testing | Cat B | **Vitest + React Testing Library** | Shares Vite config directly without Babel complexity. | M3 (`tech-stack.md`) |
| **DEC-10** | Concurrency & Execution Model | Cat C | **Single-Process + Worker Thread** | OpenCV, M1, and M2 run in worker thread; thread-safe `asyncio.Queue` to FastAPI. No Redis needed. | M4 (`system-architecture.md`) |
| **DEC-11** | Coordinate System Standard | Cat B | **Normalized $[0.0, 1.0]$** | Resolution independence across UI and backend; M1 emits normalized boxes and M2 validates bounds. | All (`module-interface-contract.md`) |
| **DEC-12** | Bounding Box Format | Cat C | **`[x1, y1, x2, y2]`** (corners) | Directly matches OpenCV and ByteTrack; avoids redundant center-to-corner math. | M1, M2, M4 (`module-interface-contract.md`) |
| **DEC-13** | Video Clip Transcoding | Cat C | **System FFmpeg with `imageio-ffmpeg` Fallback** | Runs system FFmpeg if on PATH; falls back to bundled Python binary if missing. | M4 (`system-architecture.md`) |
| **DEC-14** | Violation Default Thresholds | Cat C | **Frozen Baseline Defaults** (DB Configurable) | Smoking: $\ge 3.0$s (60/90 frames); Helmet: $\ge 1.0$s; Zone: $\ge 2.0$s; Parking: $\ge 5.0$s. | M2, M4 (`ai-tracking-rules-spec.md`) |
| **DEC-15** | Evidence Buffer Duration | Cat C | **3s Pre-Roll + 5s Post-Roll** (8s total) | Fits within 240 frames (~250MB downscaled in RAM); prevents laptop memory exhaustion. | M4 (`evidence-alerting-spec.md`) |
| **DEC-16** | Alert Channels Scope | Cat C | **WebSocket + Audio Chime + Navbar Badge** | Offline-safe in examination room; eliminates external SMS/SMTP failure risks. | M3, M4 (`prd.md`) |
| **DEC-17** | Video Ingestion Delivery | Cat C | **Pre-Staged Server MP4 + UI Web Upload** | Guarantees deterministic, reproducible runs during viva without physical CCTV. | M4, M3 (`prd.md`) |
| **DEC-18** | Keyframe Rendering | Cat C | **Server-Side Burned-In JPEG + Clean MP4** | Immutable audit artifact viewable anywhere; video remains clean for review. | M4, M3 (`module-interface-contract.md`) |
| **DEC-19** | Dense Track Association | Cat C | **Greedy Nearest-Centroid (IoU $\ge 0.25$)** | Fast ($\le 1$ms), deterministic, avoids complex multi-hypothesis graphs. | M2 (`ai-tracking-rules-spec.md`) |
| **DEC-20** | Database Migrations | Cat C | **Alembic + `seed.py` Fallback** | Standard schema migrations; fallback initializes fresh databases cleanly. | M4 (`database-schema.md`) |
| **DEC-21** | Video Dataset Scope | Cat C | **30–45 Mins Total (200–300 Keyframes)** | Feasible annotation workload for 4-person team across 4 core scenarios. | M1 (`dataset-and-data-plan.md`) |
| **DEC-22** | Smoking Detection Threshold | Cat C | **Conf $\ge 0.35$ + Upper 60% Body + $\ge 3.0$s (60/90 Frames)** | Balances recall for small cigarette cues while filtering single-frame false positives. | M1, M2 (`ai-tracking-rules-spec.md`) |
| **DEC-23** | Deployment Environment | Cat C | **Local Virtualenv + Vite Dev Server** | Simple local setup; optional Docker Compose provided for packaging. | All (`tech-stack.md`) |
| **DEC-24** | Automated Face Blurring | Cat D | **Deferred to Phase 2 (Non-Blocking)** | Heavy per-frame overhead; documented as future privacy roadmap item. | M4 (`prd.md`, `evidence-alerting-spec.md`) |
| **DEC-25** | Pillion Helmet Tracking | Cat D | **Deferred to Phase 2 (Non-Blocking)** | Focus on primary driver; 3D multi-rider occlusion is non-core. | M2 (`ai-tracking-rules-spec.md`) |
| **DEC-26** | Violence & Pose Estimation | Cat D | **Explicitly Out of Scope** | Heavy GPU requirement, high false positives; outside 12-week B.Tech scope. | All (`prd.md`, `project-context.md`) |
| **DEC-27** | Multi-Camera Person Re-ID | Cat D | **Explicitly Out of Scope** | Single-camera domains only; cross-camera gallery matching excluded. | M2, M4 (`project-context.md`) |
| **DEC-28** | Mobile Responsive UI | Cat D | **Deferred to Phase 2 (Non-Blocking)** | Desktop control room monitors ($1920\times 1080$, $1366\times 768$) prioritized. | M3 (`frontend-spec.md`) |

---

## 5. Contradiction Audit & Resolutions

| ID | Issue Found | Documents Involved | Resolution | Authoritative Document |
|---|---|---|---|---|
| **CONTR-01** | Rule count discrepancy (4 vs 6 core rules) | `prd.md` vs `project-context.md` vs M2 Phases | Exactly **4 rules** are core evaluation deliverables. Rules 5 & 6 are modular extensions. | `ai-tracking-rules-spec.md`, `cross-track-reconciliation.md` |
| **CONTR-02** | Technology status ("Provisional" vs "Confirmed") | `technical-decision-log.md` vs `tech-stack.md` | Marked all accepted ADRs (YOLOv8, ByteTrack, SQLite, React 18) as **Confirmed Decisions**. | `technical-decision-log.md` |
| **CONTR-03** | Pixel vs Normalized coordinate standard | `system-architecture.md` vs `module-interface-contract.md` | **Normalized Contract:** M1 emits normalized $[0.0, 1.0]$ boxes per Contract 1; M2 adapter validates bounds for zones, contracts, and UI. | `module-interface-contract.md` (ADR-008) |
| **CONTR-04** | Evidence clip buffer duration disparity | `prd.md` (5s+5s) vs `evidence-alerting-spec.md` (3s+5s) | Standardized on **3.0s pre-roll + 5.0s post-roll** (8.0s total) for RAM efficiency. | `evidence-alerting-spec.md` (ADR-004) |
| **CONTR-05** | Video stream authentication in browser | `backend-api-spec.md` vs `frontend-spec.md` | Authorized via **query token** (`?token=...`) so native HTML5 `<video>` tags can play clips. | `backend-api-spec.md` |

---

## 6. Hidden Assumptions Resolved

1. **YOLOv8 Architecture:** Downstream M1 phases already implemented `ultralytics` and `yolov8n.pt`. Upstream docs updated to confirm YOLOv8.
2. **ByteTrack Tracker:** M2 phases already implemented ByteTrack Kalman filters. Upstream docs updated from provisional to confirmed.
3. **React 18 + Vite + Vitest:** All 16 M3 phases use Vite and Vitest. Upstream testing docs updated accordingly.
4. **SQLite WAL & Single-Process:** M4 pipeline orchestrator uses a threaded runner with `aiosqlite` WAL mode. Architecture doc updated.
5. **Server-Side Burned Keyframes:** M4 Phase 09 burns bounding boxes into JPEG snapshots using OpenCV. Contract updated to confirm M4 ownership.

---

## 7. Decision Dependency Map

```
[DEC-01: Core 4 Rules] ──▶ [DEC-21: Dataset Scope] ──▶ [M1 Phase 02]
                      └──▶ [DEC-14: Rule Thresholds] ──▶ [M2 Phases 05-12]

[DEC-04: YOLOv8] ───────▶ [DEC-02: nano / small] ────▶ [M1 Model Training & Handoff]

[DEC-05: ByteTrack] ────▶ [DEC-19: Greedy Assoc] ────▶ [M2 Rule Engine]

[DEC-07: React 18+Vite] ─▶ [DEC-08: TailwindCSS] ────▶ [M3 Dashboard UI]
                        └▶ [DEC-03: Query Token] ────▶ [M3/M4 Media Streaming]

[DEC-06: SQLite WAL] ───▶ [DEC-20: Alembic Tooling] ─▶ [M4 Backend Services]

[DEC-10: Single Process] ▶ [DEC-13: FFmpeg Fallback] ─▶ [M4 Evidence Pipeline]
                        └▶ [DEC-15: 3s+5s Buffers] ──▶ [M4 FIFO Memory Buffer]
```

### Critical Path Sequence
1. **Decision Gate 1 (Stack Confirmation):** DEC-01 (Rules) + DEC-04 (YOLO) + DEC-05 (Tracker) + DEC-07 (Frontend) + DEC-06 (Database).
2. **Decision Gate 2 (Interface & Media Alignment):** DEC-02 (Model Size) + DEC-03 (Video Auth) + DEC-11 (Coordinates) + DEC-12 (Box Format).
3. **Decision Gate 3 (Runtime & Persistence):** DEC-10 (Concurrency) + DEC-13 (FFmpeg) + DEC-14 (Thresholds) + DEC-15 (Buffers).

---

## 8. MVP Core vs Phase 2 Separation

| Domain | MVP Core Scope (Frozen) | Phase 2 / Out of Scope (Non-Blocking) |
|---|---|---|
| **Violation Rules** | 4 Core Rules (Smoking, Helmet, Restricted-Area, No-Parking) | Phone distraction, crowd gathering (modular extensions) |
| **Object Classes** | `person`, `helmet`, `motorcycle`, `vehicle`, `smoking_cue` | `backpack`, `lab_coat`, `face_mask` |
| **Tracking Scope** | Single camera stream per session | Cross-camera person Re-Identification |
| **Action Recognition** | Bounding box spatial heuristics & dwell timers | 3D skeleton pose estimation, fighting/violence detection |
| **Privacy** | Non-punitive UI terminology & human review | Automated face blurring on exported video |
| **Helmet Scope** | Primary motorcycle driver | Pillion rider multi-passenger association |
| **Alert Delivery** | In-app WebSocket alerts, audio chime, badge count | External SMS, WhatsApp, institutional SMTP email |
| **UI Viewport** | Desktop proctorial monitors ($1920\times 1080$, $1366\times 768$) | Mobile smartphone / tablet responsive layouts |
| **Deployment** | Native local workstation (Python virtualenv + Vite) | Mandatory Docker Compose / Kubernetes cluster |

---

## 9. Vaibhav / M4 Technical Governance Boundaries

1. **Role Definition:** Vaibhav is **M4 — Integration / Backend / System Engineer**.
2. **Technical Ownership:** Owns backend REST/WebSocket APIs, SQLite database schema, Alembic migrations, pipeline runner, evidence clip extraction, Git PR reviews, and contract compatibility.
3. **Shared Authority:** Vaibhav is **not** the unilateral project manager. He does not possess unilateral veto power.
4. **Consensus Protocol:** All major architectural changes, scope adjustments, or contract revisions require consensus across all 4 team members (M1, M2, M3, and Vaibhav — M4).

---

## 10. Implementation Next Steps

1. **Decision Freeze Sync:** Convene 4-member sync to formally verify DEC-01, DEC-02, and DEC-03 closures.
2. **Documentation Alignment:** Verify upstream specs (`prd.md`, `tech-stack.md`, `system-architecture.md`) reflect these frozen decisions.
3. **Sprint Execution:** Execute implementation phases across M1, M2, M3, and M4 against frozen contracts with zero ambiguity.
