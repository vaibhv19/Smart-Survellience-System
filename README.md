# AI-Based Surveillance Rule Violation Detection System (Solo Demo)

An academic B.Tech final-year **solo demo build** that processes pre-recorded surveillance video (`.mp4`) to detect **Potential Violations** and package visual evidence for **mandatory human review**.

> [!IMPORTANT]
> **Non-Punitive Design:** The system flags **Potential Violations** (`review_status = "PENDING_REVIEW"`) as decision-support briefs for authorized staff. It never declares guilt or issues automated penalties.

**Top-Level Authority:** [docs/DEMO_SCOPE.md](docs/DEMO_SCOPE.md)  
**Implementation Roadmap:** [docs/04_IMPLEMENTATION_PLAN/solo-demo-plan.md](docs/04_IMPLEMENTATION_PLAN/solo-demo-plan.md)  
**Documentation Index:** [docs/readme.md](docs/readme.md)

---

## Demo Scope Overview

| Layer | Demo Specification |
|---|---|
| **Input** | Pre-recorded `.mp4` files only (`data/videos/`), no live RTSP |
| **Detection** | Pretrained YOLOv8 (COCO) mapping `person`, `motorcycle`, and `car`/`bus`/`truck` → `vehicle` (no custom training) |
| **Tracking** | Ultralytics built-in ByteTrack (`model.track(..., tracker="bytetrack.yaml")`) |
| **Rules** | `RESTRICTED_AREA` (foot-point in polygon, dwell `>= 2.0s`), `NO_PARKING` (stationary vehicle in polygon, dwell `>= 5.0s`), and optional `HELMET_VIOLATION` (only if external helmet `.pt` weights are supplied manually) |
| **Evidence** | Two-phase: annotated JPEG keyframe immediately + async `8s` H.264 MP4 clip (`3s` pre-roll + `5s` post-roll) |
| **Backend** | FastAPI + SQLAlchemy 2.0 + SQLite (WAL mode via `create_all()`, no Alembic), single seeded `ADMIN` JWT login, REST + WebSocket `/ws/alerts`, HTTP `206` clip streaming, review `PATCH` with immutable `review_audit_logs` |
| **Frontend** | React 18 + Vite + TypeScript + TailwindCSS with **4 views**: Login, Dashboard / Live Alert Feed, Violations List with filters, Violation Detail + Evidence Viewer + Review actions (`CONFIRMED`, `DISMISSED`, `UNDER_INVESTIGATION`) |
| **Configuration** | Normalized polygons and thresholds defined statically in `config/rules.yaml` and `config/cameras.yaml` |
| **Runtime** | Single Python process (vision/rules run in a background thread and push events to FastAPI via a queue) |

Deferred full-scope items (`SMOKING`, custom YOLO training, UI zone canvas editor, analytics page, camera management UI, `AUDITOR` role, Docker, ONNX/TensorRT, Alembic, live RTSP, face blurring, multi-camera, soak tests, 80% coverage gate) are documented in [docs/DEMO_SCOPE.md](docs/DEMO_SCOPE.md).

---

## Current Repository Status

- **Milestone D0 (Complete):** Monorepo scaffold, YAML configs, packaging (`pyproject.toml`, `requirements.txt`, `.env.example`), Pydantic v2 interface contracts (`contracts/`), mock generators (`contracts/mocks.py`), and contract unit tests (`contracts/tests/`).
- **Milestones D1–D6 (Pending):** `vision/`, `rules/`, `backend/`, and `frontend/` are currently package stubs ready for implementation per [solo-demo-plan.md](docs/04_IMPLEMENTATION_PLAN/solo-demo-plan.md).

---

## Repository Layout

```text
.
├── config/
│   ├── cameras.yaml          # Recorded .mp4 camera definitions
│   └── rules.yaml            # Normalized polygon zones, dwell thresholds, cooldowns
├── contracts/                # Pydantic v2 contracts (Contracts 1–3, 5–9) + mocks + tests
├── vision/                   # [Stub — D1] Pretrained YOLOv8 + Ultralytics ByteTrack
├── rules/                    # [Stub — D2/D5] Spatial/temporal rule evaluators
├── backend/                  # [Stub — D3] FastAPI, SQLite WAL, evidence worker, pipeline thread
├── frontend/                 # [Stub — D4] React 18 + Vite + TS + Tailwind (4 demo views)
├── data/videos/              # Local pre-recorded .mp4 demo clips (gitignored)
├── storage/
│   ├── keyframes/            # Annotated JPEG keyframes (gitignored)
│   └── clips/                # 8s H.264 MP4 evidence clips (gitignored)
├── scripts/
│   ├── check_links.py        # Verifies relative Markdown links under docs/
│   └── run_tests.ps1         # PowerShell test runner
├── docs/                     # Specs, DEMO_SCOPE.md, solo-demo-plan.md, archived team plans
├── .env.example
├── Makefile
├── pyproject.toml
└── requirements.txt
```

---

## Quick Start (Current Environment)

### 1. Environment & Dependencies

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux/macOS:
# source .venv/bin/activate

python -m pip install -r requirements.txt
cp .env.example .env
```

*(Optional `HELMET_VIOLATION` rule:)* COCO pretrained YOLOv8 does not include a `helmet` class. To enable `HELMET_VIOLATION` later in D5, manually place a verified pretrained helmet `.pt` weight file locally, set `HELMET_MODEL_WEIGHTS` in `.env`, and set `is_enabled: true` for `RC_HELMET_GATE_01` in `config/rules.yaml`.

### 2. Run Existing Checks & Tests

```bash
# Run Pydantic contract & YAML config tests
python -m pytest

# Verify documentation link integrity
python scripts/check_links.py
```

Or on Windows PowerShell:

```powershell
.\scripts\run_tests.ps1
.\scripts\run_tests.ps1 -Target links
```

---

## Documentation & Limitations

- **Authoritative Interface Contracts:** [docs/02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md](docs/02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md)
- **Known Demo Limitations & Future Work:** See [docs/DEMO_SCOPE.md](docs/DEMO_SCOPE.md#4-limitations-and-future-work) (no custom training/`SMOKING` rule, pre-recorded `.mp4` only, 2D image-space geometry, static YAML zones, single-process SQLite).
