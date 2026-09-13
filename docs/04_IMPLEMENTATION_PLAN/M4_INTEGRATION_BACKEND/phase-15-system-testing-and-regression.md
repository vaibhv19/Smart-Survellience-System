# Phase 15: System Testing and Regression

**Track:** M4 — Integration / Backend (Vaibhav)
**Depends on:** Phase 14 (E2E pipeline)

---

## Purpose
Comprehensive pytest suite covering all REST endpoints, WebSocket lifecycle, DB transactions, and a 60-minute continuous pipeline soak test.

## Tasks
- [ ] 15.1: API integration tests via FastAPI `TestClient` (auth, violations, cameras, rules, statistics).
- [ ] 15.2: WebSocket lifecycle tests (connect, receive, disconnect, reconnect).
- [ ] 15.3: DB concurrency tests (concurrent reads/writes without lock timeouts).
- [ ] 15.4: Evidence pipeline tests (valid JPEG, valid H.264, HTTP 206).
- [ ] 15.5: 60-minute continuous soak test on benchmark video.
- [ ] 15.6: Memory leak detection during soak test.
- [ ] 15.7: ≥80% code coverage target.

## Acceptance Criteria
- [ ] All API tests pass via `TestClient`.
- [ ] 60-minute soak test completes without crashes or memory leaks.
- [ ] DB handles concurrent access without lock errors.
- [ ] ≥80% code coverage on core modules.

## Done When
Full test suite passes including 60-minute soak test with coverage report.
