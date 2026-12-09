# Phase 13: M3 Frontend Integration

**Track:** M4 — Integration / Backend (Vaibhav)
**Depends on:** Phases 04–11 (all REST endpoints), M3 Phase 12

---

## Purpose
Serve live REST endpoints and WebSocket stream to M3 frontend, verifying all Contract 7 endpoints work correctly.

## Tasks
- [ ] 13.1: Verify all REST endpoints return correct JSON per Contract 7.
- [ ] 13.2: Test WebSocket `/ws/alerts` with M3 client.
- [ ] 13.3: Verify HTTP 206 byte-range streaming for video clips.
- [ ] 13.4: Verify camera snapshot JPEG serving.
- [ ] 13.5: Test CORS configuration with M3's origin.
- [ ] 13.6: Document any endpoint adjustments needed.

## Acceptance Criteria
- [ ] M3 frontend renders all 8 views against live M4 backend.
- [ ] WebSocket alerts arrive in real-time.
- [ ] Video scrubbing works smoothly.

## Done When
M3 fully operational against live M4 backend.
