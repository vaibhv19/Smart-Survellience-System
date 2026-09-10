# Phase 13 — Frontend Error, Loading, and Empty States

**Document ID:** `M3-PHASE-13`  
**Track:** M3 — Frontend / Dashboard Engineer  
**Estimated Duration:** Days 45–47 (Stage 8 Master Timeline)  
**Deliverables:** Global React Error Boundaries, standardized loading skeletons, contextual empty state screens, network disconnection alerts, and partial page failure isolation.

---

## 1. Phase Objective
Harden the entire user experience across non-happy-path execution scenarios. This entails implementing global and route-level React Error Boundaries to prevent full-screen crashes, standardizing skeleton shimmer placeholders to eliminate layout shifts, designing contextual empty states with actionable instructions, and establishing clear visual feedback for network timeouts and partial service failures.

---

## 2. Why This Phase Exists
In a surveillance control room, software must never display a white blank screen or an unhandled JavaScript crash. If a single network query fails or a camera stream drops, the remaining views and feeds must remain fully operational. Phase 13 guarantees:
- Fault isolation: a failure in the live alert feed does not bring down the main dashboard or camera feeds.
- Professional error messaging: proctors receive helpful actionable instructions (*"Database query timed out. Click Retry."*) rather than cryptic raw JavaScript or Python stack traces.
- Seamless loading ergonomics: skeleton placeholders match exact UI dimensions, providing a smooth visual experience.

---

## 3. Prerequisites
- Completion of all primary view components (Phases 04–11) and API integration (Phase 12).
- UI error guidelines in [Frontend Specification (`FRONTEND_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/FRONTEND_SPEC.md) Section 3.

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** None.
- **M2 Dependency (Tracking & Rule Engine):** None.
- **M4 Dependency (Backend & Integration):** Standard error format `{ "error_code": string, "message": string }` from `BACKEND_API_SPEC.md`.

---

## 5. Inputs
- Standard backend error response:
  ```json
  {
    "error_code": "RESOURCE_NOT_FOUND",
    "message": "The requested violation incident could not be found.",
    "timestamp": "2026-09-10T14:30:00Z"
  }
  ```
- Network failure states: `ECONNABORTED`, `ERR_NETWORK`, `504 Gateway Timeout`.

---

## 6. Detailed Implementation Tasks

### 6.1 React Error Boundaries Construction
Create `src/components/common/ErrorBoundary.tsx`:
- Class component implementing `componentDidCatch(error, errorInfo)`.
- Fallback UI:
  - Stylized warning card with Lucide icon `AlertOctagon`.
  - Headline: *"Something went wrong in this module"*.
  - User-friendly message explaining the incident.
  - "Reload View" button to reset state and attempt re-render.
  - Diagnostic drawer (hidden by default, expandable for developers to inspect the error message).
- Route-Level Isolation: Each primary route in `App.tsx` is wrapped in its own `<ErrorBoundary>` so that a render exception in `/analytics` never crashes `/dashboard` or `/live`.

### 6.2 Unified Loading Skeletons
Create dedicated skeleton components in `src/components/common/skeletons/`:
- `CardSkeleton.tsx`: Pulsing block matching KPI card dimensions.
- `TableSkeleton.tsx`: Renders 5 to 10 rows with alternating shimmer widths.
- `MediaSkeleton.tsx`: $16:9$ dark container with pulsing play icon for video players.
- `CanvasSkeleton.tsx`: Pulsing viewport matching reference frame dimensions.
- All skeletons use Tailwind's `animate-pulse` with dark slate hues (`bg-slate-700/50`) to eliminate cumulative layout shifts (CLS).

### 6.3 Contextual Empty State Graphics
Create modular empty states in `src/components/common/EmptyState.tsx`:
- **Zero Incidents:** *"No potential rule violations recorded. The campus is peaceful."*
- **Filtered Out Incidents:** *"No incidents match the active filter criteria. Try expanding the date range or clearing rule filters."* (With "Reset Filters" CTA).
- **No Cameras Registered:** *"No surveillance cameras configured. Add cameras to begin live monitoring."*
- **No Audit History:** *"Awaiting initial review by an authorized administrator."*

### 6.4 Network Drop & Partial Failure Toasts
Create `src/components/common/NetworkBanner.tsx`:
- Detects browser `navigator.onLine` status changes:
  - When offline: Displays persistent red top banner: *"Network connection lost. Surveillance data may be delayed."*
  - When restored: Displays green toast: *"Network connection restored. Syncing live feeds..."*
- API Request Timeout Interceptor: Displays inline retry button next to failed widget without affecting other widgets on the screen.

---

## 7. Expected Technical Outputs
1. Tested `ErrorBoundary` wrapper deployed across all application views.
2. Complete library of layout-matched skeleton loading components.
3. Context-specific empty states with actionable reset buttons.
4. Resilient network offline/online detection banner.

---

## 8. Frontend Files, Components, and Modules Created/Modified
- `frontend/src/components/common/ErrorBoundary.tsx`
- `frontend/src/components/common/skeletons/CardSkeleton.tsx`
- `frontend/src/components/common/skeletons/TableSkeleton.tsx`
- `frontend/src/components/common/skeletons/MediaSkeleton.tsx`
- `frontend/src/components/common/EmptyState.tsx`
- `frontend/src/components/common/NetworkBanner.tsx`
- `frontend/src/App.tsx`

---

## 9. Data and API Requirements
- Consumes standard error responses from `api.ts`.
- Listens to browser `window.addEventListener('online')` and `'offline'`.

---

## 10. UI States and Visual Feedback
- **Network Offline:** Sticky red warning banner anchored to the top of the viewport.
- **Component Crash:** Contained error card with "Reload Component" button; rest of application remains operational.
- **Data Loading:** Shimmering skeletons with zero layout jump upon content render.
- **Zero Results:** Visually appealing illustration with clear action button.

---

## 11. Acceptance Criteria
- [ ] Deliberately throwing an error inside a child component renders the `ErrorBoundary` fallback without crashing the entire page.
- [ ] Navigating between pages displays smooth skeleton placeholders without visible layout shifts.
- [ ] When API returns an empty list `[]`, the view displays an informative contextual empty state rather than a blank table.
- [ ] Disconnecting the workstation network triggers the offline notification banner within 1 second.
- [ ] Raw backend stack traces or database exception strings are never exposed in user-facing banners.

---

## 12. Tests and Verification
- **Error Boundary Tests:** Test that `ErrorBoundary` catches rendering errors and displays fallback UI in `ErrorBoundary.test.tsx`.
- **Skeleton Render Tests:** Verify skeleton DOM element structure and animation classes.
- **Offline Event Tests:** Simulate `offline` and `online` window events and verify banner mounting.

---

## 13. Integration Points
- Wraps all views built in Phases 04–11.
- Enhances API communication resilience established in Phase 12.

---

## 14. Parallel Work Possible with Other Members
- Fully client-side hardening; proceeds independently while M4 tests database stress limits.

---

## 15. What This Phase Unblocks
- Unblocks Phase 14 (Accessibility & Usability) and ensures reliable live defense demonstrations.

---

## 16. Potential Blockers and Failure Modes
- Layout shift if skeleton dimensions do not match final rendered elements (Mitigation: Set explicit aspect-ratio utilities on containers).

---

## 17. Fallback Approach If Dependencies Are Unavailable
Not applicable. Error handling and skeletons operate natively in the browser.

---

## 18. Documentation and Update Requirements
- Document error handling conventions and skeleton component library in `frontend/README.md`.
