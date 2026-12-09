# Phase 02: Backend Application Foundation

**Track:** M4 — Integration / Backend (Vaibhav)
**Depends on:** Phase 01
**Unblocks:** Phase 03 (database), Phase 04 (API layer)

---

## Purpose
Build the FastAPI ASGI application skeleton with dependency injection, CORS, structured logging, and health check endpoint.

## Tasks
- [ ] 2.1: Create `services/backend/app/main.py` with FastAPI app instance.
- [ ] 2.2: Configure CORS middleware for M3 frontend origin.
- [ ] 2.3: Implement `/health` endpoint returning system status.
- [ ] 2.4: Set up structured logging (JSON format).
- [ ] 2.5: Configure Uvicorn launcher with reload for development.
- [ ] 2.6: Create route modules: `auth`, `cameras`, `violations`, `rules`, `evidence`, `statistics`.

## Acceptance Criteria
- [ ] `uvicorn app.main:app --reload` starts without errors.
- [ ] `/health` returns `{"status": "ok"}`.
- [ ] CORS allows M3 frontend origin.
- [ ] Swagger docs accessible at `/docs`.

## Done When
FastAPI skeleton serves health check with Swagger docs and structured logging.
