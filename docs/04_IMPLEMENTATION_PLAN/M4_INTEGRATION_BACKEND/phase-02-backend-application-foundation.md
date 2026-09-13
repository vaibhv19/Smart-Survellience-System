# Phase 02 — Backend Application Foundation

**Document ID:** `M4-PHASE-02`  
**Track:** M4 — Integration / Backend / System Engineer (Vaibhav)
**Estimated Duration:** Days 4–6 (Stage 1 Master Timeline)  
**Deliverables:** FastAPI application instance (`main.py`), ASGI server configuration (Uvicorn), CORS middleware, standardized error response handlers, structured logging, and system health-check endpoints.

---

## 1. Phase Objective
Construct the core FastAPI application foundation, middleware pipeline, and centralized error handling framework adhering to `BACKEND_API_SPEC.md`. This phase establishes an ASGI application capable of high-throughput asynchronous request processing, configures CORS for web dashboard communication, enforces uniform JSON error responses (`error_code`, `message`, `timestamp`), and exposes comprehensive system health diagnostics.

---

## 2. Why This Phase Exists
A robust backend requires consistent request handling, strict input validation, and structured error responses. If endpoints return arbitrary 500 HTML error pages or unformatted exceptions, the M3 frontend cannot reliably present actionable user feedback. Phase 02 guarantees:
- Uniform error structures matching the contracts in `BACKEND_API_SPEC.md` Section 1.
- Cross-Origin Resource Sharing (CORS) correctly configured to allow local browser interactions without security exceptions.
- Centralized structured logging capturing incoming API telemetry and pipeline events for debugging.

---

## 3. Prerequisites
- Completion of Phase 01 (`PHASE_01_REPOSITORY_AND_SYSTEM_SETUP.md`).
- Approved API specification in [Backend API Specification (`BACKEND_API_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md).

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** None.
- **M2 Dependency (Tracking & Rule Engine):** None.
- **M3 Dependency (Frontend / Dashboard):** M3 frontend origin (`http://localhost:5173`) whitelisted in CORS middleware.
- **External & System Dependencies:** FastAPI, Uvicorn, Pydantic.

---

## 5. Inputs
- Error response specification from `BACKEND_API_SPEC.md` Section 1:
  ```json
  {
    "error_code": "RESOURCE_NOT_FOUND",
    "message": "Detailed human-readable explanation of error.",
    "timestamp": "2026-09-10T14:30:00Z"
  }
  ```
- Health endpoint specifications: `GET /api/v1/health`.

---

## 6. Detailed Implementation Tasks

### 6.1 Application Entrypoint (`app/main.py`)
Initialize FastAPI instance with metadata and lifecycle event hooks:
```python
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timezone
import time
from app.core.config import settings
from app.core.logging import logger
from app.api.v1.router import api_router

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url=f"{settings.API_V1_STR}/docs",
    redoc_url=f"{settings.API_V1_STR}/redoc",
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request Timing & Logging Middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    duration_ms = round((time.time() - start_time) * 1000, 2)
    logger.info(f"{request.method} {request.url.path} - {response.status_code} ({duration_ms}ms)")
    return response

# Mount API v1 Router
app.include_router(api_router, prefix=settings.API_V1_STR)
```

### 6.2 Standardized Global Exception Handling
Implement centralized exception interceptors ensuring no raw stack traces leak to client applications:
```python
class AppException(Exception):
    def __init__(self, error_code: str, message: str, status_code: int = status.HTTP_400_BAD_REQUEST):
        self.error_code = error_code
        self.message = message
        self.status_code = status_code

@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error_code": exc.error_code,
            "message": exc.message,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
    )

@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception(f"Unhandled system exception: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error_code": "INTERNAL_SERVER_ERROR",
            "message": "An unexpected internal error occurred. Please contact the administrator.",
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
    )
```

### 6.3 System Health Check & Telemetry Endpoints
Create `app/api/v1/endpoints/health.py`:
- `GET /api/v1/health`: Returns API status, current UTC time, application version, database connectivity indicator, and storage capacity health.
  ```json
  {
    "status": "HEALTHY",
    "version": "1.0.0",
    "timestamp": "2026-09-10T14:30:00Z",
    "database": "CONNECTED",
    "storage": {
      "keyframes_writable": true,
      "clips_writable": true
    }
  }
  ```

---

## 7. Expected Technical Outputs
1. Operational ASGI server bootable via `uvicorn app.main:app --reload`.
2. Interactive Swagger UI accessible at `http://localhost:8000/api/v1/docs`.
3. Standardized error handling middleware formatting all exceptions into JSON.
4. Comprehensive health diagnostic endpoint at `/api/v1/health`.

---

## 8. Files, Modules, and Components Created or Modified
- `backend/app/main.py`
- `backend/app/core/exceptions.py`
- `backend/app/api/v1/router.py`
- `backend/app/api/v1/endpoints/health.py`
- `backend/tests/api/test_health.py`

---

## 9. Data and API Requirements
- `GET /api/v1/health` (Public endpoint, no authentication required).

---

## 10. Integration Points
- Upstream: Consumes `settings` from Phase 01.
- Downstream: Houses routers for Phase 04 (APIs), Phase 05 (Auth), and Phase 08 (Violations).
- Frontend Handshake: Provides CORS access for M3 React dashboard.

---

## 11. Acceptance Criteria
- [ ] Running `uvicorn app.main:app --port 8000` starts server without warning or syntax errors.
- [ ] Querying `GET http://localhost:8000/api/v1/health` returns HTTP 200 with JSON payload `{"status": "HEALTHY", ...}`.
- [ ] Triggering an unhandled exception returns HTTP 500 with uniform JSON structure `{ "error_code": "INTERNAL_SERVER_ERROR", ... }` and never leaks a raw Python traceback.
- [ ] Browser requests from `http://localhost:5173` successfully pass CORS pre-flight (`OPTIONS`) checks.

---

## 12. Tests and Verification
- Execute `pytest tests/api/test_health.py` using `httpx.AsyncClient`.
- Verify that request logger logs HTTP method, path, status code, and latency in milliseconds.

---

## 13. Parallel Work Possible with Other Members
- M3 can configure Axios baseURL to `http://localhost:8000/api/v1` and verify connectivity against `/health`.
- M1/M2 continue detector and tracker development.

---

## 14. What This Phase Unblocks
- Unblocks Phase 03 (Database Implementation) and Phase 04 (API Layer & Data Access).

---

## 15. Potential Blockers and Failure Modes
- Port 8000 already occupied by another local service (Mitigation: Allow `--port` command line override or specify `PORT` environment variable).

---

## 16. Fallback Approach If Dependencies Are Unavailable
Not applicable. Core FastAPI functionality is self-contained.

---

## 17. Documentation Requirements
- Document API documentation URLs (`/api/v1/docs` and `/api/v1/redoc`) and standardized error codes in `backend/README.md`.
