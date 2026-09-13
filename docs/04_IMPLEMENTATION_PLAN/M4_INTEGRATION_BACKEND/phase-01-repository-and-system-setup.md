# Phase 01 — Repository and System Setup

**Document ID:** `M4-PHASE-01`  
**Track:** M4 — Integration / Backend / System Engineer (Vaibhav)
**Estimated Duration:** Days 1–3 (Stage 1 Master Timeline)  
**Deliverables:** Unified repository structure, backend environment configuration, dependency management, configuration loader, directory scaffolding, logging foundation, and baseline health-check endpoint.

---

## 1. Phase Objective
Establish a clean, reproducible, and standardized system environment for the entire backend application, data persistence layer, and multi-module integration pipeline. This phase configures Python virtual environment management, defines explicit dependency boundaries, sets up configuration loading via `pydantic-settings`, establishes file storage directories for evidence media and recorded test streams, and validates reproducibility across team members' workstations.

---

## 2. Why This Phase Exists
Without an authoritative system structure and environment standard, team members encounter module import errors, conflicting Python packages, broken relative file paths, and environment variable desynchronization. Phase 01 guarantees that:
- Any team member can clone the repository, install Python dependencies, execute the startup script, and launch an operational backend instance in under 2 minutes.
- Evidence media directories, SQLite databases, and model weight paths are uniformly structured across Windows and Linux environments.
- Configuration parameters (database URLs, secret keys, storage paths, CORS origins) are decoupled from source code and managed cleanly via `.env` files.

---

## 3. Prerequisites
- Python 3.10+ (recommended: Python 3.11) installed on the development machine.
- Git configured locally.
- FFmpeg installed and accessible in the system `PATH` (required for video clipping and RTSP transcoding).
- Approved project specifications:
  - [Technology Stack Specification (`TECH_STACK.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/01_PROJECT_PLANNING/TECH_STACK.md)
  - [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md)
  - [M4 — Integration & Backend (`M4_INTEGRATION_BACKEND.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/03_WORK_SPLIT/M4_INTEGRATION_BACKEND.md)

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** None at setup stage. M4 defines directory placeholders for weights under `models/weights/`.
- **M2 Dependency (Tracking & Rule Engine):** None at setup stage. M4 defines namespace placeholder under `src/core/`.
- **M3 Dependency (Frontend / Dashboard):** None directly. M4 configures CORS origins to accommodate Vite dev server (`http://localhost:5173`).
- **External & System Dependencies:** Python virtual environment (`venv`), `pip`, system `ffmpeg`.

---

## 5. Inputs
- Technology choices from `TECH_STACK.md`: FastAPI, Uvicorn, SQLAlchemy 2.0, Pydantic v2, SQLite (dev default) / PostgreSQL (target).
- Security parameters: JWT HS256 secret keys, bcrypt hashing rounds.

---

## 6. Detailed Implementation Tasks

### 6.1 Backend Project Directory Structure
Establish the authoritative backend workspace under `backend/`:
```
backend/
├── app/
│   ├── api/
│   │   ├── v1/
│   │   │   ├── endpoints/
│   │   │   │   ├── auth.py
│   │   │   │   ├── cameras.py
│   │   │   │   ├── violations.py
│   │   │   │   ├── evidence.py
│   │   │   │   ├── rules.py
│   │   │   │   ├── statistics.py
│   │   │   │   └── ws.py
│   │   │   └── router.py
│   │   └── deps.py              # Dependency injection (DB session, RBAC guards)
│   ├── core/
│   │   ├── config.py            # Pydantic Settings configuration loader
│   │   ├── security.py          # Password hashing and JWT encoding/decoding
│   │   └── logging.py           # Structured logging configuration
│   ├── db/
│   │   ├── base.py              # DeclarativeBase and metadata
│   │   ├── session.py           # Engine creation and sessionmaker factory
│   │   └── init_db.py           # Database initial migration and seed bootstrap
│   ├── models/                  # SQLAlchemy 2.0 Declarative Models
│   │   ├── user.py
│   │   ├── camera.py
│   │   ├── rule.py
│   │   ├── violation.py
│   │   ├── evidence.py
│   │   └── audit.py
│   ├── schemas/                 # Pydantic v2 validation models (DTOs)
│   │   ├── auth.py
│   │   ├── camera.py
│   │   ├── rule.py
│   │   ├── violation.py
│   │   ├── evidence.py
│   │   └── statistics.py
│   ├── services/                # Business logic & hardware integration
│   │   ├── auth_service.py
│   │   ├── camera_service.py
│   │   ├── violation_service.py
│   │   ├── evidence_service.py
│   │   ├── rule_service.py
│   │   ├── stats_service.py
│   │   └── websocket_manager.py
│   ├── pipeline/                # AI & Tracking Integration Layer
│   │   ├── orchestrator.py      # Video ingestion & multi-camera runner
│   │   ├── m1_adapter.py        # Adapter for M1 detection outputs
│   │   └── m2_adapter.py        # Adapter for M2 violation events
│   └── main.py                  # ASGI application entrypoint
├── data/                        # Local data and persistent file storage (git-ignored)
│   ├── surveillance.db          # SQLite local database
│   ├── evidence/
│   │   ├── keyframes/           # Annotated still JPEG snapshots
│   │   └── clips/               # Trimmed MP4 video clips
│   └── videos/                  # Sample test footage files (.mp4)
├── scripts/
│   ├── seed_db.py               # Pre-populates test users and camera records
│   └── run_dev.bat              # Windows one-click startup script
├── tests/                       # Automated pytest test suites
│   ├── conftest.py
│   ├── unit/
│   ├── api/
│   └── integration/
├── .env.example                 # Environment template
├── .gitignore                   # Ignores .venv, data/, __pycache__, weights
├── requirements.txt             # Locked Python runtime dependencies
└── README.md                    # Developer setup and execution instructions
```

### 6.2 Dependency Specification (`requirements.txt`)
Pin production-grade dependencies in `backend/requirements.txt`:
```text
fastapi>=0.110.0,<0.111.0
uvicorn[standard]>=0.28.0,<0.29.0
pydantic>=2.6.0,<2.7.0
pydantic-settings>=2.2.0,<2.3.0
sqlalchemy>=2.0.28,<2.1.0
alembic>=1.13.1,<1.14.0
python-jose[cryptography]>=3.3.0
passlib[bcrypt]>=1.7.4
python-multipart>=0.0.9
websockets>=12.0
opencv-python-headless>=4.9.0.80
numpy>=1.26.0,<2.0.0
loguru>=0.7.2
aiofiles>=23.2.1
pytest>=8.0.0
pytest-asyncio>=0.23.0
httpx>=0.27.0
```

### 6.3 Configuration Management (`app/core/config.py`)
Implement `Settings` class utilizing `pydantic-settings`:
```python
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import List

class Settings(BaseSettings):
    PROJECT_NAME: str = "AI-Based Surveillance System Backend"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = Field("DEVELOPMENT_SECRET_KEY_CHANGE_IN_PRODUCTION", env="SECRET_KEY")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_SECONDS: int = 28800  # 8 Hours
    
    # Database
    DATABASE_URL: str = Field("sqlite:///./data/surveillance.db", env="DATABASE_URL")
    
    # Storage Paths
    BASE_DATA_DIR: str = "./data"
    EVIDENCE_KEYFRAME_DIR: str = "./data/evidence/keyframes"
    EVIDENCE_CLIP_DIR: str = "./data/evidence/clips"
    TEST_VIDEOS_DIR: str = "./data/videos"
    
    # CORS
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
    ]
    
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()
```

### 6.4 Storage Directory Bootstrap
Ensure that upon startup, `Settings` automatically initializes storage directories (`data/evidence/keyframes`, `data/evidence/clips`, `data/videos`) using `os.makedirs(..., exist_ok=True)` to prevent runtime file writing errors.

---

## 7. Expected Technical Outputs
1. Initialized Python environment verified with zero packaging conflicts.
2. Complete `backend/` directory scaffold matching modular service architecture.
3. Version-controlled `.env.example` documenting all configuration options.
4. Working `Settings` object loading environment overrides and creating file paths.

---

## 8. Files, Modules, and Components Created or Modified
- `backend/requirements.txt`
- `backend/.env.example`
- `backend/.gitignore`
- `backend/app/core/config.py`
- `backend/app/core/logging.py`
- `backend/README.md`

---

## 9. Data and API Requirements
- No external network or database connectivity required at Phase 01.
- Validates local filesystem write permissions for evidence directories.

---

## 10. Integration Points
- Upstream: Establishes repository root for all M4 backend and integration modules.
- Downstream: Unblocks Phase 02 (Application Foundation) and Phase 03 (Database Implementation).

---

## 11. Acceptance Criteria
- [ ] Running `python -m venv .venv` and `pip install -r requirements.txt` succeeds without dependency conflicts.
- [ ] Executing `python -c "from app.core.config import settings; print(settings.PROJECT_NAME)"` prints project title and successfully creates `data/evidence/` directories.
- [ ] `git status` confirms that `.env`, `.venv/`, and `data/` artifacts are excluded from version control.
- [ ] Another team member can clone the repository and run setup commands in under 2 minutes.

---

## 12. Tests and Verification
- Execute `pytest tests/unit/test_config.py` verifying that settings defaults load and environment overrides apply correctly.
- Verify that `os.path.exists(settings.EVIDENCE_KEYFRAME_DIR)` returns `True`.

---

## 13. Parallel Work Possible with Other Members
- M1 can execute dataset exploration and YOLO training.
- M2 can construct ByteTrack and Rule Engine modules.
- M3 can build React components using mock API fixtures.
- M4 establishes system foundation completely independently.

---

## 14. What This Phase Unblocks
- Unblocks Phase 02 (Backend Application Foundation) and Phase 03 (Database Schema Implementation).

---

## 15. Potential Blockers and Failure Modes
- Path separator discrepancies between Windows (`\`) and Linux (`/`) (Mitigation: Use `pathlib.Path` or `os.path.join` across all file operations).
- System FFmpeg missing from PATH (Mitigation: Include pre-flight warning check in config initialization).

---

## 16. Fallback Approach If Dependencies Are Unavailable
If system FFmpeg is missing, backend falls back to saving single keyframe snapshot images and marks video clip generation as `FAILED` without crashing the core API.

---

## 17. Documentation Requirements
- Write `backend/README.md` detailing prerequisites, venv creation, FFmpeg installation commands, and environment variable descriptions.
