# Phase 06 — Violation History

**Document ID:** `M3-PHASE-06`  
**Track:** M3 — Frontend / Dashboard Engineer  
**Estimated Duration:** Days 18–21 (Stage 4 Master Timeline)  
**Deliverables:** Violation incident history view (`/incidents`), multi-criteria filtering bar, manual refresh trigger, sortable paginated table, evidence availability indicators, and direct links to evidence inspection.

---

## 1. Phase Objective
Build the comprehensive violation incident history interface (`/incidents`). This page provides an auditable, filterable, and paginated log of all recorded potential surveillance violations. It empowers campus proctors to search incidents across multiple dimensions (rule type, review status, camera location, date range, severity level), sort records by timestamp or severity, trigger manual data refreshes, and navigate seamlessly to individual incident evidence workspaces.

---

## 2. Why This Phase Exists
Campus surveillance generates dozens or hundreds of flagged events across different school zones. Operators require a central, structured tabular interface to query past incidents, verify review progress, audit false alarms, and prepare reports. Phase 06 guarantees:
- Fast query and filter response without full page reloads.
- Clear non-punitive categorization displaying confidence scores, review states, and evidence availability.
- Server-side pagination and sorting ensuring responsive browser performance even when thousands of incident records exist in the database.
- Strict computational boundaries: the frontend displays confidence and severity calculated by the backend, without attempting independent mathematical evaluation.

---

## 3. Prerequisites
- Completion of Phase 02 (Design System & AppShell) and Phase 03 (Authentication).
- Violation API query specifications from [Backend API Specification (`BACKEND_API_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md) Section 4.1.

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** None directly. M1 confidence scores and labels are consumed through M4 APIs.
- **M2 Dependency (Tracking & Rule Engine):** None directly. M2 rule evaluations are stored by M4.
- **M4 Dependency (Backend & Integration):** `GET /api/v1/violations` with query parameters (`camera_id`, `rule_type`, `review_status`, `severity`, `sort_by`, `sort_order`, `page`, `limit`).

---

## 5. Inputs
- Query parameters payload format:
  - `rule_type`: `'RESTRICTED_AREA' | 'HELMET_VIOLATION' | 'PHONE_USAGE' | 'HIGH_SPEED_MOVEMENT'`
  - `review_status`: `'PENDING_REVIEW' | 'CONFIRMED' | 'DISMISSED'`
  - `severity`: `'LOW' | 'MEDIUM' | 'HIGH'`
  - `camera_id`: string
  - `sort_by`: `'timestamp' | 'confidence' | 'severity'` (default: `'timestamp'`)
  - `sort_order`: `'desc' | 'asc'` (default: `'desc'`)
  - `page`: number (default: 1), `limit`: number (default: 20)
- Paginated response structure:
  ```json
  {
    "total_count": 48,
    "page": 1,
    "limit": 20,
    "items": [
      {
        "violation_id": "viol_b8c73d9e-5e32-4d2b-98cf-3c22b10934ef",
        "camera_id": "CAM_CORRIDOR_01",
        "camera_name": "Academic Block A - Floor 2",
        "rule_type": "RESTRICTED_AREA",
        "severity": "HIGH",
        "review_status": "PENDING_REVIEW",
        "confidence_score": 0.912,
        "trigger_timestamp": "2026-09-10T14:31:55Z",
        "keyframe_url": "/api/v1/evidence/keyframes/KEY_b8c73d9e-5e32-4d2b-98cf-3c22b10934ef.jpg",
        "clip_status": "READY"
      }
    ]
  }
  ```

---

## 6. Detailed Implementation Tasks

### 6.1 Multi-Criteria Filter Bar Construction
Create `src/components/incidents/FilterBar.tsx`:
- **Rule Type Selector:** Multi-option dropdown ("All Rules", "Restricted Area", "Helmet Violation", "Phone Usage", "High-Speed Movement").
- **Review Status Selector:** Toggle pills ("All", "Requires Review (Amber)", "Confirmed (Green)", "False Alarm (Gray)").
- **Camera Selector:** Dropdown populated dynamically from `GET /api/v1/cameras`.
- **Severity Selector:** Filter by High, Medium, or Low severity.
- **Date Range Picker:** Start date and end date pickers.
- **Manual Refresh Button:** Clickable icon button (`RotateCw`) triggering immediate re-query without page reload.
- **Reset Filters Button:** Resets all filter controls to defaults in one click.
- Synchronization with URL query params (e.g. `/incidents?status=PENDING_REVIEW&rule=RESTRICTED_AREA`) enabling shareable and bookmarkable filtered views.

### 6.2 Incident Data Table Construction
Create `src/components/incidents/IncidentTable.tsx`:
- Structured HTML5 table styled with TailwindCSS:
  - **Keyframe Thumbnail & Evidence Indicator:** $64 \times 36\text{px}$ aspect-ratio preview thumbnail with hover zoom tooltip; small video icon badge indicating whether video clip is `READY` or `PENDING`.
  - **Incident ID:** Truncated UUID (`viol_b8c73d9e...`) with click-to-copy button.
  - **Camera Location:** Friendly display name and camera ID badge.
  - **Rule Category:** Clean badge with rule icon.
  - **Severity:** High / Medium / Low badge.
  - **Confidence Score:** Percentage display (e.g. `91.2%`) formatted via `formatConfidence()`.
  - **Timestamp:** Formatted localized time (e.g. `10 Sep 2026, 14:31:55`).
  - **Review Status:** `StatusBadge` primitive (*"Requires Review"*, *"Confirmed"*, *"False Alarm"*).
  - **Action Button:** "Review Evidence" CTA button navigating to `/incidents/:id`.
- Sortable column headers: Clicking on "Timestamp", "Confidence", or "Severity" toggles ascending/descending server-side sort order.

### 6.3 Pagination and Page-Size Controls
Create `src/components/incidents/Pagination.tsx`:
- Page controls: "Previous", page number buttons with ellipsis, and "Next".
- Page size selector: Dropdown allowing 10, 20, or 50 items per page.
- Item count indicator: *"Showing 1 to 20 of 48 incidents"*.

### 6.4 Table States: Shimmer, Empty, and Error
- **Loading State:** `TableSkeleton.tsx` renders 10 pulsating rows matching table column dimensions to prevent layout shift.
- **Empty State:** `EmptyState.tsx` displays search icon with message: *"No potential violations match the selected filters. Try clearing some criteria."* Includes a "Clear All Filters" button.
- **Error State:** High-contrast alert banner with retry button in case of network or server timeout.

---

## 7. Expected Technical Outputs
1. Completed `ViolationHistory.tsx` view accessible at `/incidents`.
2. Reusable `FilterBar`, `IncidentTable`, and `Pagination` components.
3. Synchronized URL query state for deep-linking filtered lists.
4. Functioning manual refresh button updating data in-place.
5. Smooth transition into `/incidents/:id` upon row or action button click.

---

## 8. Frontend Files, Components, and Modules Created/Modified
- `frontend/src/pages/ViolationHistory.tsx`
- `frontend/src/components/incidents/FilterBar.tsx`
- `frontend/src/components/incidents/IncidentTable.tsx`
- `frontend/src/components/incidents/Pagination.tsx`
- `frontend/src/components/incidents/TableSkeleton.tsx`
- `frontend/src/hooks/useIncidents.ts`
- `frontend/src/services/violationService.ts`
- `frontend/src/utils/formatters.ts`

---

## 9. Data and API Requirements
- `GET /api/v1/violations?camera_id=...&rule_type=...&review_status=...&severity=...&sort_by=...&sort_order=...&page=...&limit=...`
- `GET /api/v1/cameras` (to populate camera selector filter)

---

## 10. UI States and Visual Feedback
- **Initial Loading:** Skeleton rows render immediately without layout flash.
- **Data Populated:** High-contrast table with zebra row striping and clear status badges.
- **Manual Refresh Triggered:** Spinning refresh icon during fetch; toast: *"Incident history updated."*
- **Empty Query Result:** Centered empty illustration with clear call to reset filters.
- **Network Error:** Inline alert banner with "Retry Query" button.

---

## 11. Acceptance Criteria
- [ ] Navigating to `/incidents` displays the first page of potential violations fetched from mock API.
- [ ] Selecting "Requires Review" filters table rows to show only `PENDING_REVIEW` items.
- [ ] Selecting a camera from dropdown re-fetches records specific to that camera.
- [ ] Clicking column headers (e.g. Timestamp) triggers sorted query and updates sort indicator icon.
- [ ] Clicking the "Refresh" button re-executes the active query and updates the table without page reload.
- [ ] Changing page from 1 to 2 updates URL query params and loads the second page of records.
- [ ] Clicking "Review Evidence" on any row routes the user to `/incidents/{violation_id}`.
- [ ] The frontend never recalculates or overrides backend confidence scores or severity levels.

---

## 12. Tests and Verification
- **Filter Tests:** Test that changing dropdown values triggers `violationService.getViolations` with expected query arguments.
- **Sorting Tests:** Test that clicking column header dispatches query with updated `sort_by` and `sort_order`.
- **Refresh Tests:** Verify that clicking "Refresh" initiates a network query and displays subtle loading indicator.
- **Pagination Tests:** Verify that clicking next page increments query parameter and updates page number display.
- **Snapshot/Render Tests:** Verify that `TableSkeleton` matches table column layout.

---

## 13. Integration Points
- Upstream: Consumes violations from `violationService.ts` and camera list from `cameraService.ts`.
- Downstream: Routes user directly into Phase 07 (`/incidents/:id`).

---

## 14. Parallel Work Possible with Other Members
- M3 develops filter bar and table layout using `mockApi.ts` fixture lists.
- M4 implements SQL queries with composite indexing in FastAPI in parallel.

---

## 15. What This Phase Unblocks
- Unblocks comprehensive incident browsing and sets up direct navigation into Phase 07 & 08.

---

## 16. Potential Blockers and Failure Modes
- Slow query response if database lacks proper indexing on `(camera_id, review_status, trigger_timestamp)` (Mitigation: M4 must create composite indexes as defined in `DATABASE_SCHEMA.md`).

---

## 17. Fallback Approach If Dependencies Are Unavailable
If M4 `/violations` endpoint is not yet connected, `mockApi.ts` performs client-side filtering, sorting, and slicing on 50 pre-populated mock violation records.

---

## 18. Documentation and Update Requirements
- Document available query filters, sorting parameters, and URL patterns in `frontend/README.md`.
