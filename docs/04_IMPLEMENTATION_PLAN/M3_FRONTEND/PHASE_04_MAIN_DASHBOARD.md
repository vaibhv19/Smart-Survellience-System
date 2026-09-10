# Phase 04 — Main Dashboard

**Document ID:** `M3-PHASE-04`  
**Track:** M3 — Frontend / Dashboard Engineer  
**Estimated Duration:** Days 10–13 (Stage 2 & 3 Master Timeline)  
**Deliverables:** Primary executive dashboard view (`/dashboard`), real-time operational KPI cards, dynamic WebSocket alert feed, recent incidents table widget, and camera status overview cards.

---

## 1. Phase Objective
Develop the primary landing dashboard (`/dashboard`) that gives campus proctors and security administrators immediate situational awareness. The dashboard displays critical key performance indicators (total violations, pending review count, confirmed count, active cameras), a real-time alert feed driven by WebSocket events, and a quick-triage table of the most recent potential violations with direct navigation to the evidence inspection workspace.

---

## 2. Why This Phase Exists
In a live institutional surveillance environment, proctorial staff cannot manually inspect every camera stream or search through hundreds of historical records continuously. The Main Dashboard serves as the central mission control interface, highlighting urgent unreviewed potential violations that require human attention while summarizing campus safety trends.

---

## 3. Prerequisites
- Completion of Phase 02 (AppShell & Design System) and Phase 03 (Authentication).
- Working mock API layer providing statistics overview and incident lists.

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** None directly.
- **M2 Dependency (Tracking & Rule Engine):** Produces the underlying violation events aggregated by M4.
- **M4 Dependency (Backend & Integration):** `GET /api/v1/statistics/overview`, `GET /api/v1/violations?limit=10`, and WebSocket alert channel `ws://<host>:<port>/api/v1/ws/alerts`.

---

## 5. Inputs
- Statistical KPI payload from `GET /api/v1/statistics/overview`:
  ```json
  {
    "total_violations_recorded": 142,
    "pending_review_count": 8,
    "confirmed_count": 118,
    "dismissed_count": 16,
    "violations_by_rule_type": {
      "RESTRICTED_AREA": 62,
      "HELMET_VIOLATION": 44,
      "PHONE_USAGE": 26,
      "HIGH_SPEED_MOVEMENT": 10
    },
    "violations_by_camera": {
      "CAM_CORRIDOR_01": 72,
      "CAM_GATE_01": 44
    }
  }
  ```
- Recent violation items from `GET /api/v1/violations?limit=10`.
- Real-time WebSocket `NEW_INCIDENT` broadcast frames.

---

## 6. Detailed Implementation Tasks

### 6.1 KPI Summary Cards Construction
Create `src/components/dashboard/StatCard.tsx`:
- Four primary operational cards:
  1. **Pending Reviews (Urgent):** Prominent amber badge highlighting unreviewed potential violations. Click navigates to `/incidents?status=PENDING_REVIEW`.
  2. **Total Violations Today:** Total detected potential violations.
  3. **Confirmed Incidents:** Number of human-verified rule violations.
  4. **Active Cameras:** Online vs. registered camera count (e.g. "3 / 3 Active").
- Visual elements: High-contrast metric numbers, trend indicators, lucide-react icons (`Clock`, `ShieldAlert`, `CheckCircle`, `Video`), and subtle hover lift effect.

### 6.2 Real-Time Live Alert Feed Column
Create `src/components/dashboard/LiveAlertFeed.tsx`:
- Subscribes to WebSocket stream via `useWebSocket` hook.
- When a `NEW_INCIDENT` event arrives:
  - An animated card slides into the top of the feed with a subtle entry animation.
  - Displays camera location, rule category badge, confidence score, trigger time, and thumbnail preview.
  - If enabled in top header, triggers a soft audio alert chime.
  - Clicking the alert card navigates directly to `/incidents/:id` for immediate review.
- Fallback: If WebSocket is disconnected, provides a manual "Refresh Feed" button and polls every 15 seconds.

### 6.3 Recent Incidents Quick-Triage Table
Create `src/components/dashboard/RecentIncidentsTable.tsx`:
- Displays the 10 most recent potential violations fetched via `violationService.getRecentViolations(10)`.
- Columns: Keyframe Thumbnail, Incident ID, Camera Location, Rule Category, Severity Badge, Trigger Timestamp, Review Status, and "Review" CTA button.
- Clean row hover effects and click-through navigation to `/incidents/:id`.
- Includes "View All Incidents $ightarrow$" link directing to `/incidents`.

### 6.4 Active Cameras Snapshot Bar
Create `src/components/dashboard/CameraStatusBar.tsx`:
- Horizontal card slider or mini-grid showing all registered cameras.
- Displays thumbnail snapshot, camera name, resolution/FPS, and operational status pill (Green "ACTIVE" / Gray "OFFLINE").
- Direct click opens full live view in `/live?camera_id=...`.

### 6.5 Page Assembly & Data Fetching Orchestration
Assemble `src/pages/Dashboard.tsx`:
- Uses `useQuery` or `useEffect` to fetch KPI overview and recent violations concurrently.
- Implements comprehensive skeleton loading states (`CardSkeleton`, `TableSkeleton`) to eliminate layout shift while REST queries resolve.
- Error state: If stats query fails, renders error banner with retry button without crashing the entire page.

---

## 7. Expected Technical Outputs
1. Completed `Dashboard.tsx` view adhering to `FRONTEND_SPEC.md` Section 2.2.
2. Reusable `StatCard`, `LiveAlertFeed`, and `RecentIncidentsTable` components.
3. Functioning WebSocket alert ingestion adding live incident cards in real time.
4. Smooth navigation from dashboard cards directly into filtered incident lists or specific detail views.

---

## 8. Frontend Files, Components, and Modules Created/Modified
- `frontend/src/pages/Dashboard.tsx`
- `frontend/src/components/dashboard/StatCard.tsx`
- `frontend/src/components/dashboard/LiveAlertFeed.tsx`
- `frontend/src/components/dashboard/RecentIncidentsTable.tsx`
- `frontend/src/components/dashboard/CameraStatusBar.tsx`
- `frontend/src/hooks/useWebSocket.ts`
- `frontend/src/services/violationService.ts`
- `frontend/src/services/analyticsService.ts`

---

## 9. Data and API Requirements
- `GET /api/v1/statistics/overview`
- `GET /api/v1/violations?limit=10`
- `GET /api/v1/cameras`
- `ws://<host>:<port>/api/v1/ws/alerts`

---

## 10. UI States and Visual Feedback
- **Loading State:** Shimmering skeleton cards for all 4 KPI widgets, shimmer table rows, and pulsing alert feed placeholder.
- **Empty State (No Incidents):** Centered green checkmark illustration with caption: *"All clear. No pending rule violations requiring review."*
- **Live Connected State:** Green pulsing dot in the alert feed header ("Real-time alert stream active").
- **Connection Lost State:** Amber badge ("Alert stream paused — polling mode active").

---

## 11. Acceptance Criteria
- [ ] Main dashboard loads and populates all 4 KPI cards and recent incidents table from mock API in under 1 second.
- [ ] Clicking on "Pending Reviews" card redirects to `/incidents?status=PENDING_REVIEW`.
- [ ] Clicking on a recent incident row navigates directly to `/incidents/{id}`.
- [ ] Simulated WebSocket `NEW_INCIDENT` event immediately inserts a new alert card at the top of the feed without page reload.
- [ ] If network error occurs during initial fetch, an error message with a working "Retry" button is displayed.

---

## 12. Tests and Verification
- **Component Tests:** Test `StatCard` rendering with varying values and click handlers.
- **WebSocket Ingestion Test:** Simulate incoming WebSocket JSON payload and verify that `LiveAlertFeed` increments count and prepends card.
- **Error Handling Test:** Mock API rejection and verify that `Dashboard` displays error boundary message without white-screen crash.

---

## 13. Integration Points
- Upstream: Rendered within `AppShell` from Phase 02; uses authentication token from Phase 03.
- Downstream: Navigates to Phase 05 (Live Monitoring), Phase 06 (Violation History), and Phase 07 (Evidence Viewer).

---

## 14. Parallel Work Possible with Other Members
- M3 develops dashboard components against `mockApi.ts`.
- M4 constructs FastAPI statistics routes in parallel.

---

## 15. What This Phase Unblocks
- Provides the executive entry point for Milestone 1 defense presentations and user testing.

---

## 16. Potential Blockers and Failure Modes
- Excessive WebSocket event storms causing DOM re-render lag (Mitigation: Cap in-memory live alert feed list to 20 most recent items).

---

## 17. Fallback Approach If Dependencies Are Unavailable
If M4 WebSocket endpoint is not yet operational, the dashboard operates seamlessly via polling mode (`setInterval` fetching recent incidents every 15 seconds) against mock API.

---

## 18. Documentation and Update Requirements
- Document KPI metrics calculations and alert event schema in `frontend/README.md`.
