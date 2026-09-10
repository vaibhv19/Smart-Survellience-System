# Phase 02 — UI Structure and Design System

**Document ID:** `M3-PHASE-02`  
**Track:** M3 — Frontend / Dashboard Engineer  
**Estimated Duration:** Days 4–6 (Stage 1 Master Timeline)  
**Deliverables:** Master application shell, responsive navigation sidebar, top system header, unified component design system, standard typography/color tokens, and non-punitive ethical status badges.

---

## 1. Phase Objective
Construct the core visual and interaction architecture of the surveillance dashboard. This entails implementing the global application shell (persistent sidebar navigation, top header bar with live status indicators, main viewport container), creating a reusable design system (buttons, modal dialogs, cards, data tables, form inputs, loading skeleton placeholders), and formalizing non-punitive violation status indicators.

---

## 2. Why This Phase Exists
A cohesive surveillance dashboard requires consistent ergonomics across all pages. If individual views use conflicting color palettes, varying status labels, or bespoke modal patterns, user error increases during critical incident triage. Phase 02 establishes:
- Standardized visual hierarchy ensuring high legibility for campus security operators.
- Strict compliance with ethical guidelines: labeling incidents as *"Potential Violations / Under Review"* rather than accusing students of offenses.
- Reusable UI primitives that accelerate subsequent view development (Phases 04–11).

---

## 3. Prerequisites
- Completion of Phase 01 (`PHASE_01_FRONTEND_SETUP_AND_REPRODUCIBILITY.md`).
- Approved UI design standards in [Frontend Specification (`FRONTEND_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/FRONTEND_SPEC.md).

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** None.
- **M2 Dependency (Tracking & Rule Engine):** None.
- **M4 Dependency (Backend & Integration):** Status enum values and severity classifications from `BACKEND_API_SPEC.md`.

---

## 5. Inputs
- Navigation item specifications from `M3_FRONTEND.md`: Dashboard, Live Feeds, Incidents, Analytics, Rules, Cameras.
- UI principles from `FRONTEND_SPEC.md` Section 1: Non-punitive labeling, dark slate theme with high-contrast indicator accents.

---

## 6. Detailed Implementation Tasks

### 6.1 Theme & Design Tokens Configuration
Configure Tailwind theme in `frontend/tailwind.config.js` to establish an authoritative color palette:
```javascript
module.exports = {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#f0f9ff',
          500: '#0284c7',
          900: '#0c4a6e',
        },
        surface: {
          base: '#0f172a',    // Slate 900 (Main Background)
          card: '#1e293b',    // Slate 800 (Cards / Tables)
          elevated: '#334155',// Slate 700 (Modals / Menus)
          border: '#475569',  // Slate 600
        },
        status: {
          pending: '#f59e0b', // Amber 500: Requires Review
          confirmed: '#10b981', // Emerald 500: Verified Incident
          dismissed: '#64748b', // Slate 500: False Alarm
          investigating: '#3b82f6', // Blue 500: Under Review
        },
        severity: {
          high: '#ef4444',    // Red 500
          medium: '#f97316',  // Orange 500
          low: '#3b82f6',     // Blue 500
        }
      }
    }
  },
  plugins: [],
};
```

### 6.2 Application Shell & Layout Construction
Build `src/components/layout/AppShell.tsx`:
- **Sidebar Navigation:** Collapsible desktop sidebar containing:
  - Institutional logo & system title ("Campus Surveillance Guardian").
  - Navigation links with active route highlighting:
    - `/dashboard` (Icon: `LayoutDashboard`, Label: "Dashboard")
    - `/live` (Icon: `Video`, Label: "Live Feeds")
    - `/incidents` (Icon: `AlertTriangle`, Label: "Potential Violations", Badge: count of pending reviews)
    - `/analytics` (Icon: `BarChart3`, Label: "Analytics")
    - `/rules` (Icon: `Sliders`, Label: "Rule Engine")
    - `/cameras` (Icon: `Camera`, Label: "Camera Management")
  - Bottom section: User avatar, display name, role badge (`ADMIN` / `OPERATOR`), and logout button.
- **Top Header Bar:**
  - Live system status pill: Green dot ("System Online / Real-time Pipeline Active").
  - WebSocket connection indicator: Pulsing icon ("WebSocket Connected" or yellow "Reconnecting...").
  - Current institutional timestamp (updated every second).
  - Sound chime toggle switch (for high-severity audible alerts).
- **Main Viewport Container:** Scrollable main area with standard padding (`px-6 py-8`) wrapping React Router's `<Outlet />`.

### 6.3 Reusable Component Primitives
Implement foundational atomic components in `src/components/common/`:
- `Button.tsx`: Variants (`primary`, `secondary`, `danger`, `outline`, `ghost`), loading spinner state, disabled handling.
- `Card.tsx`: Standard card container with title, subtitle, and optional action header.
- `StatusBadge.tsx`: Strict non-punitive visual indicators:
  - `PENDING_REVIEW`: Amber background, label: *"Requires Human Review"*
  - `CONFIRMED`: Emerald background, label: *"Confirmed Incident"*
  - `DISMISSED`: Slate background, label: *"False Alarm / Dismissed"*
  - `UNDER_INVESTIGATION`: Blue background, label: *"Under Investigation"*
- `SeverityBadge.tsx`: Distinct visual weight for `HIGH`, `MEDIUM`, `LOW`.
- `Modal.tsx`: Accessible dialog with backdrop blur, focus trap, Esc key listener, and animated mount/unmount.
- `ConfirmDialog.tsx`: Specialized confirmation modal for critical actions (e.g. confirming a violation or modifying camera zones).
- `LoadingSkeleton.tsx`: Shimmer placeholder for cards, tables, and media players to prevent cumulative layout shift.
- `EmptyState.tsx`: Clean graphic placeholder displaying an icon, descriptive explanation, and optional action button.

---

## 7. Expected Technical Outputs
1. Fully rendered `AppShell` wrapping application routes.
2. Complete library of reusable UI primitives in `src/components/common/`.
3. Non-punitive status mapping helper function (`getReviewStatusBadge(status)`).
4. Responsive navigation collapsing gracefully on tablet viewports.

---

## 8. Frontend Files, Components, and Modules Created/Modified
- `frontend/src/components/layout/AppShell.tsx`
- `frontend/src/components/layout/Sidebar.tsx`
- `frontend/src/components/layout/Header.tsx`
- `frontend/src/components/common/Button.tsx`
- `frontend/src/components/common/Card.tsx`
- `frontend/src/components/common/StatusBadge.tsx`
- `frontend/src/components/common/SeverityBadge.tsx`
- `frontend/src/components/common/Modal.tsx`
- `frontend/src/components/common/ConfirmDialog.tsx`
- `frontend/src/components/common/LoadingSkeleton.tsx`
- `frontend/src/components/common/EmptyState.tsx`
- `frontend/src/utils/statusFormatters.ts`

---

## 9. Data and API Requirements
- Consumes mock authentication state (`user: { name: "Prof. Sharma", role: "ADMIN" }`).
- Consumes mock pending violation count to render the sidebar counter badge.

---

## 10. UI States and Visual Feedback
- **Default State:** Clean dark slate dashboard with highlighted active navigation item.
- **Sidebar Collapsed State:** Icon-only navigation with tooltip previews on hover.
- **WebSocket Disconnected State:** Amber warning banner across the header ("Live Alert Feed Disconnected — Retrying...").
- **Modal Active State:** Background dimmed with backdrop blur; keyboard focus trapped inside dialog.

---

## 11. Acceptance Criteria
- [ ] Application shell renders consistently across all browser viewport sizes $\ge 1024	ext{px}$.
- [ ] Clicking sidebar links smoothly transitions routes without full page refresh.
- [ ] `StatusBadge` strictly displays approved non-punitive terminology (*"Requires Human Review"*, *"False Alarm"*, etc.) and never displays terms like *"Guilty"*.
- [ ] Modals open with animation, close on backdrop click or `Escape` key, and restore focus to trigger element.
- [ ] Reusable buttons display inline loading spinner and disable click events when `isLoading={true}`.

---

## 12. Tests and Verification
- **Component Tests:** Write tests in `src/components/common/__tests__/StatusBadge.test.tsx` verifying that each `ReviewStatus` enum outputs the exact non-punitive label and corresponding color class.
- **Modal Tests:** Test mounting, backdrop clicking, and keyboard Escape behavior in `Modal.test.tsx`.
- **Accessibility Inspection:** Verify that interactive elements have appropriate ARIA attributes and focus rings.

---

## 13. Integration Points
- Upstream: Built on top of Vite/Tailwind setup from Phase 01.
- Downstream: Forms the mandatory visual container for all subsequent feature phases (Phases 03–11).

---

## 14. Parallel Work Possible with Other Members
- Fully decoupled. M1, M2, and M4 continue their respective tracks while M3 standardizes the design system.

---

## 15. What This Phase Unblocks
- Unblocks Phase 03 (Authentication & Role-Aware UI).
- Unblocks Phase 04 (Main Dashboard Widgets).

---

## 16. Potential Blockers and Failure Modes
- Layout overflow or sticky positioning quirks on varying browser viewport heights (Mitigation: Use strict `h-screen overflow-hidden` on shell with `overflow-y-auto` on main viewport).

---

## 17. Fallback Approach If Dependencies Are Unavailable
Not applicable. Phase 02 is purely client-side UI construction.

---

## 18. Documentation and Update Requirements
- Document design tokens, reusable component usage, and non-punitive vocabulary in `docs/02_TECHNICAL_SPECIFICATIONS/FRONTEND_SPEC.md` if any custom extensions are introduced.
