# Phase 13: Error, Loading, and Empty States

**Track:** M3 — Frontend / Dashboard
**Depends on:** Phase 12 (live API integration)

---

## Purpose

Implement robust error boundaries, loading skeletons, empty state placeholders, and WebSocket auto-reconnection.

---

## Tasks

- [ ] 13.1: React Error Boundary component wrapping all routes.
- [ ] 13.2: Loading skeleton components for tables, cards, and media.
- [ ] 13.3: Empty state illustrations for zero-result views.
- [ ] 13.4: Network error toast with retry button.
- [ ] 13.5: WebSocket auto-reconnect with exponential backoff.
- [ ] 13.6: On reconnect, call `GET /api/v1/violations?review_status=PENDING_REVIEW` to reconcile missed alerts.

---

## Acceptance Criteria

- [ ] API errors show user-friendly error messages, not stack traces.
- [ ] Loading states render skeletons before data arrives.
- [ ] WebSocket reconnects automatically after disconnect.
- [ ] Missed alerts are reconciled on reconnect.

---

## Done When

All error, loading, and empty states handle gracefully without crashes.
