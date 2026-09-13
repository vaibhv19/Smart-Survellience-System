# Phase 15: Frontend Testing and Regression

**Track:** M3 — Frontend / Dashboard
**Depends on:** Phases 01–14

---

## Purpose

Build comprehensive test coverage: component unit tests (Vitest) and end-to-end review flow tests (Playwright).

---

## Tasks

- [ ] 15.1: Configure Vitest with React Testing Library.
- [ ] 15.2: Unit tests for core components: AlertCard, ViolationTable, ReviewModal.
- [ ] 15.3: Test rendering across empty/loading/error states.
- [ ] 15.4: Configure Playwright for E2E browser tests.
- [ ] 15.5: E2E test: login → dashboard → open incident → review → verify status change.
- [ ] 15.6: WebSocket resilience test (simulated disconnect/reconnect).
- [ ] 15.7: Video player scrubbing test across Chrome, Firefox, Edge.

---

## Acceptance Criteria

- [ ] ≥80% component test coverage on core views.
- [ ] E2E review workflow completes without errors.
- [ ] Video scrubbing works across target browsers.
- [ ] All tests run in CI pipeline (<120s).

---

## Done When

Full test suite passes with documented coverage report.
