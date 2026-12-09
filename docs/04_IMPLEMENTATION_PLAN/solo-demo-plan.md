# Solo Demo Implementation Plan (Milestones D0–D6)

**Authority:** [DEMO_SCOPE.md](../DEMO_SCOPE.md)  
**Archived Team Plan:** [Archived 4-Person Master Timeline](../_archive/team-plan/00-master-timeline.md)  
**Target:** Single-developer working B.Tech demo build (replaces 4-person milestones M0–M11)

---

## Milestone Overview

| Milestone | Focus | Key Deliverable |
|---|---|---|
| **D0** | Scaffold + Contracts | Repo structure, Python venv, frontend scaffold, `config/rules.yaml`, Pydantic Contracts 1/2/5 |
| **D1** | Detect + Track | Pretrained YOLOv8 (COCO → `person`, `motorcycle`, `vehicle`) + Ultralytics ByteTrack (`bytetrack.yaml`) |
| **D2** | `RESTRICTED_AREA` Rule | Ray-casting PIP on foot-point + PTS dwell timer (`>= 2.0s`) + cooldown → `PotentialViolationEvent` |
| **D3** | Backend + Evidence + WebSocket | FastAPI, SQLite WAL (`create_all()`), single admin JWT login, JPEG + 8s H.264 clip, `/ws/alerts`, HTTP 206, review `PATCH` + audit log, background pipeline thread |
| **D4** | Frontend (4 Views) | React 18 + Vite + TS + Tailwind: Login, Dashboard/Live Alert Feed, Violations List w/ filters, Violation Detail + Evidence Viewer + Review actions |
| **D5** | `NO_PARKING` (+ Optional `HELMET_VIOLATION`) | Stationary vehicle/motorcycle dwell rule (`>= 5.0s`); optional helmet rule only if manual weights provided |
| **D6** | Demo Polish + README | End-to-end rehearsal on `data/videos/*.mp4`, seed script, runbook & root `README.md` |

---

## D0 — Scaffold & Contracts

### Checklist
- [ ] Create project directory layout (`backend/`, `vision/`, `frontend/`, `config/`, `data/videos/`, `storage/keyframes/`, `storage/clips/`).
- [ ] Initialize Python 3.10+ virtual environment with pinned core dependencies (`ultralytics`, `opencv-python-headless`, `fastapi`, `uvicorn`, `sqlalchemy`, `pydantic`, `pyyaml`, `imageio-ffmpeg`, `passlib[bcrypt]`, `python-jose`).
- [ ] Initialize React 18 + Vite + TypeScript + TailwindCSS under `frontend/`.
- [ ] Create `config/rules.yaml`, `config/cameras.yaml`, and `config/inference.yaml` (`backend: pytorch`, `device: cpu`, `model: yolov8n.pt`, `imgsz: 640`, `frame_stride: 2`; optional OpenVINO support, no CUDA dependencies).
- [ ] Implement Pydantic v2 schemas for Contract 1 (`DetectionBatch`), Contract 2 (`TrackedBatch` / active tracks), and Contract 5 (`PotentialViolationEvent`).
- [ ] Add `mock_detection_generator()` and `generate_mock_violation()` smoke tests.

### Acceptance Criteria
- [ ] Pydantic schema unit tests pass for Contract 1 and Contract 5 (validating `violation_id`, `[0.0, 1.0]` bounds, `review_status="PENDING_REVIEW"`, `severity` in `LOW|MEDIUM|HIGH`).
- [ ] `config/rules.yaml` loads cleanly with validated normalized polygons (`>= 3` vertices).
- [ ] Frontend dev server (`npm run dev`) and FastAPI health/docs (`/docs`) start cleanly.

---

## D1 — Detection & Tracking (Pretrained YOLOv8 + Ultralytics ByteTrack)

### Checklist
- [ ] Implement `.mp4` reader yielding `(frame_bgr, frame_index, pts_timestamp_ms)` using deterministic PTS formula `(frame_index / native_fps) * 1000`.
- [ ] Implement `vision/detector_tracker.py` reading `config/inference.yaml` (`backend: pytorch | openvino`, `device: cpu | intel:cpu | intel:gpu | intel:npu`, `imgsz`, `frame_stride`, `model`). No CUDA code paths.
- [ ] Load pretrained COCO YOLOv8 (`yolov8n.pt`, or OpenVINO export in `models/` when `backend: openvino`) and map COCO classes: `0 -> person`, `3 -> motorcycle`, `2/5/7 -> vehicle`.
- [ ] When `frame_stride > 1`, skip detection/tracking inference on intermediate frames while advancing `frame_index` and `pts_timestamp_ms` monotonically.
- [ ] Run Ultralytics built-in ByteTrack via `model.track(..., persist=True, tracker="bytetrack.yaml")` (do **not** implement custom Kalman/ByteTrack).
- [ ] Convert tracked boxes to normalized `[x1, y1, x2, y2]` in `[0.0, 1.0]`, compute bottom-center `centroid_normalized = [(x1 + x2) / 2, y2]`, and maintain a short rolling position window for normalized velocity (`velocity_norm_per_sec`).

### Acceptance Criteria
- [ ] Processes a sample `.mp4` from `data/videos/` without crashes and emits normalized tracks (`track_id`, `class_name`, `track_state`, `bbox_normalized`, `centroid_normalized`).
- [ ] All coordinates strictly satisfy `0.0 <= x1 < x2 <= 1.0` and `0.0 <= y1 < y2 <= 1.0`.
- [ ] Track IDs remain stable across consecutive frames on recorded campus/test footage.

---

## D2 — `RESTRICTED_AREA` Rule

### Checklist
- [ ] Implement ray-casting `point_in_polygon(px, py, vertices_normalized)` utility.
- [ ] Implement `RestrictedAreaRule` loading polygon zones and parameters from `config/rules.yaml`.
- [ ] Accumulate PTS-based dwell time per `(track_id, zone_id)` when a `person` track's foot-point is inside the polygon; reset on exit.
- [ ] Emit Contract 5 `PotentialViolationEvent` (`rule_type="RESTRICTED_AREA"`, `review_status="PENDING_REVIEW"`) when dwell `>= 2.0s`, then enforce per-track/zone cooldown (`30s`).
- [ ] Write unit tests for brief pass-through (`< 2.0s`, 0 events), sustained dwell (`>= 2.0s`, 1 event), exit reset, and cooldown suppression.

### Acceptance Criteria
- [ ] Brief transit (`< 2.0s`) produces 0 events; sustained presence (`>= 2.0s`) produces exactly 1 `PotentialViolationEvent`.
- [ ] Duplicate triggers during the cooldown window are suppressed.
- [ ] All unit tests pass via `pytest`.

---

## D3 — Backend, Evidence Pipeline & WebSocket

### Checklist
- [ ] Implement SQLAlchemy 2.0 models (`users`, `cameras`, `rule_configurations`, `violations`, `evidence`, `review_audit_logs`) using SQLite WAL (`journal_mode=WAL`, `synchronous=NORMAL`, `foreign_keys=ON`, `busy_timeout=15000`) initialized via `Base.metadata.create_all()` (no Alembic).
- [ ] Seed one `ADMIN` demo user and camera/rule records from `config/rules.yaml`.
- [ ] Implement JWT login (`POST /api/v1/auth/login`, `GET /api/v1/auth/me`) and RBAC dependencies (`ADMIN`, `OPERATOR` constants preserved).
- [ ] Implement REST endpoints: `GET /api/v1/violations` (filters: `camera_id`, `rule_type`, `review_status`, `severity`, pagination), `GET /api/v1/violations/{id}`, `PATCH /api/v1/violations/{id}/review` (writes immutable `review_audit_logs` row), `GET /api/v1/statistics/overview`, `GET /api/v1/cameras`.
- [ ] Implement two-phase evidence worker:
  - Phase 1: burn bounding boxes/zone overlay into the trigger frame JPEG keyframe (`storage/keyframes/KEY_<violation_id>.jpg`), persist DB record (`clip_status="PENDING"`), broadcast `NEW_INCIDENT` on `/ws/alerts`.
  - Phase 2: cut `8.0s` clip directly from the source `.mp4` video file via `ffmpeg` from `max(0, trigger_pts_ms - 3000)` to `min(video_duration_ms, trigger_pts_ms + 5000)`, re-encoded to H.264 `yuv420p` with `-movflags +faststart` (`storage/clips/CLIP_<violation_id>.mp4`), update `clip_status="READY"`, broadcast `CLIP_READY` (no rolling frame buffer required).
- [ ] Implement `/api/v1/evidence/keyframes/{file}` and `/api/v1/evidence/clips/{file}` with HTTP `206 Partial Content` byte-range streaming.
- [ ] Wire single-process background pipeline thread pushing `PotentialViolationEvent` into FastAPI's event queue.

### Acceptance Criteria
- [ ] Single-process server starts, runs offline CPU video pipeline thread using video PTS, persists violation + keyframe within `<= 3.0s` from event trigger to dashboard display, and broadcasts `NEW_INCIDENT` over `/ws/alerts`.
- [ ] `CLIP_READY` fires once `8s` H.264 MP4 clip finishes encoding; HTTP `206` range requests return valid partial bytes.
- [ ] `PATCH /api/v1/violations/{id}/review` updates `review_status` and appends an immutable `review_audit_logs` record.

---

## D4 — Frontend (4 Demo Views Only)

### Checklist
- [ ] Build AppShell and routing for strictly **4 views**:
  1. **Login** (`/login`) — JWT auth form and token storage.
  2. **Dashboard / Live Alert Feed** (`/dashboard`) — KPI summary cards + real-time WebSocket `/ws/alerts` feed and toast notifications.
  3. **Violations List** (`/incidents`) — paginated table with filters (`rule_type`, `review_status`, `severity`, `camera_id`).
  4. **Violation Detail & Evidence Viewer** (`/incidents/:id`) — server-annotated keyframe tab, HTML5 `<video>` player for `8s` MP4 clip (with `PENDING` banner auto-updating on `CLIP_READY`), telemetry metadata, and review form (`Confirm as Potential Violation`, `Dismiss as False Alarm`, `Under Investigation` + mandatory review notes).
- [ ] Enforce non-punitive UI labels ("Potential Violation", "Requires Human Review") across all components.

### Acceptance Criteria
- [ ] All 4 views build cleanly (`npm run build`) with zero TypeScript errors.
- [ ] New alerts from backend appear live on Dashboard without page refresh within `<= 3.0s` of event trigger.
- [ ] `8s` MP4 evidence clip plays and scrubs smoothly in the browser.
- [ ] Submitting review triage persists decision and displays updated audit history.

---

## D5 — `NO_PARKING` Rule (+ Optional `HELMET_VIOLATION`)

### Checklist
- [ ] Implement `NoParkingRule`: check `vehicle`/`motorcycle` bottom-center anchor inside `NO_PARKING` polygon from `config/rules.yaml`, require stationary velocity (`velocity_norm_per_sec < 0.05`), and trigger after dwell `>= 5.0s` with cooldown (`60s`).
- [ ] Add unit tests for moving vehicle pass-through (0 events), brief stop `< 5.0s` (0 events), and stationary parking `>= 5.0s` (1 event).
- [ ] *(Optional — only if manual helmet `.pt` weights are supplied)*: Implement `HelmetViolationRule` associating `person` + `motorcycle` (`IoU >= 0.35`) and checking top 25% head region for `helmet` absence over `>= 1.0s`.

### Acceptance Criteria
- [ ] `NO_PARKING` triggers on parked test `.mp4` clip after `>= 5.0s` and ignores moving traffic.
- [ ] If helmet weights are not provided, demo runs cleanly with `RESTRICTED_AREA` and `NO_PARKING` without errors.

---

## D6 — Demo Polish & Documentation

### Checklist
- [ ] Prepare deterministic demo `.mp4` clips in `data/videos/` and matching `config/rules.yaml` presets.
- [ ] Add one-command startup instructions, measured processing FPS, and demo walkthrough in root `README.md` (including manual helmet weight instructions if used).
- [ ] Rehearse full end-to-end demo: start single-process backend + frontend, run recorded `.mp4`, observe WebSocket alert (`<= 3.0s` from trigger to display), play `8s` clip, submit review decision, verify audit log.

### Acceptance Criteria
- [ ] End-to-end demo completes crash-free on Intel Core Ultra 5 125H laptop from clean startup.
- [ ] Alert latency `<= 3.0s` from trigger to dashboard display, `8s` clip playable/scrubbable, and review audit log verified in UI and SQLite DB.
