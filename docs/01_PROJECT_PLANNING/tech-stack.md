# Technology Stack Specification

**Project Title:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Document ID:** `TECH_STACK.md`  
**Status:** Authoritative Technology Baseline  
**Version:** 2.0.0  
**Target Academic Level:** B.Tech Final-Year Major Project  
**Lead Coordinator / Integration Lead:** Vaibhav — M4: Integration / Backend / System Engineer  
**Parent References:** [Project Context (`PROJECT_CONTEXT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/PROJECT_CONTEXT.md), [Product Requirements Document (`PRD.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/01_PROJECT_PLANNING/PRD.md)  

---

## 1. Stack Decision Classification

To ensure complete clarity and engineering rigor across our 4-member team, every technology choice is categorized under two definitive designations:
- **Confirmed Decision (Baseline):** Formally accepted as the core architectural and development foundation (recorded in Architecture Decision Records ADR-001 through ADR-009).
- **Operational Benchmarking Checkpoint:** A verified technology choice that includes empirical performance validation during initial sprint execution (e.g., verifying inference latency across member laptop hardware).

---

## 2. Core Technology Layers

### 2.1 Programming Languages
- **Decision Status:** Confirmed Decision (Python for Pipeline & Backend; TypeScript / JavaScript for Web UI)

#### Python (Backend, Computer Vision & AI Pipeline)
- **Role:** Primary development language for frame ingestion, neural inference, multi-object tracking, spatial-temporal rule evaluation, evidence packaging, and backend API services.
- **Why it is Suitable:** Python is the industry and academic standard for computer vision and machine learning workflows, offering native bindings to PyTorch, OpenCV, and modern high-performance web frameworks like FastAPI.
- **Alternatives Considered:** C++ (maximum execution speed but significantly higher development complexity and slower prototyping velocity for a 4-person academic team); Go (strong concurrency but immature deep learning/CV library ecosystem).
- **Reason for Selecting:** Provides the fastest prototyping speed, unified ecosystem across M1 (AI), M2 (Tracking/Rules), and M4 (Backend), and extensive library support.
- **Impact on Other Modules:** Unifies M1, M2, and M4 in a single language runtime, dramatically simplifying inter-module debugging, data passing, and integration testing.

#### JavaScript / TypeScript (Web Frontend)
- **Role:** Client-side scripting language for the operator dashboard, evidence player, and administrative review portal.
- **Why it is Suitable:** Native execution language of modern web browsers; enables rich interactive dashboards, asynchronous alert updates, and direct video playback.
- **Alternatives Considered:** Python-based GUI (PyQt/Tkinter — difficult to deploy across different client machines, dated UI aesthetic, lacks modern web capabilities); Streamlit/Gradio (great for quick demos, but rigid layouts make custom zone drawing, custom video player controls, and multi-view incident triage difficult to tailor).
- **Reason for Selecting:** Modern web standards ensure a polished, professional capstone presentation accessible from any browser on the local network.
- **Impact on Other Modules:** M3 (Frontend) develops in this ecosystem, consuming APIs provided by M4 (Backend).

---

### 2.2 Computer Vision Engine
- **Decision Status:** Confirmed Decision

#### OpenCV (`opencv-python` / `cv2`)
- **Role:** Low-level video stream decoding, frame manipulation, color space conversion, visual annotation (drawing bounding boxes, zone polygons, and track vectors), and video clip encoding.
- **Why it is Suitable:** Highly optimized, cross-platform computer vision library with complete hardware-accelerated video I/O support.
- **Alternatives Considered:** Pillow/PIL (lacks video decoding and robust geometric drawing routines); PyAV / FFmpeg direct bindings (powerful for video muxing, but heavier and less accessible for rapid frame-by-frame manipulation).
- **Reason for Selecting:** Ubiquitous, standard tooling across computer vision engineering; provides unified APIs for both recorded video processing and future RTSP stream capture.
- **Impact on Other Modules:** Shared directly by M1 (frame preprocessing), M2 (spatial coordinate mapping, polygon drawing), and M4 (evidence clip encoding).

---

### 2.3 Object Detection Framework
- **Decision Status:** Confirmed Decision (Ultralytics YOLOv8 Architecture with Dual-Checkpoint Strategy)

#### YOLOv8 Framework (`ultralytics`)
- **Role:** Real-time object localization and classification for the 4 core classes: `person`, `phone`, `helmet`, `motorcycle`.
- **Deployment Strategy:** Dual-checkpoint model management:
  - `yolov8n` (nano, 3.2M parameters): Lightweight baseline for CPU execution, development testing, and continuous integration.
  - `yolov8s` (small, 11.2M parameters): Fine-tuned model trained on custom campus footage for superior small-object detection accuracy (mobile phones, safety helmets).
- **Why it is Suitable:** State-of-the-art balance between mean Average Precision (mAP) and real-time frames-per-second (FPS) throughput on consumer GPUs. Split-head anchor-free architecture provides excellent small-object localization.
- **Alternatives Considered:** Faster R-CNN (two-stage detector: high precision but computationally heavy, failing to achieve target frame rates on modest hardware); SSD / MobileNet (fast but notably lower detection accuracy on smaller objects like mobile phones); RT-DETR (strong transformer-based detector, but higher training data requirements and heavier memory footprint).
- **Reason for Selecting:** Proven maturity, extensive pre-trained weights (MS COCO includes `person` and `motorcycle` out-of-the-box), active open-source support, and simple fine-tuning APIs for custom classes (`phone`, `helmet`).
- **Impact on Other Modules:** M1 trains, optimizes, and exports the model; M2 receives standardized bounding box tuples `[x1, y1, x2, y2, confidence, class_id]`.

---

### 2.4 Multi-Object Tracking Engine
- **Decision Status:** Confirmed Decision (ByteTrack as Authoritative MVP Tracker)

#### ByteTrack
- **Role:** Identity preservation across consecutive video frames, assigning persistent track IDs to detected objects, and managing track states through occlusions.
- **Why it is Suitable:** ByteTrack retains low-confidence detection boxes to recover tracks through temporary occlusions without requiring heavy visual appearance re-ID models. Operates at $> 60\text{ FPS}$ on CPU with zero GPU VRAM consumption.
- **Alternatives Considered:** DeepSORT (widely known, but relies on a separate CNN appearance feature extractor for every bounding box, adding severe latency bottlenecks); Simple SORT (fast Kalman filter, but suffers from frequent identity switching and track loss during occlusions); BoT-SORT (effective with camera motion compensation, but unnecessary for fixed monocular CCTV cameras and computationally heavier).
- **Reason for Selecting:** Eliminates GPU memory contention between M1 and M2; ensures robust track continuity across occlusions in academic corridors.
- **Impact on Other Modules:** M2 wraps the tracker; M1’s detection outputs feed directly into the tracker; consistent track IDs are required by M2's rule engine and M4's incident indexing.

---

### 2.5 Backend Framework
- **Decision Status:** Confirmed Decision

#### FastAPI (Python)
- **Role:** Application backend orchestrating API routing, incident lifecycle management, WebSocket alert streaming, static evidence file serving, and database transactions.
- **Why it is Suitable:** Asynchronous by default (`asyncio`), high execution speed comparable to Node.js/Go, native OpenAPI (Swagger) automated documentation, and seamless integration with Pydantic for data validation.
- **Alternatives Considered:** Flask (simple, but synchronous by default; handling concurrent video streams and WebSocket feeds requires complex external extensions); Django (heavyweight, batteries-included structure is over-engineered for our vision pipeline service); Node.js/Express (fast, but creates an unnecessary language boundary between the Python vision pipeline and the backend).
- **Reason for Selecting:** Enables M4 to write lightweight, typed, and async REST and WebSocket endpoints in Python, sharing data models directly with M2's event generators.
- **Impact on Other Modules:** Serves as the central communication bridge connecting M2 (event ingestion) with M3 (frontend dashboard).

---

### 2.6 Database Layer
- **Decision Status:** Confirmed Decision (SQLite in WAL Mode for MVP / Local Prototyping; PostgreSQL Portability via SQLAlchemy ORM)

#### Relational Database via SQLAlchemy ORM
- **Role:** Persistent storage of camera metadata, zone definitions, violation incident records, evidence file references, user accounts, and administrative review audit logs.
- **Why it is Suitable:** Incident records have structured relations (e.g., Camera $\rightarrow$ Zone $\rightarrow$ Incident $\rightarrow$ Evidence File $\rightarrow$ Admin Review Action). Relational integrity guarantees ACID compliance for audit trails.
- **Alternatives Considered:** MongoDB / NoSQL (flexible schema, but relational joins and transactional integrity for audit logs are less naturally modeled; adds unnecessary operational complexity); In-memory storage (Redis only — lacks durable long-term storage required for academic audit).
- **Reason for Selecting:** Using SQLAlchemy ORM allows the team to begin MVP development immediately with zero-configuration **SQLite** configured with Write-Ahead Logging (`PRAGMA journal_mode=WAL`), while maintaining 100% dialect compatibility with **PostgreSQL** via connection string switch if multi-client concurrency demands it during final integration.
- **Impact on Other Modules:** M4 manages schemas and migrations; M3 queries incident tables via M4's API.

---

### 2.7 Frontend Framework
- **Decision Status:** Confirmed Decision (React 18 + Vite + TypeScript Single-Page Application)

#### Modern Web Application (React 18 with Vite)
- **Role:** Web-based user interface for real-time alert monitoring, incident triage, historical searching, evidence video playback, and zone configuration.
- **Why it is Suitable:** Component-driven architecture allows clean separation between alert feeds, video players, and review modal dialogues. Vite provides instant local development server reloads.
- **Alternatives Considered:** Plain Vanilla JS + HTML5 (simple, zero build tools, but state management across real-time WebSocket feeds and interactive tables becomes cumbersome); Next.js (full-stack SSR framework is unnecessary and adds superfluous complexity since FastAPI handles all backend logic).
- **Reason for Selecting:** Vast ecosystem of pre-built UI components, excellent WebSocket handling, rich HTML5 canvas drawing capabilities for virtual zone definition, and full component isolation via `mockApi.ts`.
- **Impact on Other Modules:** M3 owns the frontend build, consuming REST endpoints and WebSocket channels defined in M4's API specification.

---

### 2.8 API & Inter-Module Communication
- **Decision Status:** Confirmed Decision

#### REST (HTTP/JSON) + WebSockets
- **Role:** 
  - **REST:** CRUD operations for video uploads, incident history queries, user authentication, review status updates, and zone geometry configuration.
  - **WebSockets:** Real-time push notifications of newly triggered potential violation events from backend to connected dashboard clients.
- **Why it is Suitable:** Standardized, well-documented protocols with universal browser support and native FastAPI tooling.
- **Alternatives Considered:** gRPC (high performance binary protocol, but lacks direct browser support without gRPC-Web proxy; over-engineered for our data volume); Server-Sent Events (SSE — good for one-way streams, but WebSockets provide full bidirectional capability if needed).
- **Reason for Selecting:** Combines simplicity of REST for querying with the responsiveness of WebSockets for live alerts.
- **Impact on Other Modules:** Defines the contract between M4 (Backend) and M3 (Frontend).

---

### 2.9 Development & Tooling Environment
- **Decision Status:** Confirmed Decision

- **Primary OS:** Windows 10/11 / Linux (Ubuntu 22.04 LTS).
- **Code Editor:** Visual Studio Code (with Python, Pylance, and ESLint extensions).
- **Python Environment Management:** Virtual environments via `venv` or `conda` to isolate package dependencies and PyTorch/CUDA builds.
- **Node.js Environment:** Node.js (LTS v20+) with `npm` for M3 frontend package management.

---

### 2.10 Version Control & Collaboration
- **Decision Status:** Confirmed Decision

- **VCS:** Git (distributed version control).
- **Remote Hosting:** GitHub repository.
- **Workflow Pattern:** Feature-branch workflow with Pull Request (PR) reviews coordinated by M4 — Integration / Backend / System Engineer (Vaibhav) before merging to `main`.
- **Commit Standards:** Conventional Commits convention (e.g., `feat:`, `fix:`, `docs:`, `refactor:`, `test:`).

---

### 2.11 Testing Tools
- **Decision Status:** Confirmed Decision

- **Python Unit & Integration Testing:** `pytest` (test discovery, fixtures, mocking video frame generators).
- **API Testing:** FastAPI `TestClient` (backed by `httpx`) for endpoint integration testing.
- **Computer Vision Benchmarking:** Ultralytics validation suite for detection evaluation (mAP, Precision, Recall, Confusion Matrix) and custom benchmark scripts for FPS and tracker ID stability.
- **Frontend Testing:** Vitest + React Testing Library (`@testing-library/react`) with `jsdom` for automated component rendering tests.

---

### 2.12 Evidence Storage Strategy
- **Decision Status:** Confirmed Decision

- **Storage Architecture:** Local file-system directory hierarchy for media artifacts paired with relational database URI indexing.
  ```
  storage/
  ├── keyframes/
  │   └── INC_<id>_<timestamp>.jpg
  └── clips/
  │   └── INC_<id>_<timestamp>.mp4
  ```
- **Why it is Suitable:** Storing large binary video clips and images directly in database BLOB columns severely degrades database performance and query caching. File-system storage with indexed URI paths is fast, lightweight, and easily served as static assets by FastAPI.
- **Alternatives Considered:** Cloud Object Storage (AWS S3 / Google Cloud Storage — introduces external API costs, requires persistent internet connectivity, and adds credential management overhead unnecessary for local campus evaluation).
- **Reason for Selecting:** Zero cost, high read/write speed, operates entirely offline, and fulfills all academic demonstration requirements.
- **Impact on Other Modules:** M2/M4 writes media files; M4 records file paths in DB; M3 renders images and video clips via static file URLs.

---

### 2.13 Notification & Alerting Mechanism
- **Decision Status:** Confirmed Decision (In-App Alerts via WebSockets + Navbar Audio Chime)

- **Primary Channel:** Real-time WebSocket push broadcasting event payloads to the web dashboard, triggering immediate UI state updates:
  - Visual alert badge with counter increment.
  - Toast notification popup with violation summary.
  - Optional soft audible ping for operator attention.
- **Secondary / Optional Channel:** Desktop browser push notification.
- **Out of Scope for Baseline:** SMS (Twilio), WhatsApp API, or paid third-party notification services (incurs recurring costs and requires external telecom gateways).

---

### 2.14 Deployment & Runtime Environment
- **Decision Status:** Confirmed Decision (Local Workstation Native Execution as Primary; Docker Compose as Secondary)

- **Target Execution Host:** Single local workstation / laptop equipped with:
  - CPU: Multi-core x86_64 (Intel Core i5/i7 or AMD Ryzen 5/7).
  - GPU: NVIDIA GPU with CUDA support (e.g., GTX 1650 / RTX 3050 or higher) for accelerated inference. (CPU fallback mode supported for development/testing).
  - RAM: 16 GB minimum recommended.
- **Deployment Strategy:** 
  - **Local Native Execution:** Running Python virtual environment and Vite dev server directly during active development, milestone evaluations, and final viva presentation.
  - **Docker / Docker Compose:** Multi-container compose file packaging backend, frontend, and database services as an optional reproducible package for institutional archiving.

---

### 2.15 Optional & Future Technologies

The following technologies are cataloged for post-baseline expansion:
- **PyTorch Pose / YOLO-Pose:** Keypoint estimation backbone for enhanced behavioral posture analysis (e.g., distinguishing phone-to-ear holding from natural gestures).
- **RTSP Ingestion (GStreamer / FFmpeg):** Ingestion libraries for connecting live CCTV IP camera streams.
- **Redis Message Broker:** In-memory message queue (e.g., Celery / Redis) if parallel worker scaling across multiple video feeds becomes necessary in the future.
- **ONNX Runtime / TensorRT:** Model export formats for maximizing inference FPS on resource-constrained edge hardware.

---

## 3. Technology Stack Summary Table

| Component Layer | Technology Selected | Status | Primary Owner | Key Dependency |
|---|---|---|---|---|
| **Language (Core)** | Python 3.10+ | Confirmed (Baseline) | All (M1, M2, M4) | System Runtime |
| **Language (Web)** | JavaScript / TypeScript | Confirmed (Baseline) | M3 | Node.js |
| **Vision & Image I/O** | OpenCV (`cv2`) | Confirmed (Baseline) | M1, M2, M4 | NumPy |
| **Detection Backbone** | Ultralytics YOLOv8 (`yolov8n` / `yolov8s`) | Confirmed (Baseline) | M1 | PyTorch / Ultralytics |
| **Tracker Backbone** | ByteTrack | Confirmed (Baseline) | M2 | NumPy, SciPy |
| **Backend API** | FastAPI + Uvicorn | Confirmed (Baseline) | M4 | Pydantic, Starlette |
| **Database ORM & DB** | SQLAlchemy + SQLite (WAL Mode) | Confirmed (Baseline) | M4 | `aiosqlite` |
| **Web Dashboard** | React 18 + Vite + TailwindCSS | Confirmed (Baseline) | M3 | Web Standards |
| **API Protocol** | REST (HTTP/JSON) + WebSockets | Confirmed (Baseline) | M3, M4 | HTTP/JSON |
| **Evidence Media Store** | Local Filesystem + DB Path Index | Confirmed (Baseline) | M4 | OS Filesystem |
| **Testing Harness** | `pytest` (Backend) + `vitest` (Frontend) | Confirmed (Baseline) | All Members | Python / Node Test Runners |
| **Version Control** | Git + GitHub | Confirmed (Baseline) | All (Led by M4) | Git CLI |

---

## 4. Baseline Technology Decisions & Operational Benchmarking Checkpoints

The core technology stack is frozen and confirmed for project execution. During early sprint implementation, the team will perform empirical benchmarking checkpoints to validate operational parameters:

1. **YOLO Model Variant Benchmark Checkpoint:**  
   - *Baseline Decision:* Ultralytics YOLOv8 with Dual-Checkpoint Strategy (`yolov8n` baseline/CPU; `yolov8s` fine-tuned).
   - *Operational Checkpoint:* M1 will execute a benchmark script on sample campus video evaluating inference latency across member hardware, verifying that `yolov8s` sustains $\ge 15\text{ FPS}$ on available lab GPUs.

2. **ByteTrack Tracker ID Stability Checkpoint:**  
   - *Baseline Decision:* Standard ByteTrack algorithm utilizing Kalman filtering and dual-threshold spatial IoU matching.
   - *Operational Checkpoint:* M2 will verify tracker ID persistence through temporary pedestrian occlusions on corridor test footage, recording ID switch metrics.

3. **SQLite WAL Concurrency Checkpoint:**  
   - *Baseline Decision:* SQLite configured with Write-Ahead Logging (`WAL` mode) via SQLAlchemy ORM.
   - *Operational Checkpoint:* M4 will benchmark concurrent database write operations (pipeline worker inserting new incidents while dashboard clients query statistics) to verify zero lock contention on student laptops.

4. **React + Vite Development & Build Checkpoint:**  
   - *Baseline Decision:* React 18 with Vite, TypeScript, and TailwindCSS.
   - *Operational Checkpoint:* M3 will verify that the production build bundle (`dist/`) builds cleanly and integrates with FastAPI static file mounting.

5. **Single-Process Pipeline Runner Checkpoint:**  
   - *Baseline Decision:* Single-process Python runtime running the OpenCV/YOLO/ByteTrack pipeline in a dedicated background worker thread and transferring events via `asyncio.Queue` into FastAPI.
   - *Operational Checkpoint:* M4 will confirm that CPU thread utilization remains balanced without blocking FastAPI's event loop during video processing.
