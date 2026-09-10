# Phase 14 — Responsive, Accessibility, and Usability

**Document ID:** `M3-PHASE-14`  
**Track:** M3 — Frontend / Dashboard Engineer  
**Estimated Duration:** Days 48–50 (Stage 8 Master Timeline)  
**Deliverables:** Control-room desktop optimization ($1920\times 1080$, $1366\times 768$), tablet responsive adaptation ($1024\times 768$), WCAG AA color contrast compliance, full keyboard navigation, accessible form controls, and video player shortcuts.

---

## 1. Phase Objective
Optimize the dashboard application for institutional control-room ergonomics, keyboard efficiency, and baseline accessibility standards (WCAG 2.1 AA). The interface is tailored for high-efficiency proctorial workflows: desktop monitors ($1920 \times 1080$ and $1366 \times 768$) with graceful adaptation for tablet inspect workstations ($1024 \times 768$), full keyboard navigation, accessible color contrast, and dedicated hotkeys for video evidence review.

---

## 2. Why This Phase Exists
Surveillance control room operators work extended shifts reviewing dozens of potential incidents. Cluttered interfaces, poor contrast, and mouse-only navigation cause operator fatigue and slow response times. Phase 14 guarantees:
- High-efficiency review: proctors can play/pause and frame-step video clips using standard keyboard shortcuts (Space, Arrow keys) without hunting for small buttons with a mouse.
- Ergonomic readability: all text and status badges meet WCAG AA contrast ratios ($\ge 4.5:1$ for normal text) against dark slate backgrounds.
- Responsive flexibility: the dashboard functions seamlessly on control room dual-monitor setups and mobile proctor tablets during campus rounds.

---

## 3. Prerequisites
- Completion of all primary views (Phases 04–11) and error state handling (Phase 13).
- Usability guidelines from [Frontend Specification (`FRONTEND_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/FRONTEND_SPEC.md).

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** None.
- **M2 Dependency (Tracking & Rule Engine):** None.
- **M4 Dependency (Backend & Integration):** None.

---

## 5. Inputs
- Target control room viewport resolutions:
  - Standard Desktop: $1920 \times 1080$ (1080p Full HD).
  - Legacy Display / Control Console: $1366 \times 768$.
  - Proctor Tablet / Mobile Workstation: $1024 \times 768$ (iPad / Surface).

---

## 6. Detailed Implementation Tasks

### 6.1 Viewport Ergonomics & Responsive Tuning
- Configure CSS breakpoints and container sizing:
  - **Desktop ($1920 \times 1080$):** Multi-column dashboard; dual-pane evidence inspection workspace side-by-side ($60\%$ media viewer, $40\%$ telemetry panel).
  - **Compact Desktop ($1366 \times 768$):** Condensed table padding; persistent collapsed sidebar with tooltips.
  - **Tablet ($1024 \times 768$):** Single-column stacked layout for evidence viewer (media viewer on top, telemetry panel underneath); collapsible hamburger sidebar.
- Tables styled with horizontal overflow wrappers (`overflow-x-auto`) to prevent viewport clipping.

### 6.2 Accessibility & WCAG AA Contrast Compliance
- Review and refine color tokens in `tailwind.config.js`:
  - Verify all text colors achieve contrast $\ge 4.5:1$ against `bg-slate-900` and `bg-slate-800`.
  - Non-punitive status badges:
    - Amber badge (`PENDING_REVIEW`): Dark amber text on light amber pill (`text-amber-300 bg-amber-950/60 border border-amber-500/40`).
    - Green badge (`CONFIRMED`): Emerald text on dark emerald pill (`text-emerald-300 bg-emerald-950/60 border border-emerald-500/40`).
    - Red badge (`HIGH Severity`): Bright red text on dark red pill (`text-red-300 bg-red-950/60 border border-red-500/40`).
- Status is conveyed via both explicit textual labels and color badges, never by color alone (crucial for color-blind proctors).

### 6.3 Form Controls & Semantic HTML
- Ensure all inputs have associated `<label>` elements or `aria-label` attributes.
- Visible focus rings: Standardize `focus:outline-none focus:ring-2 focus:ring-sky-500 focus:ring-offset-2 focus:ring-offset-slate-900` across all interactive buttons, links, and inputs.
- Modals configured with `role="dialog"`, `aria-modal="true"`, and automatic focus restoration.

### 6.4 Keyboard Navigation & Evidence Review Shortcuts
Create `src/hooks/useEvidenceShortcuts.ts`:
- Active when user is in the Evidence Inspection Workspace (`/incidents/:id`):
  - `Space` or `k`: Toggle Play / Pause on video player.
  - `ArrowLeft`: Step backward 1 frame ($-33\text{ms}$).
  - `ArrowRight`: Step forward 1 frame ($+33\text{ms}$).
  - `j`: Jump backward 1 second.
  - `l`: Jump forward 1 second.
  - `c`: Open Confirmation review modal.
  - `d`: Open Dismiss / False Alarm modal.
  - `Escape`: Close any active modal or return to `/incidents`.
- Short tooltip helper icon in video toolbar displaying "Keyboard Shortcuts (`?`)" cheat-sheet modal.

---

## 7. Expected Technical Outputs
1. Responsive layouts operating cleanly across $1920\times 1080$, $1366\times 768$, and $1024\times 768$ viewports.
2. Verified WCAG AA contrast compliance across all status indicators.
3. Keyboard navigation support across all buttons, tables, and dialogs.
4. Functional video player review shortcuts hook (`useEvidenceShortcuts`).

---

## 8. Frontend Files, Components, and Modules Created/Modified
- `frontend/src/hooks/useEvidenceShortcuts.ts`
- `frontend/src/components/evidence/CustomVideoPlayer.tsx`
- `frontend/src/components/evidence/ShortcutsCheatSheetModal.tsx`
- `frontend/src/components/layout/AppShell.tsx`
- `frontend/src/components/common/StatusBadge.tsx`
- `frontend/src/index.css`

---

## 9. Data and API Requirements
- Purely client-side UI and interaction enhancements.

---

## 10. UI States and Visual Feedback
- **Focused State:** High-contrast sky-blue focus outline around interactive elements.
- **Keyboard Shortcut Triggered:** Subtle HUD toast showing action (e.g. *"+1 Frame (+33ms)"* or *"Paused"*).
- **Tablet Layout:** Compact mobile-friendly navigation drawer.

---

## 11. Acceptance Criteria
- [ ] Navigating the entire application using only the `Tab`, `Enter`, and `Escape` keys is fully functional.
- [ ] In `/incidents/:id`, pressing `Space` plays/pauses the video; pressing `ArrowRight` advances playback by 1 frame.
- [ ] On a $1024 \times 768$ tablet viewport, the dashboard renders without horizontal page clipping or broken elements.
- [ ] Status indicators always combine an icon, explicit text label, and color pill, never relying on color alone.
- [ ] All body text meets or exceeds WCAG 2.1 AA contrast ratio requirements.

---

## 12. Tests and Verification
- **Keyboard Shortcut Tests:** Test keyboard event dispatching in `useEvidenceShortcuts.test.ts`.
- **Contrast Audit:** Run automated accessibility audit (e.g. `axe-core` or Lighthouse Accessibility) asserting zero high-severity color contrast violations.
- **Responsive Viewport Verification:** Validate layouts on $1920\times 1080$, $1366\times 768$, and $1024\times 768$ screen widths.

---

## 13. Integration Points
- Enhances all view components created across Phases 02–11.
- Prepares the application for formal user acceptance and faculty evaluation.

---

## 14. Parallel Work Possible with Other Members
- M3 conducts accessibility audits while M4 finalizes database performance.

---

## 15. What This Phase Unblocks
- Unblocks Phase 15 (Testing and Regression Verification).

---

## 16. Potential Blockers and Failure Modes
- Input fields inadvertently capturing keyboard shortcuts while typing review notes (Mitigation: Suppress shortcut listeners when `event.target` is an `input` or `textarea`).

---

## 17. Fallback Approach If Dependencies Are Unavailable
Not applicable. Browser-native accessibility APIs.

---

## 18. Documentation and Update Requirements
- Document keyboard shortcuts cheat sheet in `frontend/README.md`.
