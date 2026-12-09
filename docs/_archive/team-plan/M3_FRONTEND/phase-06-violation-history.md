# Phase 06: Violation History

**Track:** M3 — Frontend / Dashboard
**Depends on:** Phase 02, Phase 03
**Unblocks:** Phase 07 (evidence viewer)

---

## Purpose

Build the searchable, filterable, paginated violation history table.

---

## Tasks

- [ ] 6.1: Paginated table component with columns: ID, Camera, Rule Type, Severity, Status, Timestamp.
- [ ] 6.2: Filter controls: camera, rule type, review status, severity, date range.
- [ ] 6.3: Fetch from `GET /api/v1/violations` with query params.
- [ ] 6.4: Sortable columns (by date, severity).
- [ ] 6.5: Row click navigates to `/incidents/:id`.
- [ ] 6.6: Empty state for zero results.

---

## Acceptance Criteria

- [ ] Table renders paginated results with correct filtering.
- [ ] Filters combine correctly (e.g., camera + status + date).
- [ ] Row navigation opens violation details.
- [ ] Empty state displays helpful message.

---

## Done When

Violation history table works with pagination, filtering, and navigation.
