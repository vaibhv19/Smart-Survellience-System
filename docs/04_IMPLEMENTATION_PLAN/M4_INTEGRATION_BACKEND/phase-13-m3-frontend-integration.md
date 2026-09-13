# Phase 13 — M3 Frontend Integration

**Document ID:** `M4-PHASE-13`  
**Track:** M4 — Integration / Backend / System Engineer (Vaibhav)
**Estimated Duration:** Days 45–47 (Stage 8 Master Timeline)  
**Deliverables:** M3 $\leftrightarrow$ M4 end-to-end API integration verification, CORS hardening, WebSocket alert channel synchronization, static media byte-range validation, and human review triage transaction verification.

---

## 1. Phase Objective
Execute comprehensive technical integration between the M4 backend and the M3 frontend web application. This phase validates that all 13 REST and WebSocket endpoints defined in `BACKEND_API_SPEC.md` operate seamlessly with M3's React Single-Page Application. It verifies CORS pre-flight negotiation, validates JWT token handling, confirms that browser HTML5 video players can scrub evidence clips via HTTP 206 Partial Content, and ensures that human review submissions update database records and audit logs atomically.

---

## 2. Why This Phase Exists
During early development, M3 relies on typed mock API fixtures (`mockApi.ts`) while M4 builds backend services. When the frontend cuts over to the live backend (`VITE_USE_MOCK_API=false`), integration issues typically emerge: browser CORS blocks, WebSocket handshake disconnects, missing byte-range headers preventing video seeking, or schema mismatches in review submissions. Phase 13 guarantees:
- Complete end-to-end compatibility across all 8 user-facing frontend views.
- Strict contract enforcement: Data transmitted from the backend matches the exact TypeScript interfaces defined in M3.
- Verification that human review determinations (`CONFIRMED`, `DISMISSED`) update database state and trigger audit trail entries without client-side error.

---

## 3. Prerequisites
- Completion of Phase 04 (API Layer), Phase 05 (Auth), Phase 08 (Violations), and Phase 09 (Evidence).
- Operational M3 React application running on `http://localhost:5173`.
- Specifications: [Backend API Specification (`BACKEND_API_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md) and [Frontend Specification (`FRONTEND_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/FRONTEND_SPEC.md).

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** None directly.
- **M2 Dependency (Tracking & Rule Engine):** None directly.
- **M3 Dependency (Frontend / Dashboard):** M3 Axios service layer and WebSocket client.
- **External & System Dependencies:** FastAPI CORS middleware, WebSocket protocol.

---

## 5. Inputs
- 13 REST and WebSocket endpoint contracts:
  1. `POST /auth/login`
  2. `GET /auth/me`
  3. `GET /cameras`
  4. `GET /cameras/{id}/snapshot`
  5. `GET /violations`
  6. `GET /violations/{id}`
  7. `PATCH /violations/{id}/review`
  8. `GET /evidence/keyframes/{filename}`
  9. `GET /evidence/clips/{filename}`
  10. `GET /rules`
  11. `POST /rules/zones`
  12. `GET /statistics/overview`
  13. `ws://<host>:<port>/api/v1/ws/alerts`

---

## 6. Detailed Implementation Tasks

### 6.1 CORS Configuration Verification
In `app/main.py`:
- Verify that `CORSMiddleware` explicitly allows frontend development and preview origins:
  ```python
  allow_origins=[
      "http://localhost:5173",
      "http://127.0.0.1:5173",
      "http://localhost:4173",
      "http://127.0.0.1:4173",
  ]
  ```
- Ensure `allow_credentials=True` is enabled so browser Axios requests can send cookies and Bearer headers.

### 6.2 WebSocket Handshake & Broadcast Synchronization
In `app/services/websocket_manager.py`:
- Verify WebSocket endpoint `ws://localhost:8000/api/v1/ws/alerts`:
  - Handles client connection requests and connection drops cleanly.
  - Broadcasts `NEW_INCIDENT` JSON payload when a new violation event persists.
  - Broadcasts `CLIP_READY` JSON payload when background FFmpeg transcoding finishes.
  - Supports client ping/pong heartbeats to keep connections alive through corporate firewalls.

### 6.3 Browser Video Streaming Handshake (HTTP 206)
- Test video streaming endpoint with actual browser client:
  - Inspect network tab in Chrome/Firefox devtools when opening `/incidents/:id`.
  - Verify that browser video player issues `Range: bytes=0-` and backend responds with `206 Partial Content`.
  - Confirm timeline scrubbing and frame-stepping advance smoothly without stalling or reloading the entire file.

### 6.4 Human Review Workflow Verification
- In M3, authenticate as `chief_proctor` (`ADMIN`).
- Open an incident, enter review notes, and click "Confirm Incident":
  - Dispatches `PATCH /api/v1/violations/{id}/review`.
  - Backend updates `review_status = "CONFIRMED"` in `violations` table.
  - Backend inserts record in `review_audit_logs`.
  - Returns updated `ViolationDetail` schema matching M3's TypeScript model.
  - M3 UI reflects status update immediately.

---

## 7. Expected Technical Outputs
1. Validated CORS configuration allowing zero-friction browser communication.
2. Verified WebSocket alert feed delivering real-time incident cards to M3 dashboard.
3. Verified HTTP 206 video streaming enabling smooth HTML5 seek bar scrubbing.
4. Atomically updated review audit logs upon proctor triage decisions.

---

## 8. Files, Modules, and Components Created or Modified
- `backend/app/main.py`
- `backend/app/services/websocket_manager.py`
- `backend/app/api/v1/endpoints/evidence.py`
- `backend/app/services/violation_service.py`
- `backend/tests/integration/test_m3_integration.py`

---

## 9. Data and API Requirements
- Full conformance to `BACKEND_API_SPEC.md` across all 13 endpoints.

---

## 10. Integration Points
- Direct M4 $\leftrightarrow$ M3 interface.
- Validates the presentation layer against real database records.

---

## 11. Acceptance Criteria
- [ ] Setting `VITE_USE_MOCK_API=false` in M3 connects successfully to M4 FastAPI backend.
- [ ] Proctor login in M3 succeeds, retrieves JWT, and renders protected dashboard views.
- [ ] Triggering a simulated violation inserts record and renders a live alert card in M3 in under 1 second.
- [ ] HTML5 video player in M3 scrubs smoothly through evidence clips using HTTP 206 byte ranges.
- [ ] Submitting review triage in M3 updates status in database and creates corresponding audit record.

---

## 12. Tests and Verification
- Execute `pytest tests/integration/test_m3_integration.py` simulating M3 frontend API call sequences.
- Perform manual browser smoke test verifying login, dashboard, video scrubbing, and review actions.

---

## 13. Parallel Work Possible with Other Members
- M3 resolves UI styling refinements.
- M4 prepares end-to-end pipeline in Phase 14.

---

## 14. What This Phase Unblocks
- Unblocks Phase 14 (End-to-End Vertical Slice Integration).

---

## 15. Potential Blockers and Failure Modes
- Browser caching video chunks aggressively (Mitigation: Add `Cache-Control: no-cache` to dynamic clip requests).

---

## 16. Fallback Approach If Dependencies Are Unavailable
If M3 frontend is unavailable, integration tests use `httpx.AsyncClient` with browser User-Agent headers to verify endpoint contracts.

---

## 17. Documentation Requirements
- Document CORS origins, WebSocket message schemas, and client cutover steps in `backend/README.md`.
