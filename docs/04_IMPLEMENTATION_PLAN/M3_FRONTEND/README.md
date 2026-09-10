# M3 — Frontend / Dashboard Engineer: Implementation Plan

**Subsystem:** Module 3 (Frontend / Dashboard Web Application)  
**Assigned Engineer:** M3 (Frontend / Dashboard Engineer)  
**Parent Specifications:** [Frontend Specification (`FRONTEND_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/FRONTEND_SPEC.md), [Backend API Specification (`BACKEND_API_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md), [Evidence & Alerting Specification (`EVIDENCE_ALERTING_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/EVIDENCE_ALERTING_SPEC.md)  
**Work Scope Definition:** [M3 — Frontend (`M3_FRONTEND.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/03_WORK_SPLIT/M3_FRONTEND.md)  
**Master Timeline Reference:** [Master Timeline (`00_MASTER_TIMELINE.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/00_MASTER_TIMELINE.md)

---

## 1. Track Overview & Architecture

The **Module 3 (Frontend / Dashboard)** implementation track defines the complete engineering roadmap for building the user-facing surveillance web application. M3 provides campus proctors and institutional security administrators with a responsive, high-performance, and ethically designed control-room interface.

### 1.1 Technical Stack & Core Principles
- **Core Technologies:** React 18+ (Single-Page Application), TypeScript (strict type checking), Vite (lightning-fast HMR and optimized build), TailwindCSS (utility-driven styling and responsive design tokens), and Lucide React (accessible vector iconography).
- **Decoupled Development via Typed Mocks:** A built-in typed mock API layer (`mockApi.ts`) mirrors all 13 REST and WebSocket contracts from `BACKEND_API_SPEC.md`, allowing M3 to develop, test, and polish all 8 views independently while M4 builds backend services.
- **Cardinal UI Principle — Non-Punitive Ethical Design:** All detections are explicitly framed as *"Potential Violations / Requires Review"*, never as automated convictions. The interface positions authorized human proctors as the sole arbiters of rule violation determinations.

---

## 2. Phase-by-Phase Roadmap Index

| Phase | Document | Primary Deliverables | Stage | Target Days |
|:---:|---|---|:---:|:---:|
| **01** | [Phase 01 — Frontend Setup and Reproducibility](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M3_FRONTEND/PHASE_01_FRONTEND_SETUP_AND_REPRODUCIBILITY.md) | Vite + React + TS workspace, directory architecture, `.env.example`, typed mock API service | Stage 1 | Days 1–3 |
| **02** | [Phase 02 — UI Structure and Design System](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M3_FRONTEND/PHASE_02_UI_STRUCTURE_AND_DESIGN_SYSTEM.md) | AppShell layout, collapsible sidebar, header HUD, reusable component design system, non-punitive badges | Stage 1 | Days 4–6 |
| **03** | [Phase 03 — Authentication and Role-Aware UI](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M3_FRONTEND/PHASE_03_AUTHENTICATION_AND_ROLE_AWARE_UI.md) | Proctor login page (`/login`), JWT handling, `AuthContext`, `ProtectedRoute`, role gating (`ADMIN` vs. `OPERATOR`) | Stage 2 | Days 7–9 |
| **04** | [Phase 04 — Main Dashboard](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M3_FRONTEND/PHASE_04_MAIN_DASHBOARD.md) | Executive dashboard (`/dashboard`), operational KPI cards, real-time animated alert feed, recent incidents table | Stage 2 & 3 | Days 10–13 |
| **05** | [Phase 05 — Live Monitoring](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M3_FRONTEND/PHASE_05_LIVE_MONITORING.md) | Multi-camera live grid (`/live`), camera cards, detection overlay toggles (bounding boxes, polygon zones) | Stage 3 & 4 | Days 14–17 |
| **06** | [Phase 06 — Violation History](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M3_FRONTEND/PHASE_06_VIOLATION_HISTORY.md) | Searchable incident log (`/incidents`), multi-criteria filter bar, paginated table, deep-linked URL filters | Stage 4 | Days 18–21 |
| **07** | [Phase 07 — Violation Details and Evidence Viewer](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M3_FRONTEND/PHASE_07_VIOLATION_DETAILS_AND_EVIDENCE_VIEWER.md) | Evidence workspace (`/incidents/:id`), dual-media viewer (annotated JPEG + HTML5 video player with $\pm 1$ frame scrubbing), telemetry HUD | Stage 5 | Days 22–25 |
| **08** | [Phase 08 — Human Review Workflow](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M3_FRONTEND/PHASE_08_HUMAN_REVIEW_WORKFLOW.md) | Review triage bar (`CONFIRMED`, `DISMISSED`, `UNDER_INVESTIGATION`), mandatory review notes modal, optimistic updates, audit log | Stage 5 | Days 26–28 |
| **09** | [Phase 09 — Analytics and Statistics](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M3_FRONTEND/PHASE_09_ANALYTICS_AND_STATISTICS.md) | Safety trend reports (`/analytics`), visual charts (rule breakdown, false alarm ratio, camera hotspots, hourly curve) | Stage 6 | Days 29–32 |
| **10** | [Phase 10 — Rule Configuration UI](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M3_FRONTEND/PHASE_10_RULE_CONFIGURATION_UI.md) | Zone editor (`/rules`), interactive HTML5 canvas overlay, coordinate normalization $[0.0, 1.0]$, rule parameter tuning | Stage 6 | Days 33–36 |
| **11** | [Phase 11 — Camera Management UI](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M3_FRONTEND/PHASE_11_CAMERA_MANAGEMENT_UI.md) | Camera inventory (`/cameras`), stream telemetry (FPS, resolution, status), reference snapshot previews, credential masking | Stage 7 | Days 37–40 |
| **12** | [Phase 12 — Backend API Integration](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M3_FRONTEND/PHASE_12_BACKEND_API_INTEGRATION.md) | Production Axios client, JWT interceptors, resilient WebSocket client (heartbeat & exponential backoff), mock/live toggle | Stage 7 & 8 | Days 41–44 |
| **13** | [Phase 13 — Frontend Error, Loading, and Empty States](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M3_FRONTEND/PHASE_13_FRONTEND_ERROR_LOADING_AND_EMPTY_STATES.md) | React Error Boundaries, layout-matched skeleton shimmers, contextual empty states, offline detection banner | Stage 8 | Days 45–47 |
| **14** | [Phase 14 — Responsive, Accessibility, and Usability](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M3_FRONTEND/PHASE_14_RESPONSIVE_ACCESSIBILITY_AND_USABILITY.md) | Control-room desktop ($1920	imes 1080$, $1366	imes 768$) and tablet ($1024	imes 768$) layouts, WCAG AA contrast, keyboard shortcuts | Stage 8 | Days 48–50 |
| **15** | [Phase 15 — Frontend Testing and Regression](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M3_FRONTEND/PHASE_15_FRONTEND_TESTING_AND_REGRESSION.md) | Vitest & React Testing Library test suites, coordinate math tests, role guard tests, 15-scenario regression protocol | Stage 9 | Days 51–54 |
| **16** | [Phase 16 — M3 Final Handoff](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/M3_FRONTEND/PHASE_16_M3_FINAL_HANDOFF.md) | Production static build (`dist/`), final M3 $
ightarrow$ M4 handshake checklist, README guide, evaluation demonstration script | Stage 10 | Days 55–56 |

---

## 3. Major Cross-Member Dependencies & Boundaries

```
┌─────────────────────────────────────────────────────────────┐
│                 Module 1 & Module 2 Pipeline                 │
│    (YOLO Detection + ByteTrack + Behavioral Rule Engine)    │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                 Module 4: Backend & Database                 │
│  FastAPI REST Endpoints + WebSockets + Static Media Hosting │
└──────────────────────────────┬──────────────────────────────┘
                               │
               API CONTRACTS (BACKEND_API_SPEC.md)
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                 Module 3: Frontend Dashboard                 │
│        React 18 SPA + Vite + TailwindCSS + Video Player     │
└─────────────────────────────────────────────────────────────┘
```

### 3.1 Strict Non-Responsibilities (What M3 Does Not Own)
- **NO AI Training or Inference:** M3 never runs YOLO, executes model weights, or calculates bounding boxes.
- **NO Object Tracking:** M3 never computes Kalman filters or ByteTrack associations.
- **NO Rule Logic Execution:** M3 never calculates polygon ray-casting or dwell-time timers; it strictly captures coordinates and sends them to M4.
- **No Direct Database Access:** M3 communicates exclusively through HTTP JSON and WebSockets.
- **NO Video Clipping or Transcoding:** M3 never invokes FFmpeg; it renders static media served with HTTP 206 Partial Content byte ranges.

---

## 4. Master Timeline Synchronization Checkpoints

- **Checkpoint 1 (Day 6):** Phase 01 & 02 complete $
ightarrow$ UI Shell & Design System operational.
- **Checkpoint 2 (Day 13):** Phase 03 & 04 complete $
ightarrow$ Proctor authentication and executive dashboard functional in mock mode.
- **Checkpoint 3 (Day 28):** Phase 06, 07 & 08 complete $
ightarrow$ **Vertical Slice 1 Complete** (Searchable incident history, video scrubbing, and human-in-the-loop review workflow verified).
- **Checkpoint 4 (Day 36):** Phase 09 & 10 complete $
ightarrow$ Canvas polygon zone editor and institutional analytics functional.
- **Checkpoint 5 (Day 44):** Phase 12 complete $
ightarrow$ Full M3 $\leftrightarrow$ M4 integration over live FastAPI REST and WebSocket channels.
- **Checkpoint 6 (Day 56):** Phase 15 & 16 complete $
ightarrow$ 100% test pass rate, verified production build, and final evaluation handoff.

---

## 5. Verification Command Summary

```bash
# Install dependencies
npm install

# Run development server with mock API
npm run dev

# Run TypeScript strict type-check
npx tsc --noEmit

# Run automated unit and component tests
npm test

# Generate code coverage report
npm run test:coverage

# Build optimized production bundle
npm run build

# Preview production build locally
npm run preview
```
