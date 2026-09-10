# Phase 12 — Backend API Integration

**Document ID:** `M3-PHASE-12`  
**Track:** M3 — Frontend / Dashboard Engineer  
**Estimated Duration:** Days 41–44 (Stage 7 & 8 Master Timeline)  
**Deliverables:** Production REST client service layer, Axios interceptors, WebSocket client with auto-reconnection and heartbeat ping, end-to-end endpoint mapping, and seamless toggle between Mock Mode and Live Backend.

---

## 1. Phase Objective
Formalize and harden the complete API integration layer between the M3 frontend and the M4 backend. This phase transitions the frontend from standalone mock fixtures to live HTTP and WebSocket communication with M4's FastAPI server. It provides unified error handling, automatic JWT Bearer token injection, session refresh, exponential backoff reconnection for WebSockets, and strict adherence to `BACKEND_API_SPEC.md`.

---

## 2. Why This Phase Exists
During early development, M3 relies on mock API fixtures to work in parallel. As M4 stabilizes backend endpoints, the frontend requires a clean, centralized service layer where mock switches can be disabled with a single environment variable (`VITE_USE_MOCK_API=false`). Phase 12 guarantees that:
- Individual UI components never make direct raw `fetch()` calls; all communication passes through typed service modules.
- Token expiration, network drops, and server errors are intercepted and handled uniformly.
- Real-time WebSockets maintain a resilient heartbeat and recover automatically if the backend restarts.

---

## 3. Prerequisites
- Completion of all preceding UI feature phases (Phases 01–11).
- Operational M4 FastAPI server running locally or on test staging (`http://localhost:8000`).
- Authoritative contracts in [Backend API Specification (`BACKEND_API_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md).

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** None directly.
- **M2 Dependency (Tracking & Rule Engine):** None directly.
- **M4 Dependency (Backend & Integration):** Full REST and WebSocket endpoint availability.

---

## 5. Inputs
- Authoritative Endpoints from `BACKEND_API_SPEC.md`:
  1. `POST /api/v1/auth/login` (Authentication)
  2. `GET /api/v1/auth/me` (Profile)
  3. `GET /api/v1/cameras` (Camera inventory)
  4. `GET /api/v1/cameras/{id}/snapshot` (Camera reference frame)
  5. `GET /api/v1/violations` (Paginated incidents)
  6. `GET /api/v1/violations/{id}` (Incident detail)
  7. `PATCH /api/v1/violations/{id}/review` (Human review submission)
  8. `GET /api/v1/evidence/keyframes/{filename}` (JPEG evidence)
  9. `GET /api/v1/evidence/clips/{filename}` (MP4 streaming)
  10. `GET /api/v1/rules` (Rule definitions)
  11. `POST /api/v1/rules/zones` (Zone configuration)
  12. `GET /api/v1/statistics/overview` (Dashboard & Analytics metrics)
  13. `ws://<host>:<port>/api/v1/ws/alerts` (Real-time alert push)

---

## 6. Detailed Implementation Tasks

### 6.1 Centralized Axios Client & Interceptor Hardening
In `src/services/api.ts`:
- Base instance configured with timeout:
  ```typescript
  import axios from 'axios';

  export const apiClient = axios.create({
    baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1',
    timeout: 10000,
    headers: {
      'Content-Type': 'application/json',
    },
  });
  ```
- **Request Interceptor:**
  - Retrieves token from storage.
  - Injects `Authorization: Bearer <token>` into headers.
- **Response Interceptor:**
  - Transforms backend error payloads (`{ error_code, message }`) into standardized JavaScript `ApiError` instances.
  - Catches `401 Unauthorized`: clears stored token, broadcasts logout event, and redirects to `/login`.
  - Catches `500 Internal Server Error`: wraps error in user-friendly message without exposing backend stack traces.

### 6.2 Domain-Specific Service Modules
Organize clean service modules under `src/services/`:
- `authService.ts`: `login()`, `getProfile()`, `logout()`.
- `cameraService.ts`: `getCameras()`, `getSnapshotUrl(id)`.
- `violationService.ts`: `getViolations(filters)`, `getViolationById(id)`, `submitReview(id, status, notes)`.
- `evidenceService.ts`: `getKeyframeUrl(path)`, `getClipUrl(path)`.
- `ruleService.ts`: `getRules()`, `saveZoneRule(rulePayload)`.
- `analyticsService.ts`: `getOverviewStats()`.

### 6.3 Resilient WebSocket Client Implementation
Create `src/services/websocketService.ts`:
- Manages connection to `ws://<host>:<port>/api/v1/ws/alerts`.
- **Heartbeat / Keep-Alive:** Sends client ping every 30 seconds to prevent intermediary NAT timeouts.
- **Auto-Reconnection:** On unexpected close or disconnect, implements exponential backoff reconnection:
  $$T_{\text{retry}} = \min(1000 \times 2^{\text{attempt}}, 30000)\text{ ms}$$
- **Event Dispatching:** Exposes subscription hooks for:
  - `NEW_INCIDENT`: Dispatches new potential violation to alert feed and increments pending badge.
  - `CLIP_READY`: Signals `EvidenceMediaViewer` that video clip transcoding is complete.
- **Status State:** Exposes connection state (`CONNECTED`, `CONNECTING`, `DISCONNECTED`).

### 6.4 Mock / Live Mode Switch Mechanism
- Ensure each service inspects `import.meta.env.VITE_USE_MOCK_API`.
- When set to `false`, requests flow directly to M4's FastAPI backend.
- When set to `true`, requests execute through `mockApi.ts` with artificial 200ms delay.

---

## 7. Expected Technical Outputs
1. Hardened `api.ts` with Bearer token injection and uniform error handling.
2. Complete domain-specific service suite matching all 13 backend endpoints.
3. Resilient `websocketService.ts` with exponential backoff and heartbeat.
4. Smooth environment-based toggle between mock and live backend.

---

## 8. Frontend Files, Components, and Modules Created/Modified
- `frontend/src/services/api.ts`
- `frontend/src/services/authService.ts`
- `frontend/src/services/cameraService.ts`
- `frontend/src/services/violationService.ts`
- `frontend/src/services/evidenceService.ts`
- `frontend/src/services/ruleService.ts`
- `frontend/src/services/analyticsService.ts`
- `frontend/src/services/websocketService.ts`
- `frontend/src/hooks/useWebSocket.ts`

---

## 9. Data and API Requirements
- Full conformance to `BACKEND_API_SPEC.md` without any endpoint alterations or invented paths.

---

## 10. UI States and Visual Feedback
- **API Connected:** Top header displays green indicator ("Pipeline Online").
- **WebSocket Reconnecting:** Amber top header pill ("WebSocket Reconnecting in 2s...").
- **Session Expired:** User redirected to `/login` with notification toast: *"Session expired. Please sign in again."*

---

## 11. Acceptance Criteria
- [ ] Setting `VITE_USE_MOCK_API=false` connects frontend directly to local M4 FastAPI server.
- [ ] Logging in generates valid JWT Bearer header attached to subsequent requests.
- [ ] Restarting the M4 backend process causes the frontend WebSocket client to automatically reconnect within 5 seconds.
- [ ] All 13 REST and WebSocket endpoints communicate without HTTP 422 Unprocessable Entity or schema validation errors.
- [ ] Review submissions via `PATCH /api/v1/violations/{id}/review` successfully persist in SQLite/PostgreSQL database.

---

## 12. Tests and Verification
- **API Interceptor Tests:** Mock Axios adapter verifying that Bearer token is appended to outgoing requests.
- **WebSocket Reconnection Tests:** Simulate server disconnect and verify retry counter increments with exponential delay.
- **Error Handling Tests:** Simulate 401, 403, and 500 responses and assert appropriate user-facing notifications.

---

## 13. Integration Points
- Direct M3 $\leftrightarrow$ M4 integration milestone.
- Validates the unified system architecture for final major-project defense.

---

## 14. Parallel Work Possible with Other Members
- M4 deploys endpoints while M3 runs integration smoke tests against each route sequentially.

---

## 15. What This Phase Unblocks
- Unblocks end-to-end integration and system-wide regression testing (Phase 15).

---

## 16. Potential Blockers and Failure Modes
- CORS errors if FastAPI fails to allow `http://localhost:5173` (Mitigation: M4 configures `CORSMiddleware` with `allow_origins=["*"]` or explicit frontend port).

---

## 17. Fallback Approach If Dependencies Are Unavailable
If an M4 endpoint has a temporary bug, M3 toggles `VITE_USE_MOCK_API=true` to continue frontend validation without disruption.

---

## 18. Documentation and Update Requirements
- Document all environment variables, endpoint mappings, and CORS configuration in `frontend/README.md`.
