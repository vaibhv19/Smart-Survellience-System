# M3 — Frontend / Dashboard Engineer: Responsibility & Scope Specification

**Project Title:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Document ID:** `M3_FRONTEND.md`  
**Status:** Authoritative Work Specification  
**Version:** 1.0.0  
**Designated Role:** Module 3 Engineer (Frontend / Dashboard)  
**Parent Context References:** [Project Context (`PROJECT_CONTEXT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/PROJECT_CONTEXT.md), [Product Requirements Document (`PRD.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/01_PROJECT_PLANNING/PRD.md), [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md), [Frontend Specification (`FRONTEND_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/FRONTEND_SPEC.md), [Team Responsibilities (`TEAM_RESPONSIBILITY.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/03_WORK_SPLIT/TEAM_RESPONSIBILITY.md)  

---

## 1. Role Objective

The primary objective of the **Frontend / Dashboard Engineer (M3)** is to design, build, and deliver a modern, responsive administrative web dashboard application. M3 provides the user-facing interface for institutional campus security and proctorial staff, enabling real-time situational monitoring, synchronized multi-media evidence inspection, interactive zone drawing, and auditable human-in-the-loop review.

---

## 2. Primary Ownership

M3 holds complete, end-to-end technical ownership over:
- Client-side application architecture (React 18+ Single-Page Application bootstrapped via Vite).
- The implementation of all 8 core views: Login, Main Dashboard, Live Monitoring, Violation History, Evidence Viewer, Analytics, Rule Configuration, and Camera Management.
- Real-time WebSocket event ingestion, dynamic alert badge increments, and toast notification feeds.
- The interactive Evidence Viewer pairing annotated static keyframes with a custom HTML5 video player (supporting seeking, scrubbing, and frame-stepping).
- The interactive HTML5 Canvas / SVG polygon and tripwire zone drawing tool.
- The administrative review triage action workflow (`CONFIRMED`, `DISMISSED`, `UNDER_INVESTIGATION`).
- Client-side error boundaries, loading skeletons, and empty state representations.

---

## 3. Core Technical Responsibilities & Views

### 3.1 View Implementations (8 Core Views)

```
┌────────────────────────────────────────────────────────────────────────┐
│                   M3 Web Dashboard Architecture                        │
├───────────────────┬───────────────────┬────────────────────────────────┤
│ 1. /login         │ 4. /incidents     │ 7. /rules (Canvas Zone Editor) │
│ 2. /dashboard     │ 5. /incidents/:id │ 8. /cameras                    │
│ 3. /live          │ 6. /analytics     │                                │
└───────────────────┴───────────────────┴────────────────────────────────┘
```

1. **Login View (`/login`):** Form handling, input validation, JWT token storage in `localStorage` / session cookies, and redirect routing.
2. **Main Dashboard (`/dashboard`):** High-level summary cards (Total Incidents, Pending Reviews, Active Cameras) and a live-updating alert card column powered by WebSocket events.
3. **Live Monitoring (`/live`):** Responsive grid layout displaying camera streams with toggleable overlays (bounding boxes, active polygon outlines, tripwires).
4. **Violation Incident History (`/incidents`):** Searchable, filterable, and paginated table with filters for Rule Type, Status, Camera ID, and Date range.
5. **Evidence Inspection Workspace (`/incidents/:id`):** 
   - Side-by-side synchronized view displaying the high-resolution keyframe and embedded HTML5 video player.
   - Video player features: play/pause, scrubbing timeline seek bar, playback time display, and $\pm 1$ frame-stepping buttons.
   - Dynamic buffer banner: Displays *"Video clip is currently transcoding..."* when `clip_status === "PENDING"`, automatically mounting the video player when WebSocket signals `CLIP_READY`.
   - Incident Telemetry Panel: Displays Rule Category, Camera Location, Confidence Score, Primary Track ID, and Dwell Time.
6. **Analytics & Trends (`/analytics`):** Visual data charts (incident breakdown by rule type, false alarm ratio doughnut, hourly incident distribution).
7. **Rule Configuration & Canvas Zone Editor (`/rules`):**
   - Fetches frozen camera background snapshot from `GET /api/v1/cameras/{id}/snapshot`.
   - Interactive HTML5 Canvas allowing administrators to click and drag polygon vertices directly over the camera image.
   - Automatically normalizes visual pixel coordinates to `[0.0, 1.0]` and dispatches them to `POST /api/v1/rules/zones`.
8. **Camera Management (`/cameras`):** Overview of configured camera sources, resolution, native FPS, and connection health status.

### 3.2 Human-in-the-Loop Triage Workflow
- Implements the action bar allowing administrators to review evidence and submit decisions:
  - `Confirm Violation` button (updates status to `CONFIRMED`).
  - `Dismiss as False Alarm` button (updates status to `DISMISSED`).
  - `Review Notes` textarea (mandatory audit justification).
- Enforces optimistic UI updates with error rollback if the backend network request fails.

---

## 4. Inputs & Outputs

```
┌─────────────────────────────────────────────────────────────┐
│                       INPUTS TO M3                          │
├─────────────────────────────────────────────────────────────┤
│ 1. REST API JSON responses from M4 (/violations, /cameras)   │
│ 2. WebSocket alert push stream from M4 (/ws/alerts)         │
│ 3. Static media artifacts (JPEG keyframes, H.264 clips)     │
│ 4. Camera reference snapshot frames for zone editor         │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
               [ Module 3: Frontend Dashboard ]
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                      OUTPUTS FROM M3                        │
├─────────────────────────────────────────────────────────────┤
│ 1. Rendered responsive DOM and interactive browser UI       │
│ 2. Admin review triage dispatches (PATCH /violations/review)│
│ 3. Zone polygon definitions (POST /rules/zones)             │
│ 4. User authentication requests (POST /auth/login)          │
└─────────────────────────────────────────────────────────────┘
```

---

## 5. Module Boundaries & Non-Responsibilities

### 5.1 Decoupling from AI Internals & Non-Punitive Language
> [!IMPORTANT]
> **API-Contract Bound (No Direct AI Coupling):** M3 does **not** access Python files, OpenCV matrices, or PyTorch models. M3 is completely decoupled and communicates strictly via HTTP REST and WebSocket JSON APIs.
>
> **Ethical UI Framing:** All UI labels must strictly display **"Potential Rule Violation"** or **"Flagged Incident for Review"**. The UI must **never** use language such as *"Guilty Student"*, *"Confirmed Offender"*, or *"Autonomous Disciplinary Penalty"*. Conclusive judgment is strictly established by the human administrator through the review action buttons.

### 5.2 Explicit Non-Responsibilities
- M3 does **NOT** train or execute deep learning models (owned by M1).
- M3 does **NOT** execute multi-object tracking or spatial/temporal rule algorithms (owned by M2).
- M3 does **NOT** design database tables, write SQL migrations, or manage database connections (owned by M4).
- M3 does **NOT** implement backend business logic, JWT issuance, or video transcoding (owned by M4).

---

## 6. Technologies & Tools

- **Framework & Runtime:** React 18+, Vite, JavaScript / TypeScript.
- **Styling & Icons:** TailwindCSS / Vanilla CSS, Lucide React icons.
- **Networking & State:** Axios (HTTP client), Native WebSocket API, React Context / Zustand.
- **Media & Canvas:** HTML5 `<video>` element with Media Source Extensions, HTML5 `<canvas>` API for polygon drawing.

---

## 7. Interfaces With Other Team Members

### 7.1 Interface with M4 (Integration / Backend / System Engineer — Vaibhav)
- **Primary Contract:** **Contract 7 (Backend API $\leftrightarrow$ Frontend Contract)** from [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md) and [Backend API Specification (`BACKEND_API_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md).
- **Consumes:**
  - `GET /api/v1/violations` (paginated list with filters)
  - `GET /api/v1/violations/{id}` (single incident details)
  - `GET /api/v1/evidence/keyframes/{filename}` (image streaming)
  - `GET /api/v1/evidence/clips/{filename}` (HTTP 206 byte-range video streaming)
  - `GET /api/v1/cameras/{id}/snapshot` (JPEG frame for canvas zone editor)
  - `ws://<host>:<port>/ws/alerts` (WebSocket live broadcast)
- **Produces:**
  - `PATCH /api/v1/violations/{id}/review` (triage decisions)
  - `POST /api/v1/rules/zones` (normalized polygon coordinates)
- **Mock Support:** M3 can develop all pages and review workflows immediately using a lightweight mock REST server or mock JSON fixtures without waiting for backend completion.

---

## 8. Testing & Validation Responsibility

- **Component Testing:** Verify that alert cards, telemetry tables, and review modals render correctly across empty, loading, and error states.
- **WebSocket Resilience:** Test client auto-reconnection behavior by disconnecting and reconnecting the WebSocket server.
- **Video Player Scrubbing Verification:** Verify that the HTML5 video player scrubs smoothly without freezing on Chrome, Firefox, and Edge.
- **Coordinate Transformation Tests:** Assert that vertices drawn on the canvas are accurately translated to normalized coordinates `[0.0, 1.0]` regardless of canvas display dimensions.

---

## 9. Documentation Responsibility

M3 is solely responsible for authoring and maintaining:
- [Frontend Specification (`FRONTEND_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/FRONTEND_SPEC.md).
- User interface wireframes, component hierarchy diagrams, and user journey flowcharts for the academic report.
- Frontend setup, local development, and build instructions (`npm install`, `npm run dev`).

---

## 10. Success Criteria (Definition of Done for M3)

The M3 module is considered successful when:
1. The web application runs locally on standard web browsers with zero build or console errors.
2. Real-time alerts trigger animated UI updates and badge counter increments via WebSockets within $\le 1.0\text{ second}$ of backend dispatch.
3. The Evidence Viewer plays H.264 video clips with functional scrubbing and frame-stepping controls.
4. An administrator can submit a review action (`Confirm` or `Dismiss`), and the UI updates the incident status and audit history persistently.
5. The interactive canvas allows drawing and saving normalized polygon coordinates directly onto camera snapshots.

---

## 11. Risks & Failure Modes

| Potential Failure Mode | Root Cause | Mitigation Strategy |
|---|---|---|
| **Video Scrubbing Freezes** | Video player stalls during seek operations due to missing byte-range headers. | Ensure backend serves video with HTTP 206 Partial Content; provide keyframe fallback viewer if video playback fails. |
| **Zone Coordinate Misalignment** | Canvas pixel coordinates not normalized correctly across different monitor DPIs. | Strict mathematical normalization: $x_{\text{norm}} = x_{\text{canvas}} / \text{width}_{\text{canvas}}$, verifying bounds before API dispatch. |
| **WebSocket Missed Alerts on Drop** | Network disconnect causes missed alerts while client is offline. | On WebSocket reconnect, client automatically invokes `GET /api/v1/violations?status=PENDING_REVIEW` to reconcile state. |
