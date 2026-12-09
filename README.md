# AI-Based Surveillance Rule Violation Detection System (Solo Demo)

An academic B.Tech final-year **working demo build** that processes pre-recorded surveillance video (`.mp4`) offline on an Intel laptop to detect **Potential Violations** and package annotated visual evidence for **mandatory human review**.

> [!IMPORTANT]
> **Human-in-the-Loop Principle:** Every flagged event is strictly recorded as an unconfirmed **"Potential Rule Violation"** (`review_status = "PENDING_REVIEW"`) requiring human inspection and review notes. Every review action (`CONFIRMED`, `DISMISSED`, `UNDER_INVESTIGATION`) appends an immutable row to `review_audit_logs`. The system never determines guilt or issues automated penalties.

**Top-Level Scope Authority:** [docs/DEMO_SCOPE.md](docs/DEMO_SCOPE.md)  
**Live Presentation Script:** [docs/DEMO_RUNBOOK.md](docs/DEMO_RUNBOOK.md)  
**Implementation Plan:** [docs/04_IMPLEMENTATION_PLAN/solo-demo-plan.md](docs/04_IMPLEMENTATION_PLAN/solo-demo-plan.md)

---

## System Architecture

```mermaid
flowchart LR
    MP4["Pre-recorded .mp4<br/>(data/videos/)"] --> VS["vision/video_source.py<br/>Deterministic video PTS"]
    VS --> DT["vision/detector_tracker.py<br/>YOLOv8n + ByteTrack"]
    DT --> RE["rules/engine.py<br/>RESTRICTED_AREA / NO_PARKING"]
    RE -->|"PotentialViolationEvent<br/>+ trigger frame"| Q["backend/ingest.py<br/>Queue + 30s cooldown"]
    Q --> DB["SQLite WAL<br/>violations / evidence / audit_logs"]
    Q --> KF["Phase 1: Annotated JPEG<br/>storage/keyframes/"]
    Q --> FF["Phase 2: FFmpeg H.264 Worker<br/>storage/clips/ (-3s..+5s)"]
    Q -->|"NEW_INCIDENT"| WS["/ws/alerts WebSocket"]
    FF -->|"CLIP_READY"| WS
    DB --> API["FastAPI REST API<br/>HTTP 206 Clips + Review Audit"]
    WS --> UI["React 18 + Vite UI<br/>(4 Views)"]
    API --> UI
```

### Runtime Highlights
- **Hardware Target:** Developed and tested on an **Intel Core Ultra 5 125H** laptop (no NVIDIA/CUDA; uses CPU PyTorch by default, with optional OpenVINO export via [scripts/export_openvino.py](scripts/export_openvino.py) and [config/inference.yaml](config/inference.yaml)).
- **PTS-Based Timing:** Dwell timers (`>= 2.0s` for `RESTRICTED_AREA`, `>= 5.0s` for `NO_PARKING`) and cooldowns (`30s`/`60s`) use deterministic video presentation timestamps (`pts_ms = (frame_index / native_fps) * 1000.0`), so CPU processing speed never alters rule correctness.
- **Direct-Cut FFmpeg Clips:** No rolling frame buffer is held in memory. Phase 1 saves `KEY_<violation_id>.jpg` immediately from the trigger frame; Phase 2 cuts an `8s` H.264 `yuv420p` (`-movflags +faststart`) clip directly from the source `.mp4` across `[trigger_pts_ms - 3000, trigger_pts_ms + 5000]` in a background thread.
- **Strictly 4 UI Views:** `/login`, `/dashboard`, `/violations`, and `/violations/:id`. Authenticated media uses `?token=<jwt>` so HTML5 `<video>` preserves native **HTTP 206 Partial Content** byte-range scrubbing.

---

## Current Project Status (Milestones D0–D6)

| Milestone | Status | Implemented Modules & Notes |
|---|---|---|
| **D0** — Scaffold & Contracts | Complete | Pydantic v2 contracts ([contracts/](contracts)), mock helpers ([mocks.py](contracts/mocks.py)), YAML configs ([config/](config)), packaging ([pyproject.toml](pyproject.toml), [requirements.txt](requirements.txt)) |
| **D1** — Vision Detect & Track | Complete | [vision/](vision) (`video_source.py`, `detector_tracker.py`, `debug_draw.py`), [pick_zone.py](scripts/pick_zone.py), [run_vision_demo.py](scripts/run_vision_demo.py), OpenVINO export/benchmark scripts |
| **D2** — `RESTRICTED_AREA` Rule | Complete | [rules/](rules) (`geometry.py`, `base.py`, `dwell.py`, `restricted_area.py`, `engine.py`); live-verified on `data/videos/corridor_test_01.mp4` |
| **D3** — Backend, Evidence & WS | Complete | [backend/](backend) (FastAPI REST routes, SQLite WAL ORM + seeder, bcrypt/JWT auth, `/ws/alerts`, direct FFmpeg clip worker, HTTP `206` range streaming, `pipeline_runner.py`) |
| **D4** — Frontend Console (4 Views) | Complete | [frontend/](frontend) (React 18 + Vite + TS + Tailwind: `/login`, `/dashboard`, `/violations`, `/violations/:id`, Vitest tests) |
| **D5** — `NO_PARKING` Rule | Partial (Footage) | [no_parking.py](rules/no_parking.py) implemented & unit-tested; `driveway_parking_01.mp4` only contains moving cars (`0.08s–2.16s`), so a parked-vehicle `.mp4` (`>= 5.0s` stationary) is still needed to trigger `NO_PARKING` live; `HELMET_VIOLATION` skipped cleanly (no manual helmet `.pt` supplied) |
| **D6** — Integration & Docs | Complete | [run_demo.py](scripts/run_demo.py), [reset_demo.py](scripts/reset_demo.py), [DEMO_RUNBOOK.md](docs/DEMO_RUNBOOK.md), end-to-end verified on `corridor_test_01.mp4` |

## Repository Layout

```text
.
├── config/          # cameras.yaml, inference.yaml, rules.yaml
├── contracts/       # Pydantic v2 contracts, mock helpers, tests/ (23 pytest)
├── vision/          # YOLOv8 + ByteTrack + OpenCV MP4 reader + debug draw, tests/ (10 pytest)
├── rules/           # Pure-Python geometry, PTS dwell tracker, RESTRICTED_AREA, NO_PARKING, tests/ (10 pytest)
├── backend/         # FastAPI app, SQLite WAL models, auth, FFmpeg evidence, WS, tests/ (5 pytest)
├── frontend/        # React 18 + Vite + TS + Tailwind (4 views), src/tests/ (7 vitest)
├── scripts/         # run_demo.py, reset_demo.py, run_vision_demo.py, pick_zone.py, export_openvino.py, benchmark_fps.py, check_links.py
├── data/videos/     # Local pre-recorded .mp4 test clips (gitignored)
├── models/          # Downloaded/exported YOLO & OpenVINO models (gitignored)
├── outputs/         # Annotated demo .mp4 videos from run_vision_demo.py (gitignored)
├── storage/         # surveillance.db, keyframes/, clips/ (gitignored)
└── docs/            # DEMO_SCOPE.md, DEMO_RUNBOOK.md, solo-demo-plan.md, specs, _archive/
```

---

## Prerequisites & Setup

### 1. System Tools
- **Python 3.10+** (verified with Python 3.14.2)
- **Node.js & npm** (verified with Node v26.13.0 / npm 11.20.0)
- **FFmpeg** (automatically provided via `imageio-ffmpeg` in Python dependencies, or system `ffmpeg` on `PATH`)

### 2. Backend & Vision Installation

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux/macOS:
# source .venv/bin/activate

python -m pip install -r requirements.txt
python -m pip install -e . --no-deps
cp .env.example .env
```

*(Note: `requirements.txt` uses the CPU build of PyTorch plus `openvino` and `lap>=0.5.12` for Ultralytics ByteTrack.)*

### 3. Frontend Installation

```bash
cd frontend
npm install
cd ..
```

### 4. Place Pre-Recorded Demo Videos
Place local `.mp4` test clips under `data/videos/` matching [config/cameras.yaml](config/cameras.yaml) (`corridor_test_01.mp4` and `driveway_parking_01.mp4`) and ensure zone polygons in [config/rules.yaml](config/rules.yaml) align with the footage (you can pick polygon coordinates interactively with `python scripts/pick_zone.py --video data/videos/corridor_test_01.mp4`).

---

## Running the Demo

### 1. Reset State Before a Clean Run (Optional)

```bash
python scripts/reset_demo.py
```

### 2. Start Backend + Video Pipeline Loop (Terminal 1)

```bash
python scripts/run_demo.py
# Or using Make:
# make demo
```

This initializes SQLite WAL (`Base.metadata.create_all()`), seeds the admin user (`admin` / `Admin@123` from `.env` defaults), cameras, and rules, and automatically starts looping configured `.mp4` cameras through YOLOv8 + ByteTrack + the rule engine. API documentation is served at `http://127.0.0.1:8000/docs`.

### 3. Start Frontend Dev Server (Terminal 2)

```bash
cd frontend
npm run dev
```

Open **`http://127.0.0.1:5173/login`** in Chrome (Vite proxies `/api` and `/ws` directly to `http://127.0.0.1:8000`).

---

## Demo Walkthrough

1. **Sign In (`/login`):** Log in as `admin` / `Admin@123`. You are redirected to `/dashboard`.
2. **Monitor Live Feed (`/dashboard`):** Confirm the header displays **`WS Live`**. Within seconds of `corridor_test_01.mp4` starting, a `RESTRICTED_AREA` dwell (`>= 2.0s`) triggers a **`NEW_INCIDENT`** WebSocket push and displays toast **`"Potential Violation Detected, Requires Review"`**.
3. **Filter Queue (`/violations`):** Open **Violations** in the header to filter incidents by **Rule Type**, **Review Status**, or **Camera**, inspect keyframe thumbnails, and paginate results.
4. **Inspect Evidence & Submit Human Review (`/violations/:id`):**
   - View the **Evidence Video Clip** (`8.0s` H.264 served via HTTP `206`, scrubbed with the timeline control) or toggle to the **Annotated Keyframe**.
   - Check telemetry (Camera, Rule ID, Detection Confidence %, Track ID `#`, Dwell Time seconds, Video Trigger PTS ms).
   - Enter mandatory **Review Notes** and click **Confirm**, **Dismiss**, or **Investigate** to persist the transition and append an immutable entry in **Immutable Audit History**.

---

## Verification & Measured Benchmarks

### Running Tests

```bash
# Backend, contracts, vision, and rule engine unit/integration tests
python -m pytest

# Frontend TypeScript build + Vitest tests
cd frontend && npm run build && npm test

# Documentation link integrity check
python scripts/check_links.py
```

### Observed Demo Metrics (Intel Core Ultra 5 125H, `corridor_test_01.mp4` 768x432)
- **Measured Offline Processing FPS (`pytorch/cpu`, `yolov8n.pt`, `imgsz=640`, `frame_stride=2`):**
  - `corridor_test_01.mp4` (596 frames): **`27.44 FPS`** (`21.72s`) via [scripts/run_vision_demo.py](scripts/run_vision_demo.py)
  - `driveway_parking_01.mp4` (377 frames): **`19.37 FPS`** (`19.47s`)
  - Benchmark sweep ([scripts/benchmark_fps.py](scripts/benchmark_fps.py), 596 frames on `corridor_test_01.mp4`, `imgsz=640`, `frame_stride=2`): `pytorch/cpu = 36.02 FPS`, `openvino/intel:gpu = 111.12 FPS`, `openvino/intel:npu = 83.45 FPS`.
- **Measured Alert Dispatch Latency (Trigger Ingest → WebSocket Client `NEW_INCIDENT`):** **`26.44 ms`** (`< 3.0s` target).

---

## Known Limitations & Future Work

### Current Demo Limitations
- **`SMOKING` Rule Omitted:** Pretrained COCO YOLOv8 has no `smoking_cue`/`cigarette` class; excluded from the demo.
- **`HELMET_VIOLATION` Skipped:** Requires a manually supplied pretrained helmet `.pt` weight file (`RC_HELMET_GATE_01` stays `is_enabled: false` in [config/rules.yaml](config/rules.yaml)).
- **`NO_PARKING` Footage Dependency:** `NO_PARKING` unit tests pass with synthetic stationary vehicles, while `data/videos/driveway_parking_01.mp4` contains only brief moving vehicles (`0.08s–2.16s` tracked durations) and produces `0` false-positive triggers. Supply a `.mp4` showing a stationary vehicle in the zone for `>= 5.0s` to trigger `NO_PARKING` live.
- **2D Image-Space Geometry & Static YAML Zones:** Polygons are evaluated in normalized 2D image coordinates (`config/rules.yaml`) rather than calibrated 3D homography or an in-browser drawing canvas.
- **Single-Process Offline File Input:** Only local `.mp4` files are supported; no live RTSP/multi-camera concurrency, Alembic migrations, Docker, or face blurring.

### Future Work
1. Curate annotated campus datasets and fine-tune custom detectors for `smoking_cue` (`SMOKING` rule) and `helmet` (`HELMET_VIOLATION`).
2. Add live RTSP/ONVIF stream ingestion with reconnect backoff and multi-camera worker scheduling.
3. Re-enable interactive HTML5 Canvas zone drawing UI, analytics trends, camera management CRUD, Alembic migrations, and automated face blurring on evidence exports.
