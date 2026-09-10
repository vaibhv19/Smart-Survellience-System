# Phase 16 — Deployment and Demo Setup

**Document ID:** `M4-PHASE-16`  
**Track:** M4 — Integration / Backend / System Engineer (Vaibhav)
**Estimated Duration:** Days 54–55 (Stage 10 Master Timeline)  
**Deliverables:** One-click system startup script (`run_system.bat` / `run_system.sh`), database bootstrap and seed pipeline, sample test video bundle, offline demonstration mode, and evaluator demo script.

---

## 1. Phase Objective
Construct a reproducible, rock-solid deployment and demonstration package for the surveillance platform. This phase automates the simultaneous startup of backend services, database migrations, pipeline workers, and frontend development servers, provides an offline demonstration mode requiring zero external internet dependencies, and prepares a step-by-step evaluator presentation script for the final major-project examination.

---

## 2. Why This Phase Exists
A final-year project defense often takes place in an examination hall with unstable internet connectivity or strict firewall restrictions. If launching the system requires typing dozens of manual terminal commands or downloading cloud assets, demonstrations risk catastrophic failure. Phase 16 guarantees:
- One-click launch: A single script boots the database, runs migrations, starts the FastAPI backend, launches pipeline workers, and opens the frontend dashboard in the browser.
- 100% Offline operation: All model weights, video assets, SQLite databases, and npm dependencies run locally on the workstation.
- Predictable demo sequence: A structured 8-step live walkthrough ensures smooth demonstration before academic examiners.

---

## 3. Prerequisites
- Completion of Phase 14 (End-to-End Vertical Slice) and Phase 15 (System Testing).
- Verified production build of M3 frontend (`frontend/dist/`).

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** Local YOLO model weights file.
- **M2 Dependency (Tracking & Rule Engine):** Configured rule instances.
- **M3 Dependency (Frontend / Dashboard):** Compiled frontend assets or Vite dev server.
- **External & System Dependencies:** Python 3.10+, Node.js, FFmpeg.

---

## 5. Inputs
- Pre-seeded SQLite database: `data/surveillance.db`.
- Demonstration video asset: `data/videos/corridor_test_01.mp4`.
- Pre-configured administrator credentials: `chief_proctor` / `SecurePassword123!`.

---

## 6. Detailed Implementation Tasks

### 6.1 One-Click Startup Script (`scripts/run_system.bat` / `run_system.sh`)
Create automated Windows launcher `scripts/run_system.bat`:
```bat
@echo off
echo ===================================================
echo Starting AI Surveillance System - Campus Guardian
echo ===================================================

:: Check for virtual environment
if not exist .venv (
    echo Error: Python virtual environment (.venv) not found.
    echo Run python -m venv .venv and pip install -r requirements.txt first.
    pause
    exit /b 1
)

:: Activate virtual environment
call .venv\Scripts\activate

:: Ensure data directories exist
python -c "from app.core.config import settings; print('Config loaded successfully.')"

:: Apply database migrations and seeds
echo Initializing database and applying seed data...
alembic upgrade head
python scripts/seed_db.py

:: Start Backend Server in background window
echo Launching Backend REST & WebSocket Server on port 8000...
start "Surveillance Backend" cmd /k "call .venv\Scripts\activate && uvicorn app.main:app --host 0.0.0.0 --port 8000"

:: Wait 3 seconds for backend to initialize
timeout /t 3 /nobreak > nul

:: Start Frontend Server in background window
echo Launching Frontend Web Dashboard on port 5173...
cd ..\frontend
start "Surveillance Frontend" cmd /k "npm run dev"
cd ..\backend

:: Launch Pipeline Worker
echo Launching Video Ingestion Pipeline Worker...
start "Pipeline Worker" cmd /k "call .venv\Scripts\activate && python scripts/run_pipeline.py"

:: Open Web Dashboard in default browser
timeout /t 2 /nobreak > nul
start http://localhost:5173

echo ===================================================
echo System successfully launched!
echo Backend: http://localhost:8000/api/v1/docs
echo Frontend: http://localhost:5173
echo ===================================================
```

### 6.2 8-Step Evaluator Demonstration Script
Prepare structured script for project defense:
1. **System Launch:** Double-click `run_system.bat`. Show terminal logs initializing cleanly.
2. **Proctor Login:** In browser (`http://localhost:5173`), log in as `chief_proctor`.
3. **Dashboard Overview:** Tour KPI cards showing Active Cameras and Pending Reviews.
4. **Live Feed & Overlay Toggle:** Open `/live`. Show corridor video playing; toggle restricted zone polygon overlay on and off.
5. **Real-Time Violation Trigger:** Observe person entering server room. Show live alert card slide into dashboard via WebSocket within 500ms.
6. **Evidence Inspection:** Open incident details (`/incidents/:id`). Scrub through H.264 video clip; demonstrate $\pm 1$ frame-stepping buttons on HTML5 player.
7. **Human Review Submission:** Submit "Confirm Incident" review determination with audit notes; show instant status change to "Confirmed" and new audit log entry.
8. **Zone Configuration:** Open `/rules`. Draw a new polygon restricted zone on canvas snapshot; save rule and demonstrate hot-reloading into rule engine.

### 6.3 Offline Verification Checklist
- [ ] No external CDN links: All fonts, icons, and libraries bundled locally.
- [ ] No cloud database dependencies: SQLite operates locally.
- [ ] No external AI API calls: YOLO model executes locally via PyTorch.

---

## 7. Expected Technical Outputs
1. Tested `run_system.bat` and `run_system.sh` startup scripts.
2. 100% offline-ready surveillance platform.
3. Formatted evaluator demonstration walkthrough script.
4. Clean shutdown procedures releasing system resources.

---

## 8. Files, Modules, and Components Created or Modified
- `backend/scripts/run_system.bat`
- `backend/scripts/run_system.sh`
- `backend/scripts/seed_db.py`
- `backend/README.md`

---

## 9. Data and API Requirements
- Self-contained local filesystem and SQLite database.

---

## 10. Integration Points
- Unifies deployment across backend, database, pipeline worker, and frontend.

---

## 11. Acceptance Criteria
- [ ] Executing `run_system.bat` launches backend, frontend, and pipeline without manual commands.
- [ ] Web dashboard opens automatically in the browser on `http://localhost:5173`.
- [ ] System operates completely with machine disconnected from the internet (airplane mode).
- [ ] Demonstration flows smoothly through all 8 steps without crashes or errors.

---

## 12. Tests and Verification
- Test startup script on a clean workstation with network cable disconnected and Wi-Fi disabled.

---

## 13. Parallel Work Possible with Other Members
- Team conducts rehearsal presentations and role-plays examiner Q&A.

---

## 14. What This Phase Unblocks
- Unblocks Phase 17 (Final Handoff and Archival).

---

## 15. Potential Blockers and Failure Modes
- Port conflicts if port 8000 or 5173 is already in use (Mitigation: Script checks port availability before binding).

---

## 16. Fallback Approach If Dependencies Are Unavailable
If one-click script fails, developer executes manual 3-terminal startup commands documented in README.

---

## 17. Documentation Requirements
- Document startup commands, demo script walkthrough, and troubleshooting FAQ in `backend/README.md`.
