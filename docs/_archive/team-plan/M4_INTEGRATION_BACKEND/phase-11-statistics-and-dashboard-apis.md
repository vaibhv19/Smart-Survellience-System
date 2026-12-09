# Phase 11: Statistics and Dashboard APIs

**Track:** M4 — Integration / Backend (Vaibhav)
**Depends on:** Phase 04 (API layer), Phase 03 (DB)

---

## Purpose
Implement high-speed SQL aggregation endpoints for the M3 dashboard KPI cards and analytics charts.

## Tasks
- [ ] 11.1: `GET /api/v1/statistics/overview` — total, pending, confirmed, dismissed counts + rule breakdown.
- [ ] 11.2: Camera-level incident counts.
- [ ] 11.3: Severity distribution aggregation.
- [ ] 11.4: Optional: hourly/daily trend data.
- [ ] 11.5: Ensure sub-50ms response time with proper indexes.

## Acceptance Criteria
- [ ] Overview endpoint returns correct aggregated counts.
- [ ] Response time <50ms on typical dataset sizes.
- [ ] Breakdowns match manual SQL verification.

## Done When
Statistics endpoints serve accurate KPIs with sub-50ms response times.
