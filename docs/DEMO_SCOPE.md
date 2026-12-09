# Demo Scope & Top-Level Authority (`DEMO_SCOPE.md`)

> [!IMPORTANT]
> **Top-Level Authority:** This document defines the frozen scope for the **solo B.Tech final-year working demo**. Wherever any other document under `docs/` specifies a 4-person workflow, additional rules, custom model training, extra UI views, or production infrastructure, **`docs/DEMO_SCOPE.md` takes precedence**.

**Project:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Mode:** Solo Developer — Working Demo Build  
**Target Hardware:** Developed and demonstrated on an Intel Core Ultra 5 125H laptop (no discrete GPU). Processing is offline on recorded video, and rule timing uses video PTS, so results do not depend on processing speed.  
**Framing Principle:** Every flagged incident is strictly a **"Potential Violation"** (`review_status = "PENDING_REVIEW"`) for human review—never a determination of guilt or automated penalty.

---

## 1. IN SCOPE (Demo Build)

### 1.1 Video Input
- **Pre-recorded `.mp4` files only** stored locally under `data/videos/`.
- **No live RTSP/CCTV streams** in the demo build.

### 1.2 Object Detection
- **Pretrained YOLOv8 (COCO weights, e.g., `yolov8n.pt`)** only—**no custom model training** and **no CUDA dependencies or CUDA-specific code paths** (uses CPU PyTorch by default, with optional OpenVINO export via `scripts/export_openvino.py` configured in `config/inference.yaml`).
- Supported demo classes mapped from COCO:
  - `person` (COCO class `0`)
  - `motorcycle` (COCO class `3`)
  - `vehicle` (COCO classes `2` `car`, `5` `bus`, `7` `truck` mapped to `"vehicle"`)
- Emits Contract 1 `DetectionBatch` payloads with `[x1, y1, x2, y2]` coordinates normalized to `[0.0, 1.0]` and `pts_timestamp_ms`. When `frame_stride > 1`, intermediate frames skip inference while `frame_index` and `pts_timestamp_ms` still advance monotonically.

### 1.3 Multi-Object Tracking
- **Ultralytics built-in ByteTrack** (`model.track(..., tracker="bytetrack.yaml")`).
- **Do NOT implement ByteTrack or Kalman filtering from scratch.**

### 1.4 Violation Rules (2 Core Demo Rules + 1 Optional)
1. **`RESTRICTED_AREA` (Core):** Person foot-point `[(x1 + x2) / 2, y2]` inside a configured normalized polygon with dwell `>= 2.0s` (PTS-based), emitting a Contract 5 `PotentialViolationEvent`.
2. **`NO_PARKING` (Core):** `vehicle` or `motorcycle` ground-contact point inside a configured normalized parking polygon while stationary (`velocity_norm_per_sec < 0.05`) for dwell `>= 5.0s`, emitting a Contract 5 `PotentialViolationEvent`.
3. **`HELMET_VIOLATION` (Optional Third Rule):** Enabled **only** if a compatible pretrained helmet detection weight file is provided manually (see Section 3). If unavailable, `HELMET_VIOLATION` is omitted from the running demo.

### 1.5 Evidence Generation (Two-Phase)
- **Phase 1 (Immediate):** Annotated JPEG keyframe saved directly by the pipeline to `storage/keyframes/KEY_<violation_id>.jpg` (with burned-in bounding boxes/zone overlay) and persisted immediately with `clip_status = "PENDING"`, followed by WebSocket `NEW_INCIDENT` broadcast.
- **Phase 2 (Asynchronous):** `8s` H.264 MP4 clip (`3.0s` pre-roll + `5.0s` post-roll) cut directly from the source `.mp4` video file with `ffmpeg` from `trigger_pts_ms - 3000` to `trigger_pts_ms + 5000` (clamped to video bounds), re-encoded to H.264 `yuv420p` with `-movflags +faststart`, saved to `storage/clips/CLIP_<violation_id>.mp4`, updating `clip_status = "READY"` and broadcasting `CLIP_READY` (no rolling frame buffer required).

### 1.6 Backend & Persistence
- **FastAPI** + **SQLAlchemy 2.0** + **SQLite (WAL mode)**.
- Schema initialized via `Base.metadata.create_all()` (no Alembic migrations).
- **Authentication:** Single JWT login (`POST /api/v1/auth/login`); `ADMIN` and `OPERATOR` role constants are kept in the schema, with **one seeded `ADMIN` user** for the demo.
- **Endpoints & Streaming:**
  - REST APIs for auth, violation listing/filtering, violation detail, review triage (`PATCH /api/v1/violations/{id}/review` writing an immutable `review_audit_logs` entry), and static/authenticated evidence retrieval.
  - WebSocket `/ws/alerts` (`NEW_INCIDENT`, `CLIP_READY`).
  - HTTP `206 Partial Content` byte-range streaming for MP4 clips.

### 1.7 Frontend (4 Views Only)
- **React 18 + Vite + TypeScript + TailwindCSS** with strictly **4 views**:
  1. **Login** (`/login`)
  2. **Dashboard / Live Alert Feed** (`/dashboard`) — summary KPIs + live WebSocket alert feed/toasts
  3. **Violations List with Filters** (`/violations`) — paginated list filterable by `rule_type`, `review_status`, `severity`, `camera_id`
  4. **Violation Detail & Evidence Viewer** (`/violations/:id`) — annotated keyframe, HTML5 H.264 video player, metadata, and human review actions (`CONFIRMED`, `DISMISSED`, `UNDER_INVESTIGATION`) with mandatory review notes
- **Authenticated Media Delivery:** Because HTML5 `<img>` and `<video>` elements cannot attach custom `Authorization` headers, the frontend appends `?token=<jwt>` to evidence URLs (validated by `get_media_user` in `backend/auth.py`) rather than pre-fetching full videos as memory `Blob` objects—preserving native HTTP `206 Partial Content` byte-range scrubbing.
- **Zone Configuration:** Zones and rule parameters are defined statically in `config/rules.yaml` (not drawn in the UI). Use the CLI helper `python scripts/pick_zone.py --video data/videos/<clip>.mp4` to click polygon vertices on frame 0 in an OpenCV window and press `Enter` to print normalized YAML vertices ready to paste into `config/rules.yaml`.

### 1.8 Single-Process Runtime Architecture
- **Single Python process:** The video ingestion, Ultralytics YOLO+ByteTrack, and rule evaluation pipeline runs in a background thread inside the FastAPI process and pushes `PotentialViolationEvent` objects to FastAPI via a thread-safe queue.

### 1.9 Demo Acceptance Criteria
- Processes recorded video offline on CPU; all timing uses video PTS so processing speed does not affect rule correctness. Report measured processing FPS in the README.
- End-to-end recorded `.mp4` demo runs from video ingestion to dashboard review without crashes.
- Real-time alert latency `<= 3.0s` measured from event trigger emission to dashboard WebSocket display (not from video time).
- `8s` H.264 evidence clip is playable and scrubbable in the browser (HTTP `206`).
- Human review action (`CONFIRMED` / `DISMISSED` / `UNDER_INVESTIGATION`) updates status and persists an immutable audit log record.

---

## 2. OUT OF SCOPE (Deferred — Future Work)

The following items from the full-team design are **excluded** from the solo demo build:
- `SMOKING` rule and custom `smoking_cue` / `cigarette` object detection model
- Custom YOLO model training, dataset curation, and manual frame annotation
- Interactive HTML5 Canvas zone drawing UI
- Analytics & trends charts page
- Camera management CRUD UI
- `AUDITOR` RBAC role
- Docker / `docker-compose.yml` containerization
- ONNX / TensorRT model export and quantization
- Alembic database migrations
- Live RTSP / IP camera stream ingestion
- Automated face blurring on evidence exports
- Multi-camera concurrent stream processing
- 60-minute continuous soak tests
- 80% unit test coverage target

---

## 3. Manual Task Dependency (Optional `HELMET_VIOLATION`)

- **Prerequisite:** COCO pretrained YOLOv8 does **not** include a `helmet` class.
- **Manual Input Needed:** To enable `HELMET_VIOLATION` in the demo, the developer must manually provide a verified pretrained helmet detection `.pt` weight file (and sample `.mp4` test clip with riders with/without helmets). Without that manual weight file, the demo runs with the two COCO-backed rules (`RESTRICTED_AREA` and `NO_PARKING`).

---

## 4. Limitations and Future Work

### 4.1 Current Demo Limitations (Honest Scope)
1. **No Custom Model Training (`SMOKING` & `HELMET_VIOLATION`):** Pretrained COCO YOLOv8 detects `person`, `motorcycle`, `car`, `bus`, and `truck`, but does not detect `smoking_cue` or `helmet`. Therefore, `SMOKING` is omitted from the demo, and `HELMET_VIOLATION` only runs if external pretrained helmet weights are manually supplied.
2. **Pre-Recorded `.mp4` Input Only (No Live RTSP):** The demo ingests local `.mp4` files sequentially in a single process. Live RTSP/CCTV stream ingestion, network reconnection backoff, and multi-camera concurrency are not included.
3. **2D Monocular Image-Space Geometry:** `RESTRICTED_AREA` and `NO_PARKING` evaluate normalized `[0.0, 1.0]` bounding box coordinates and bottom-center foot-points without 3D depth or camera homography calibration, so steep perspective foreshortening can affect apparent velocity (`velocity_norm_per_sec`) and edge containment.
4. **Static YAML Configuration & Minimal UI:** Virtual zones are configured in `config/rules.yaml` rather than drawn in a browser canvas editor. Analytics charts, camera CRUD UI, and the `AUDITOR` role are excluded to keep the solo demo focused on the core alert-to-review loop.
5. **Development Packaging & Persistence:** Uses CPU-only PyTorch (plus optional OpenVINO export), SQLite WAL via `create_all()` (no Alembic migrations), a single seeded admin account, and local Python + Vite execution without Docker, ONNX/TensorRT export, automated face blurring, 60-minute soak testing, or an 80% automated coverage gate.

### 4.2 Future Work (Post-Demo Roadmap)
- **Custom Fine-Tuned Detector & `SMOKING` Rule:** Curate and annotate campus CCTV footage for `smoking_cue` and `helmet`, fine-tune `yolov8s`, and evaluate per-class mAP@50 (`>= 70%`) across unseen scenes.
- **Live RTSP & Multi-Camera Ingestion:** Add threaded/worker-based RTSP ingestion with reconnect backoff and multi-feed orchestration.
- **Full Dashboard & Governance:** Add interactive HTML5 Canvas zone drawing, analytics views, camera management CRUD, and Alembic migrations.
- **Privacy & Acceleration:** Add automated face blurring during clip export and ONNX/TensorRT optimization for higher FPS on edge GPUs.
