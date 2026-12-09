# Technology Stack

> [!NOTE]
> Solo demo build, see [DEMO_SCOPE.md](../DEMO_SCOPE.md). Sections below describe the full-scope design; deferred items are marked [DEFERRED].

**Project:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions
**Integration Lead:** Vaibhav — M4: Integration / Backend / System Engineer
**Parent:** [project-context.md](../project-context.md)

---

## 1. Decision Classification

Every technology choice falls into one of two categories:
- **Confirmed (Baseline):** Formally accepted as the core foundation. Recorded in ADR-001 through ADR-009.
- **Operational Checkpoint:** Confirmed choice that includes an empirical benchmark during early sprints (e.g., testing inference latency on team laptops).

---

## 2. Core Technology Layers

### 2.1 Programming Languages

**Status:** Confirmed

#### Python (Backend, Vision & AI Pipeline)
- **What:** Primary language for frame ingestion, neural inference, tracking, rule evaluation, evidence packaging, and backend APIs.
- **Why:** Industry standard for CV/ML workflows. Native bindings to PyTorch, OpenCV, and FastAPI.
- **Alternatives:** C++ (faster execution but much slower development for a 4-person academic team), Go (good concurrency but immature ML/CV ecosystem).
- **Impact:** Unifies M1, M2, and M4 in one runtime — simpler debugging, data passing, and integration testing.

#### JavaScript / TypeScript (Web Frontend)
- **What:** Client-side language for the operator dashboard, evidence player, and admin review portal.
- **Why:** Native browser language. Enables interactive dashboards, async WebSocket feeds, and direct video playback.
- **Alternatives:** Python GUIs (PyQt/Tkinter — hard to deploy, dated look), Streamlit/Gradio (rigid layouts, can't customize zone drawing or video controls).
- **Impact:** M3 develops in this ecosystem, consuming APIs from M4.

---

### 2.2 Computer Vision — OpenCV

**Status:** Confirmed

- **What:** Video decoding, frame manipulation, color conversion, visual annotation (bounding boxes, polygons, track vectors), and video clip encoding.
- **Why:** Highly optimized, cross-platform. Complete hardware-accelerated video I/O.
- **Alternatives:** Pillow (no video decoding), PyAV/FFmpeg bindings (heavier for rapid frame-by-frame work).
- **Impact:** Shared by M1 (preprocessing), M2 (spatial mapping, polygon drawing), and M4 (evidence clips).

---

### 2.3 Object Detection — YOLOv8

**Status:** Confirmed (Dual-Checkpoint Strategy)

- **What:** Real-time object detection for `person`, `helmet`, `motorcycle`, `vehicle`, and `smoking_cue` / `cigarette`.
- **Deployment:**
  - `yolov8n` (nano, 3.2M params) — pretrained COCO baseline used in demo (`person`, `motorcycle`, `vehicle`).
  - `yolov8s` (small, 11.2M params) — fine-tuned on custom datasets for small objects and subtle cues `[DEFERRED]`.
- **Why:** Best balance of mAP and FPS on consumer GPUs. Anchor-free architecture with excellent multi-scale detection.
- **Detection Notes:**
  - COCO pretrained weights provide `person`, `motorcycle`, and `car`/`bus`/`truck` (mapped to `vehicle`) out-of-the-box.
  - `helmet` compliance requires external/fine-tuned helmet weights (`[DEFERRED / OPTIONAL]` for demo).
  - `smoking` requires visual evidence (`smoking_cue`) associated with the person track over time `[DEFERRED]`.
  - `no-parking` uses vehicle/motorcycle boxes correlated with spatial polygon zones and stationary dwell accumulators.
- **Alternatives:** Faster R-CNN (high precision but too slow for target FPS), SSD/MobileNet (fast but lower accuracy on subtle objects), RT-DETR (strong but needs more training data and memory).
- **Impact:** M1 trains and exports the model; M2 receives standardized `[x1, y1, x2, y2, confidence, class_id]` tuples.

---

### 2.4 Multi-Object Tracking — ByteTrack

**Status:** Confirmed (MVP Tracker)

- **What:** Assigns persistent track IDs to detected objects across consecutive frames and manages tracks through occlusions.
- **Why:** Retains low-confidence boxes to recover tracks during temporary occlusions without a heavy visual appearance Re-ID model. Runs at >60 FPS on CPU with zero GPU VRAM usage.
- **Alternatives:** DeepSORT (requires separate CNN feature extractor per box — adds latency), Simple SORT (fast but frequent ID switches), BoT-SORT (camera motion compensation unnecessary for fixed CCTV cameras).
- **Impact:** M2 wraps the tracker. M1's detections feed directly in. Consistent track IDs are needed by M2's rule engine and M4's incident indexing.

---

### 2.5 Backend — FastAPI

**Status:** Confirmed

- **What:** Application backend for API routing, incident management, WebSocket alert streaming, evidence file serving, and database transactions.
- **Why:** Async by default (`asyncio`), performance comparable to Node.js/Go, auto-generated OpenAPI docs, native Pydantic validation.
- **Alternatives:** Flask (synchronous by default — needs complex extensions for WebSockets), Django (too heavyweight for a vision pipeline service), Node.js/Express (creates unnecessary language boundary with Python pipeline).
- **Impact:** Central bridge connecting M2 (event ingestion) with M3 (frontend dashboard).

---

### 2.6 Database — SQLAlchemy + SQLite WAL

**Status:** Confirmed (SQLite for MVP; PostgreSQL migration via ORM)

- **What:** Stores camera metadata, zone definitions, violation records, evidence file references, user accounts, and review audit logs.
- **Why:** Incident records have structured relations (Camera → Zone → Incident → Evidence → Review). ACID compliance ensures reliable audit trails.
- **Alternatives:** MongoDB/NoSQL (joins and transactional integrity harder to model), Redis only (no durable long-term storage for academic audit).
- **Strategy:** Start with zero-config SQLite in WAL mode (`create_all()` in demo). Switch to PostgreSQL `[DEFERRED]` via connection string change if needed during final integration.
- **Impact:** M4 manages schemas and migrations; M3 queries via M4's API.

---

### 2.7 Frontend — React 18 + Vite

**Status:** Confirmed

- **What:** Web dashboard for real-time alert monitoring, incident triage, evidence playback, and zone configuration.
- **Why:** Component-driven architecture cleanly separates alert feeds, video players, and review modals. Vite provides instant dev server reloads.
- **Alternatives:** Vanilla JS/HTML5 (state management across WebSocket feeds and interactive tables gets messy), Next.js (SSR is unnecessary since FastAPI handles all backend logic).
- **Impact:** M3 owns the frontend, consuming REST endpoints and WebSocket channels from M4.

---

### 2.8 API & Communication — REST + WebSockets

**Status:** Confirmed

- **REST:** CRUD operations — video uploads, incident queries, auth, review status, zone config.
- **WebSockets:** Real-time push of new violation events to connected dashboard clients.
- **Why:** Standard protocols with universal browser support and native FastAPI tooling.
- **Alternatives:** gRPC (no direct browser support without proxy), SSE (one-way only, WebSockets are more flexible).

---

### 2.9 Development Environment

**Status:** Confirmed

- **OS:** Windows 10/11 or Linux (Ubuntu 22.04 LTS)
- **Editor:** VS Code (with Python, Pylance, ESLint extensions)
- **Python:** Virtual environments via `venv` or `conda` for isolation
- **Node.js:** LTS v20+ with `npm` for M3 frontend

---

### 2.10 Version Control

**Status:** Confirmed

- **VCS:** Git (distributed)
- **Remote:** GitHub repository
- **Workflow:** Feature-branch with Pull Request reviews coordinated by M4 (Vaibhav)
- **Commits:** Conventional Commits (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`)

---

### 2.11 Testing Tools

**Status:** Confirmed

- **Python:** `pytest` — unit tests, fixtures, mock video frame generators
- **API:** FastAPI `TestClient` (backed by `httpx`) for endpoint integration tests
- **CV Benchmarking:** Ultralytics validation suite (mAP, Precision, Recall, Confusion Matrix) + custom scripts for FPS and tracker stability
- **Frontend:** Vitest + React Testing Library (`@testing-library/react`) with `jsdom`

---

### 2.12 Evidence Storage

**Status:** Confirmed

- **Architecture:** Local file-system directories for media + database URI indexing.
  ```
  storage/
  ├── keyframes/
  │   └── INC_<id>_<timestamp>.jpg
  └── clips/
      └── INC_<id>_<timestamp>.mp4
  ```
- **Why:** Storing large video/image files in database BLOBs kills query performance. File-system storage with indexed paths is fast and lightweight.
- **Alternatives:** Cloud storage (S3/GCS) — adds cost, internet dependency, and credential complexity unnecessary for local campus evaluation.
- **Impact:** M2/M4 writes media files; M4 records paths in DB; M3 renders via static file URLs.

---

### 2.13 Notification — WebSocket Alerts

**Status:** Confirmed

- **Primary:** Real-time WebSocket push to the dashboard — visual badge increment, toast notification, optional audio ping.
- **Secondary:** Desktop browser push notification (optional).
- **Out of Scope:** SMS (Twilio), WhatsApp API, paid notification services — incur costs and require external gateways.

---

### 2.14 Deployment

**Status:** Confirmed (Local Workstation Primary; Docker Secondary)

- **Target Hardware:**
  - CPU: Multi-core x86_64 (Intel i5/i7 or AMD Ryzen 5/7)
  - GPU: NVIDIA with CUDA (GTX 1650 / RTX 3050+) for accelerated inference; CPU fallback supported
  - RAM: 16 GB minimum recommended
- **Strategy:**
  - **Local execution** (primary) — Python venv + Vite dev server for active development, milestones, and demo.
  - **Docker Compose** (secondary) `[DEFERRED]` — Multi-container package for reproducible archiving.

---

### 2.15 Optional / Future Technologies `[DEFERRED]`

- **YOLO-Pose / PyTorch Pose** — Keypoint estimation for enhanced behavior analysis
- **RTSP Ingestion (GStreamer/FFmpeg)** — Live CCTV IP camera streams
- **Redis Message Broker** — Worker scaling across multiple video feeds
- **ONNX Runtime / TensorRT** — Maximizing inference FPS on edge hardware

---

## 3. Summary Table

| Component | Technology | Status | Owner | Key Dependency |
|---|---|---|---|---|
| Language (Core) | Python 3.10+ | Confirmed | M1, M2, M4 | System Runtime |
| Language (Web) | JavaScript / TypeScript | Confirmed | M3 | Node.js |
| Vision & Image I/O | OpenCV (`cv2`) | Confirmed | M1, M2, M4 | NumPy |
| Detection | Ultralytics YOLOv8 (`yolov8n` / `yolov8s`) | Confirmed | M1 | PyTorch / Ultralytics |
| Tracking | ByteTrack | Confirmed | M2 | NumPy, SciPy |
| Backend API | FastAPI + Uvicorn | Confirmed | M4 | Pydantic, Starlette |
| Database | SQLAlchemy + SQLite (WAL) | Confirmed | M4 | `aiosqlite` |
| Dashboard | React 18 + Vite + TailwindCSS | Confirmed | M3 | Web Standards |
| API Protocol | REST (HTTP/JSON) + WebSockets | Confirmed | M3, M4 | HTTP/JSON |
| Evidence Store | Local Filesystem + DB Path Index | Confirmed | M4 | OS Filesystem |
| Testing | `pytest` (Backend) + `vitest` (Frontend) | Confirmed | All | Python / Node Runners |
| Version Control | Git + GitHub | Confirmed | All (led by M4) | Git CLI |

---

## 4. Operational Benchmarking Checkpoints

The stack is frozen. During early sprints, the team will run these empirical validation checks:

1. **YOLO Model Variant**
   - *Decision:* Dual-checkpoint (`yolov8n` for CPU baseline; `yolov8s` fine-tuned).
   - *Checkpoint:* M1 benchmarks inference latency on sample campus video, verifying `yolov8s` sustains ≥15 FPS on available lab GPUs.

2. **ByteTrack ID Stability**
   - *Decision:* Standard ByteTrack with Kalman filtering and dual-threshold spatial IoU matching.
   - *Checkpoint:* M2 verifies track ID persistence through pedestrian occlusions on corridor test footage, recording ID switch metrics.

3. **SQLite WAL Concurrency**
   - *Decision:* SQLite in WAL mode via SQLAlchemy.
   - *Checkpoint:* M4 benchmarks concurrent writes (pipeline inserting incidents while dashboard queries statistics) for zero lock contention.

4. **React + Vite Build**
   - *Decision:* React 18, Vite, TypeScript, TailwindCSS.
   - *Checkpoint:* M3 verifies production build (`dist/`) builds cleanly and integrates with FastAPI static file mounting.

5. **Single-Process Pipeline Runner**
   - *Decision:* Single Python process running OpenCV/YOLO/ByteTrack in a background worker thread, transferring events via `asyncio.Queue` to FastAPI.
   - *Checkpoint:* M4 confirms CPU thread utilization stays balanced without blocking FastAPI's event loop.
