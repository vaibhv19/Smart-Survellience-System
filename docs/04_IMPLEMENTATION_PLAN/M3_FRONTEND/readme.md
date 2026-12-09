# M3 — Frontend / Dashboard Implementation Track

## Track Lead
**M3 (Frontend / Dashboard Engineer)**

## Mission & Boundaries
M3 owns the entire client-side experience: React 18+ SPA, design system, real-time alert rendering, evidence viewer with video scrubbing, interactive zone drawing, and human review triage workflow.

M3 does **not** own ML models, tracking algorithms, database schemas, backend business logic, or JWT issuance. M3 communicates strictly via HTTP REST and WebSocket APIs provided by M4.

## Phase Index

| # | Phase | Focus | Status |
|---|---|---|---|
| 01 | [Setup & Reproducibility](./phase-01-frontend-setup-and-reproducibility.md) | React 18, Vite, TailwindCSS, mock API harness | Planned |
| 02 | [UI Structure & Design System](./phase-02-ui-structure-and-design-system.md) | AppShell, dark mode, sidebar, design tokens | Planned |
| 03 | [Authentication & Role-Aware UI](./phase-03-authentication-and-role-aware-ui.md) | Login, JWT, AuthContext, RBAC visibility | Planned |
| 04 | [Main Dashboard](./phase-04-main-dashboard.md) | KPI cards, alert feed, toast notifications | Planned |
| 05 | [Live Monitoring](./phase-05-live-monitoring.md) | Camera grid, snapshot refresh, offline states | Planned |
| 06 | [Violation History](./phase-06-violation-history.md) | Paginated table, multi-filter controls | Planned |
| 07 | [Evidence Viewer](./phase-07-violation-details-and-evidence-viewer.md) | Keyframe + video player, scrubbing, frame-step | Planned |
| 08 | [Human Review Workflow](./phase-08-human-review-workflow.md) | Confirm/Dismiss, notes, audit log | Planned |
| 09 | [Analytics & Statistics](./phase-09-analytics-and-statistics.md) | Charts, rule breakdown, false alarm ratios | Planned |
| 10 | [Rule Configuration UI](./phase-10-rule-configuration-ui.md) | Canvas zone editor, polygon drawing, normalization | Planned |
| 11 | [Camera Management](./phase-11-camera-management-ui.md) | Camera registration, source management | Planned |
| 12 | [Backend API Integration](./phase-12-backend-api-integration.md) | Switch from mocks to live M4 backend | Planned |
| 13 | [Error/Loading/Empty States](./phase-13-frontend-error-loading-and-empty-states.md) | Error boundaries, skeletons, WS reconnect | Planned |
| 14 | [Responsive & Accessibility](./phase-14-responsive-accessibility-and-usability.md) | WCAG 2.1 AA, keyboard nav, responsive viewports | Planned |
| 15 | [Testing & Regression](./phase-15-frontend-testing-and-regression.md) | Vitest components, Playwright E2E | Planned |
| 16 | [M3 Final Handoff](./phase-16-m3-final-handoff.md) | Production build, asset compression, docs | Planned |

---

## Key Integration Points

### From M4 (Backend)
- REST APIs: `/api/v1/violations`, `/api/v1/cameras`, `/api/v1/statistics/overview`, `/api/v1/evidence/*`
- WebSocket: `/ws/alerts` (`NEW_INCIDENT`, `CLIP_READY`)
- Media: JPEG keyframes + H.264 clips with HTTP 206 byte-range

### To M4 (Backend)
- Review: `PATCH /api/v1/violations/{id}/review`
- Zones: `POST /api/v1/rules/zones` (normalized coords)
- Auth: `POST /api/v1/auth/login`

### Mock Development
All views can be developed using `mockApi.ts` typed mock server from Day 1.

---

## Synchronization
See [Master Timeline](../00-master-timeline.md) for global checkpoints and cross-track dependencies.
