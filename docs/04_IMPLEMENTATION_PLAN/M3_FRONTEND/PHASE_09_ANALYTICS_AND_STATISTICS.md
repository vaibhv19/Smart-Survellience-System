# Phase 09 — Analytics and Statistics

**Document ID:** `M3-PHASE-09`  
**Track:** M3 — Frontend / Dashboard Engineer  
**Estimated Duration:** Days 29–32 (Stage 6 Master Timeline)  
**Deliverables:** Institutional analytics and safety reporting view (`/analytics`), visual charts (incident breakdown by rule, false alarm ratio doughnut, camera incident frequency, hourly temporal curve), and date-range filter controls.

---

## 1. Phase Objective
Construct the institutional analytics and trend reporting view (`/analytics`). The page consumes aggregated statistics from the backend and presents clear, accessible data visualizations (bar charts, doughnut charts, temporal activity curves) to campus administrators. It enables leadership to identify high-frequency violation hotspots, evaluate AI detection precision, and track safety trends over time.

---

## 2. Why This Phase Exists
Surveillance is not only for real-time alerts; institutional decision-makers need aggregate intelligence to allocate security personnel, evaluate whether specific rules generate disproportionate false alarms, and verify campus safety improvements. Phase 09 guarantees:
- Fast, client-side chart rendering using lightweight visualization libraries.
- Strict performance boundaries: M3 renders aggregated metrics calculated by the backend without running heavy client-side mathematical computations over thousands of rows.
- Clean visual reporting suitable for college committee presentations.
- Transparent dependency tracking: core charts use the authoritative `GET /statistics/overview` endpoint, while temporal curves are recorded as an upstream backend enhancement request.

---

## 3. Prerequisites
- Completion of Phase 02 (AppShell & Design System) and Phase 03 (Authentication).
- Analytics API contracts from [Backend API Specification (`BACKEND_API_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md) Section 7.

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** None directly.
- **M2 Dependency (Tracking & Rule Engine):** None directly.
- **M4 Dependency (Backend & Integration):** 
  - `GET /api/v1/statistics/overview` (Authoritative baseline endpoint).
  - *Extension Request for M4:* Requesting optional hourly distribution data (`violations_by_hour`) or `GET /api/v1/statistics/trends` to power the temporal hourly curve widget.

---

## 5. Inputs
- Statistical aggregation payload from `GET /api/v1/statistics/overview`:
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
      "CAM_GATE_01": 44,
      "CAM_EXAM_01": 26
    }
  }
  ```

---

## 6. Detailed Implementation Tasks

### 6.1 Charting Library Integration
- Install lightweight, responsive charting dependency:
  ```bash
  npm install recharts
  ```
- Configure standard color tokens matching Tailwind palette for charts (emerald, amber, red, blue, slate).

### 6.2 Visual Chart Components Construction
Create dedicated chart widgets in `src/components/analytics/`:
1. **Rule Category Breakdown Bar Chart (`RuleBreakdownChart.tsx`):**
   - Directly powered by `violations_by_rule_type` from `GET /statistics/overview`.
   - Vertical bar chart showing number of incidents grouped by rule type (`RESTRICTED_AREA`, `HELMET_VIOLATION`, `PHONE_USAGE`, `HIGH_SPEED_MOVEMENT`).
   - Tooltip displays exact count and percentage of total incidents.
2. **Review Outcome Ratio Doughnut Chart (`ReviewOutcomeChart.tsx`):**
   - Directly powered by `confirmed_count`, `dismissed_count`, and `pending_review_count` from `GET /statistics/overview`.
   - Doughnut chart comparing Confirmed Incidents vs. False Alarms vs. Pending Reviews.
   - Highlights human review effectiveness and false alarm rate.
3. **Camera Hotspot Frequency Chart (`CameraHotspotChart.tsx`):**
   - Directly powered by `violations_by_camera` from `GET /statistics/overview`.
   - Horizontal bar chart ranking camera locations by incident frequency.
   - Enables proctors to identify high-risk physical corridors instantly.
4. **Hourly Activity Curve (`HourlyActivityChart.tsx`):**
   - Temporal distribution of rule breaches throughout the school day (08:00 to 18:00).
   - In prototype / mock mode: Powered by simulated distribution in `mockApi.ts`.
   - Production readiness: Uses `violations_by_hour` if provided by M4 backend extension. If unavailable from M4, widget gracefully collapses with an informational note: *"Temporal trend data pending backend aggregation."*

### 6.3 Analytics Page Assembly & Date Range Controls
Assemble `src/pages/Analytics.tsx`:
- Top filter bar: Date range selector (Today, Past 7 Days, Past 30 Days).
- Summary KPI banner: Total Incidents, Review Verification Rate ($\frac{\text{Confirmed}}{\text{Confirmed} + \text{Dismissed}}$), Most Active Location.
- Grid layout ($2 \times 2$) housing the chart cards.
- "Export Summary Report" button (generates print-friendly PDF or CSV summary).

---

## 7. Expected Technical Outputs
1. Completed `Analytics.tsx` view accessible at `/analytics`.
2. Interactive Recharts components responding cleanly to viewport resizing.
3. Summary KPI banner calculating overall campus safety review metrics.
4. Comprehensive loading skeleton cards for each chart container.

---

## 8. Frontend Files, Components, and Modules Created/Modified
- `frontend/src/pages/Analytics.tsx`
- `frontend/src/components/analytics/RuleBreakdownChart.tsx`
- `frontend/src/components/analytics/ReviewOutcomeChart.tsx`
- `frontend/src/components/analytics/CameraHotspotChart.tsx`
- `frontend/src/components/analytics/HourlyActivityChart.tsx`
- `frontend/src/services/analyticsService.ts`

---

## 9. Data and API Requirements
- `GET /api/v1/statistics/overview`
- Optional extension: `GET /api/v1/statistics/trends` (recorded for M4 track).

---

## 10. UI States and Visual Feedback
- **Loading State:** Shimmering chart box skeletons matching aspect ratio.
- **Data Rendered:** Clean animated chart lines and bars with dark-theme tooltips.
- **Zero Data State:** Helpful illustration stating: *"No statistical records found for the selected time window."*
- **Error State:** Red callout alert with "Reload Analytics" button.

---

## 11. Acceptance Criteria
- [ ] Navigating to `/analytics` loads and populates all charts in under 1 second.
- [ ] Hovering over chart elements displays accurate formatted tooltips.
- [ ] The false alarm doughnut chart correctly displays proportions of Confirmed vs. Dismissed.
- [ ] The page resizes gracefully without horizontal overflow on screens $\ge 1024\text{px}$.
- [ ] All chart metrics match the underlying JSON data returned by `GET /statistics/overview`.
- [ ] If temporal curve data is missing from backend response, the UI does not crash.

---

## 12. Tests and Verification
- **Data Transformation Tests:** Unit test data transformation utilities converting raw backend dictionaries into Recharts array fixtures.
- **Render Tests:** Verify that chart components render without throwing SVG DOM warnings.
- **Empty State Tests:** Test rendering when backend returns zeroes across all metrics.

---

## 13. Integration Points
- Upstream: Consumes aggregated statistics from `analyticsService.ts`.
- Downstream: Provides reporting views for administrative evaluators.

---

## 14. Parallel Work Possible with Other Members
- M3 constructs chart layouts using mock statistics fixtures.
- M4 implements SQL aggregate queries (`GROUP BY rule_type`, etc.) in parallel.

---

## 15. What This Phase Unblocks
- Provides administrative reporting for Milestone 2 and Milestone 3 deliverables.

---

## 16. Potential Blockers and Failure Modes
- Recharts animation performance degradation on low-end hardware (Mitigation: Set `isAnimationActive={false}` in production or low-spec modes).

---

## 17. Fallback Approach If Dependencies Are Unavailable
If M4 statistics route is not deployed, `analyticsService.ts` falls back to `mockApi.ts` returning standard representative statistics.

---

## 18. Documentation and Update Requirements
- Document chart data models and color token mapping in `frontend/README.md`.
