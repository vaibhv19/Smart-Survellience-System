# `frontend` Application

Implemented React 18 + Vite + TypeScript + TailwindCSS review console (**Milestone D4**), styled in a dark control-room theme with non-punitive `"Potential Rule Violation"` wording.

## Implemented Routes (Strictly 4 Views)
1. `/login` ([LoginPage.tsx](src/pages/LoginPage.tsx)): Username/password form against `POST /api/v1/auth/login`, storing JWT and redirecting into the console.
2. `/dashboard` ([DashboardPage.tsx](src/pages/DashboardPage.tsx)): KPI summary cards (`GET /api/v1/statistics/overview`), live `/ws/alerts` incident feed with exponential-backoff auto-reconnect (refetching `PENDING_REVIEW` on reconnect), and live toast alerts (`"Potential Violation Detected, Requires Review"`).
3. `/violations` ([ViolationsPage.tsx](src/pages/ViolationsPage.tsx)): Paginated incident queue with `rule_type`, `review_status`, and `camera_id` filters plus authenticated keyframe thumbnails.
4. `/violations/:id` ([ViolationDetailPage.tsx](src/pages/ViolationDetailPage.tsx)): Annotated keyframe + HTML5 `<video>` H.264 clip player (`"Clip processing"` banner while `clip_status === "PENDING"`, auto-switching on WebSocket `CLIP_READY`), telemetry panel, Confirm / Dismiss / Investigate buttons with required review notes, and immutable audit history list.

## Architecture & Key Modules
- [src/types.ts](src/types.ts): Shared TypeScript interfaces mirroring backend Pydantic/JSON schemas.
- [src/api/client.ts](src/api/client.ts): Single API client module reading `VITE_API_BASE_URL` (default `/api/v1`) and attaching `Authorization: Bearer <token>`, plus `buildMediaUrl()` appending `?token=<jwt>` so `<img>` and `<video>` keep native HTTP `206` byte-range scrubbing.
- [src/context/AuthContext.tsx](src/context/AuthContext.tsx) & [src/context/AlertsContext.tsx](src/context/AlertsContext.tsx): Auth state + WebSocket `/ws/alerts` manager.
- [src/components/StatusBadge.tsx](src/components/StatusBadge.tsx) & [src/utils/status.ts](src/utils/status.ts): Status tokens (`PENDING_REVIEW` = amber, `CONFIRMED` = red, `DISMISSED` = green, `UNDER_INVESTIGATION` = blue).
- [vite.config.ts](vite.config.ts): Dev server on `http://127.0.0.1:5173` proxying `/api` and `/ws` to `http://127.0.0.1:8000`.

## Commands & Tests
```bash
npm install
npm run dev      # Vite dev server on http://127.0.0.1:5173/
npm run build    # tsc -b && vite build
npm test         # Vitest: 2 files, 7 tests (StatusBadge + violation filter helpers)
```
