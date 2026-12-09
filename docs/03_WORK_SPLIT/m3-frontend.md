# M3 — Frontend / Dashboard Engineer: Scope

> [!NOTE]
> Solo demo build, see [DEMO_SCOPE.md](../DEMO_SCOPE.md). Sections below describe the full-scope design; deferred items are marked [DEFERRED].

**Role:** Module 3 Engineer (Frontend / Dashboard)
**Parent:** [module-interface-contract.md](../02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md), [frontend-spec.md](../02_TECHNICAL_SPECIFICATIONS/frontend-spec.md), [team-responsibility.md](team-responsibility.md)

---

## 1. Objective

Design and deliver a modern, responsive admin web dashboard for campus security staff — enabling real-time monitoring, multi-media evidence review, interactive zone drawing, and auditable human-in-the-loop triage.

---

## 2. Ownership

M3 owns end-to-end:
- Client-side architecture (React 18+ SPA via Vite + TypeScript + TailwindCSS).
- **Demo views (4):** Login, Dashboard / Live Alert Feed, Incident History (with filters), Evidence Viewer + Human Review workflow.
- **Deferred views `[DEFERRED]`:** Live Monitoring grid, Analytics, Rule Configuration canvas editor, Camera Management UI (zones configured via `config/rules.yaml`).
- Real-time WebSocket alert ingestion, badge counters, and toast notifications.
- Evidence Viewer with keyframe + custom HTML5 video player (seeking, scrubbing, frame-stepping).
- Interactive Canvas/SVG polygon zone drawing tool.
- Admin review triage workflow (CONFIRMED, DISMISSED, UNDER_INVESTIGATION).
- Error boundaries, loading skeletons, and empty state representations.

---

## 3. Core Views

```
┌────────────────────────────────────────────────────────────────────────┐
│                   M3 Web Dashboard Architecture                        │
├───────────────────┬───────────────────┬────────────────────────────────┤
│ 1. /login         │ 4. /incidents     │ 7. /rules (Canvas Zone Editor) │
│ 2. /dashboard     │ 5. /incidents/:id │ 8. /cameras                    │
│ 3. /live          │ 6. /analytics     │                                │
└───────────────────┴───────────────────┴────────────────────────────────┘
```

1. **Login (`/login`):** Form handling, JWT storage, redirect routing.
2. **Dashboard (`/dashboard`):** KPI cards (Total, Pending, Active Cameras) + live alert feed via WebSocket.
3. **Live Monitoring (`/live`):** `[DEFERRED]` Camera grid with toggleable overlays (boxes, zones, tripwires).
4. **Incident History (`/incidents`):** Searchable, filterable, paginated table (Rule Type, Status, Camera, Severity).
5. **Evidence Viewer (`/incidents/:id`):**
   - Side-by-side / tabbed keyframe + HTML5 video player with scrubbing and ±1 frame stepping.
   - Dynamic buffer banner when `clip_status === "PENDING"`, auto-mounts player on `CLIP_READY`.
   - Telemetry panel: Rule, Camera, Confidence, Track ID, Dwell Time.
6. **Analytics (`/analytics`):** `[DEFERRED]` Charts — incident breakdown, false alarm ratio, hourly distribution.
7. **Rule Config (`/rules`):** `[DEFERRED]` Canvas polygon editor over camera snapshot (demo uses `config/rules.yaml`).
8. **Camera Management (`/cameras`):** `[DEFERRED]` Source overview, resolution, FPS, health status.

### Triage Workflow
- `Confirm Violation` / `Dismiss as False Alarm` buttons + mandatory review notes textarea.
- Optimistic UI updates with error rollback on network failure.

---

## 4. Inputs & Outputs

```
┌─────────────────────────────────────────────────────────────┐
│                       INPUTS TO M3                          │
├─────────────────────────────────────────────────────────────┤
│ 1. REST API JSON responses from M4                          │
│ 2. WebSocket alert stream from M4 (/ws/alerts)              │
│ 3. Static media (JPEG keyframes, H.264 clips)               │
│ 4. Camera reference snapshots for zone editor               │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
               [ Module 3: Frontend Dashboard ]
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                      OUTPUTS FROM M3                        │
├─────────────────────────────────────────────────────────────┤
│ 1. Rendered interactive browser UI                          │
│ 2. Admin review dispatches (PATCH /violations/review)       │
│ 3. Zone polygon definitions (POST /rules/zones)             │
│ 4. Authentication requests (POST /auth/login)               │
└─────────────────────────────────────────────────────────────┘
```

---

## 5. Boundaries

### API-Only + Non-Punitive Language
> [!IMPORTANT]
> M3 does **not** access Python files, OpenCV, or PyTorch. It communicates strictly via HTTP REST and WebSocket JSON APIs.
>
> All UI labels must display **"Potential Rule Violation"** or **"Flagged Incident for Review"**. Never use "Guilty Student", "Offender", or "Autonomous Penalty."

### Does NOT Own
- Deep learning models (M1)
- Tracking or rule algorithms (M2)
- Database, SQL, ORM (M4)
- Backend business logic, JWT issuance, video transcoding (M4)

---

## 6. Technologies

- **Framework:** React 18+, Vite, JavaScript/TypeScript
- **Styling:** TailwindCSS / Vanilla CSS, Lucide React icons
- **Networking:** Axios (HTTP), Native WebSocket API, React Context / Zustand
- **Media:** HTML5 `<video>` with Media Source Extensions, HTML5 `<canvas>` for polygon drawing

---

## 7. Interface with M4 (Backend — Vaibhav)

- **Contract 7** from [module-interface-contract.md](../02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md).
- **Consumes:** `GET /violations`, `GET /violations/{id}`, `GET /evidence/*`, `GET /cameras/{id}/snapshot`, `ws://*/ws/alerts`.
- **Produces:** `PATCH /violations/{id}/review`, `POST /rules/zones`.
- **Mock:** Can develop all pages using lightweight mock REST server / JSON fixtures.

---

## 8. Testing

- **Components:** Alert cards, tables, review modals render correctly across empty/loading/error states.
- **WebSocket Resilience:** Auto-reconnection after server disconnect.
- **Video Player:** Smooth scrubbing on Chrome, Firefox, and Edge.
- **Coordinate Transformation:** Canvas vertices accurately normalized to [0.0, 1.0] regardless of display dimensions.

---

## 9. Documentation Ownership

M3 authors and maintains:
- [frontend-spec.md](../02_TECHNICAL_SPECIFICATIONS/frontend-spec.md)
- UI wireframes, component hierarchy, user journey flowcharts for the project report.
- Frontend setup instructions (`npm install`, `npm run dev`).

---

## 10. Success Criteria

1. Web app (4 demo views) runs locally with zero build/console errors.
2. Real-time alerts render via WebSocket within `<= 3.0s` of trigger.
3. Evidence Viewer plays `8s` H.264 clips cleanly in browser with functional scrubbing.
4. Admin user can submit review actions (`CONFIRMED`, `DISMISSED`, `UNDER_INVESTIGATION`) that persist to DB and audit history.
5. Interactive Canvas zone editor `[DEFERRED]` (demo reads zones from `config/rules.yaml`).

---

## 11. Risks

| Risk | Cause | Mitigation |
|---|---|---|
| Video scrubbing freezes | Missing byte-range headers | Ensure M4 serves HTTP 206; provide keyframe fallback |
| Zone coordinate misalignment | DPI differences across monitors | Strict normalization: $x_{\text{norm}} = x_{\text{canvas}} / \text{width}_{\text{canvas}}$; verify bounds before dispatch |
| Missed alerts on WebSocket drop | Network disconnect while offline | On reconnect, call `GET /violations?status=PENDING_REVIEW` to reconcile state |
