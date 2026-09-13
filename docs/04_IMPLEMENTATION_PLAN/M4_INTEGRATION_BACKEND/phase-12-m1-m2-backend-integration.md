# Phase 12: M1/M2 Backend Integration

**Track:** M4 — Integration / Backend (Vaibhav)
**Depends on:** Phase 08 (event ingestion), M2 Phase 06 (rule output)
**Unblocks:** Milestone 1

---

## Purpose
Connect M2's rule output to M4's event queue, triggering evidence extraction and WebSocket alerts. This is M4's contribution to the Milestone 1 vertical slice.

## Tasks
- [ ] 12.1: Implement ingestion adapter connecting M2 event output → M4 `ViolationIngestionService`.
- [ ] 12.2: Wire frame buffer for evidence extraction at violation trigger time.
- [ ] 12.3: Trigger keyframe + clip generation on validated events.
- [ ] 12.4: Verify end-to-end: M2 event → DB row → keyframe → clip → WebSocket.
- [ ] 12.5: Profile processing latency.

## Acceptance Criteria
- [ ] M2 events flow through to DB with correct schema.
- [ ] Evidence generated within configured time windows.
- [ ] WebSocket broadcast works for connected M3 clients.

## Done When
M2 events trigger complete evidence pipeline and WebSocket alerts.
