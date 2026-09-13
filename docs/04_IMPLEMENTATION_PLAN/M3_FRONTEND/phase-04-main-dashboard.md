# Phase 04: Main Dashboard

**Track:** M3 — Frontend / Dashboard
**Depends on:** Phase 02 (design system), Phase 03 (auth)
**Unblocks:** Milestone 1 (alert display)

---

## Purpose

Build the executive dashboard view with KPI summary cards, a live alert feed via WebSocket, and toast notifications for incoming incidents.

---

## Tasks

- [ ] 4.1: Implement KPI cards: Total Violations, Pending Review, Confirmed, Active Cameras.
- [ ] 4.2: Fetch data from `GET /api/v1/statistics/overview`.
- [ ] 4.3: Implement WebSocket connection to `/ws/alerts`.
- [ ] 4.4: Render `NEW_INCIDENT` alerts as animated feed items.
- [ ] 4.5: Show toast notifications for incoming alerts.
- [ ] 4.6: Quick-action links to violation details.

---

## Acceptance Criteria

- [ ] KPI cards display correct counts from API (or mock).
- [ ] WebSocket `NEW_INCIDENT` renders in feed without page refresh.
- [ ] Toast notification appears within 1s of alert dispatch.
- [ ] Clicking an alert navigates to `/incidents/:id`.

---

## Done When

Dashboard displays live KPIs and real-time WebSocket alerts with toast notifications.
