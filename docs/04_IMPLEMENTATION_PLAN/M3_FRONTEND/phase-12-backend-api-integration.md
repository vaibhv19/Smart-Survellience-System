# Phase 12: Backend API Integration

**Track:** M3 — Frontend / Dashboard
**Depends on:** Phases 01–11 (all views built), M4 live backend
**Unblocks:** Phase 13 (error handling), Phase 15 (E2E testing)

---

## Purpose

Switch the frontend from mock fixtures to M4's live backend (`VITE_USE_MOCK=false`). Verify all views work against real REST endpoints and WebSocket streams.

---

## Tasks

- [ ] 12.1: Set `VITE_API_BASE_URL` pointing to M4's FastAPI server.
- [ ] 12.2: Toggle `VITE_USE_MOCK=false` and verify all API calls succeed.
- [ ] 12.3: Verify WebSocket `/ws/alerts` connection and real-time alerts.
- [ ] 12.4: Test video scrubbing against real H.264 clips (HTTP 206).
- [ ] 12.5: Test authentication against live JWT endpoint.
- [ ] 12.6: Test zone save/load against live rule configuration endpoint.
- [ ] 12.7: Document any API response differences from mock expectations.

---

## Acceptance Criteria

- [ ] All 8 views render correctly against live M4 backend.
- [ ] WebSocket alerts arrive and render in real-time.
- [ ] Video scrubbing works with byte-range streaming.
- [ ] Auth flow works with real JWT tokens.

---

## Done When

Frontend works end-to-end against live M4 backend with zero mock dependencies.
