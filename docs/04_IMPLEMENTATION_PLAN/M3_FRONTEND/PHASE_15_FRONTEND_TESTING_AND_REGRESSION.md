# Phase 15 — Frontend Testing and Regression

**Document ID:** `M3-PHASE-15`  
**Track:** M3 — Frontend / Dashboard Engineer  
**Estimated Duration:** Days 51–54 (Stage 9 Master Timeline)  
**Deliverables:** Comprehensive Vitest + React Testing Library test suite covering Authentication, Roles, Dashboard, Violations, Review, Configuration, Monitoring, and Error States; 15-scenario regression verification checklist.

---

## 1. Phase Objective
Establish and execute a rigorous frontend testing and regression verification suite. This phase ensures that all UI components, state machines, role guards, coordinate normalization calculations, and human review triage interactions operate reliably without regressions. It validates the user experience across 15 critical operational scenarios before final project evaluation.

---

## 2. Why This Phase Exists
A surveillance dashboard deployed in a live college environment cannot suffer from unexpected client-side crashes, broken status badges, or incorrect coordinate math that distorts virtual zone boundaries. Automated testing guarantees:
- Fast detection of regressions whenever UI code is refactored.
- Verification that non-punitive language and ethical review requirements are strictly maintained.
- Academic evaluators receive verified proof of code quality and software engineering rigor.

---

## 3. Prerequisites
- Completion of all preceding phases (Phases 01–14).
- Configured Vitest and React Testing Library environment.

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** None directly.
- **M2 Dependency (Tracking & Rule Engine):** None directly.
- **M4 Dependency (Backend & Integration):** Working backend or `mockApi.ts` for integration test fixtures.

---

## 5. Inputs
- Test runner commands:
  - Unit & Component Tests: `npm test`
  - Coverage Report: `npm run test:coverage`
  - TypeScript Static Check: `npx tsc --noEmit`
  - Production Build Check: `npm run build`

---

## 6. Detailed Implementation Tasks

### 6.1 Test Environment & Harness Setup
In `frontend/vitest.config.ts`:
- Configure Vitest with `jsdom` environment and global test helpers.
- Setup `src/test/setup.ts`:
  - Extends `@testing-library/jest-dom`.
  - Mocks `HTMLMediaElement.prototype.play` and `pause` for video player testing.
  - Mocks `HTMLCanvasElement.prototype.getContext('2d')` for zone canvas testing.
  - Mocks `window.ResizeObserver`.

### 6.2 Test Suites by Functional Area

#### A. Authentication Tests (`src/test/auth.test.tsx`)
- `test('valid login succeeds and stores token')`: Submitting valid credentials updates `AuthContext` and persists token in `localStorage`.
- `test('invalid login displays error banner')`: Submitting bad credentials renders descriptive error callout without crash.
- `test('logout clears credentials')`: Clicking logout removes token, resets user state, and navigates to `/login`.
- `test('unauthenticated access is blocked')`: Attempting direct navigation to `/dashboard` redirects to `/login`.

#### B. Role-Based UI Tests (`src/test/roles.test.tsx`)
- `test('Admin role has full access')`: `ADMIN` user sees all navigation tabs including `/rules` and can save zone configurations.
- `test('Security / Operator role cannot access rules')`: `OPERATOR` user sees dashboard and incidents, but `/rules` is hidden in the sidebar and direct URL entry renders `AccessDenied`.
- `test('Faculty role has read-only access')`: `FACULTY` user can view dashboard, incidents, and analytics; review triage action buttons in `/incidents/:id` are disabled/hidden.

#### C. Dashboard Tests (`src/test/dashboard.test.tsx`)
- `test('dashboard renders all 4 KPI cards')`: Renders correct counts from mock statistics payload.
- `test('dashboard renders empty state when zero incidents')`: Shows informative empty state illustration when list is empty.
- `test('dashboard handles API error gracefully')`: Renders error card with retry button without white-screen crash.

#### D. Violation History Tests (`src/test/violations.test.tsx`)
- `test('violation list renders paginated items')`: Checks table rows match mock items.
- `test('filtering updates query parameters')`: Changing rule type or review status filters dispatches updated query.
- `test('navigation to detail view')`: Clicking "Review Evidence" routes to `/incidents/{id}`.
- `test('evidence availability displayed')`: Displays keyframe thumbnail and video clip ready/pending badge.

#### E. Human Review Workflow Tests (`src/test/review.test.tsx`)
- `test('confirm violation updates status')`: Submitting review form dispatches `PATCH /violations/{id}/review`, updates status badge to "Confirmed", and appends audit log.
- `test('dismiss as false alarm updates status')`: Submitting dismissal updates status badge to "False Alarm".
- `test('invalid/failed review rolls back')`: Network error rolls back local status to previous state and displays error toast.
- `test('mandatory review notes enforced')`: Submitting note with $<10$ characters is blocked by validation.

#### F. Rule Configuration Tests (`src/test/rules.test.tsx`)
- `test('valid polygon save dispatches normalized coords')`: 4 placed vertices produce normalized $[0.0, 1.0]$ coordinates in `POST /rules/zones`.
- `test('invalid polygon with <3 vertices rejected')`: Submit button is disabled when polygon is incomplete.
- `test('backend failure displays error')`: Rejection from rule API displays error banner without crashing canvas.

#### G. Live Monitoring Tests (`src/test/monitoring.test.tsx`)
- `test('active cameras render video/snapshot viewport')`: Operational cameras show green status pill.
- `test('offline camera displays fallback')`: Camera with error status renders offline banner.
- `test('stream failure handles reconnect')`: Broken image/video source triggers reconnect counter.

#### H. General UI & Error State Tests (`src/test/general.test.tsx`)
- `test('loading skeletons match layout dimensions')`: Table and card skeletons render before data resolves.
- `test('error boundary catches component exception')`: Simulated rendering error renders fallback card with "Reload" button.
- `test('offline banner appears on network drop')`: `window.dispatchEvent(new Event('offline'))` displays top warning banner.

### 6.3 15-Scenario End-to-End Regression Checklist
1. *Scenario 1:* Staff login with valid credentials succeeds and stores JWT token.
2. *Scenario 2:* Login with invalid credentials displays user-friendly error banner.
3. *Scenario 3:* Unauthenticated access to `/dashboard` redirects to `/login`.
4. *Scenario 4:* Main dashboard loads all 4 KPI cards and recent incidents from API.
5. *Scenario 5:* WebSocket `NEW_INCIDENT` event inserts a live alert card in real-time.
6. *Scenario 6:* Multi-camera live grid toggles smoothly between 1x1, 2x2, and 3x3 layouts.
7. *Scenario 7:* Double-clicking a camera tile expands feed to full screen and Esc closes it.
8. *Scenario 8:* Incident history filter bar filters records by Rule Type, Status, and Camera.
9. *Scenario 9:* Clicking "Review Evidence" navigates directly to `/incidents/:id`.
10. *Scenario 10:* High-res keyframe displays annotated bounding box accurately.
11. *Scenario 11:* Video player scrubs timeline and $\pm 1$ frame-stepping buttons advance by $\approx 33\text{ms}$.
12. *Scenario 12:* Submitting review determination updates status badge to "Confirmed" and logs audit entry.
13. *Scenario 13:* Analytics view loads and renders all 4 charts without layout shift.
14. *Scenario 14:* Canvas zone editor records normalized polygon vertices and dispatches `POST /rules/zones`.
15. *Scenario 15:* Disconnecting backend triggers offline banner; reconnection restores live stream without page reload.

---

## 7. Expected Technical Outputs
1. Passing Vitest test suite (`npm test`) covering all 8 functional areas.
2. Verified zero TypeScript compilation errors (`npx tsc --noEmit`).
3. Successful production build compilation (`npm run build`).
4. Completed 15-scenario regression verification protocol.

---

## 8. Frontend Files, Components, and Modules Created/Modified
- `frontend/vitest.config.ts`
- `frontend/src/test/setup.ts`
- `frontend/src/test/auth.test.tsx`
- `frontend/src/test/roles.test.tsx`
- `frontend/src/test/dashboard.test.tsx`
- `frontend/src/test/violations.test.tsx`
- `frontend/src/test/review.test.tsx`
- `frontend/src/test/rules.test.tsx`
- `frontend/src/test/monitoring.test.tsx`
- `frontend/src/test/general.test.tsx`
- `frontend/src/utils/__tests__/coordinateMath.test.ts`
- `frontend/src/utils/__tests__/statusFormatters.test.ts`
- `frontend/src/utils/__tests__/securityMasking.test.ts`

---

## 9. Data and API Requirements
- Tests use Vitest in-memory mocks and typed fixtures from `mockApi.ts`.

---

## 10. UI States and Visual Feedback
- **Test Execution:** Clean terminal output displaying passing test suites and coverage metrics.
- **Regression Pass:** Green checklist verifying all 15 operational scenarios.

---

## 11. Acceptance Criteria
- [ ] All unit and component tests pass with 0 errors (`npm test`).
- [ ] Static TypeScript type check passes with 0 errors (`npx tsc --noEmit`).
- [ ] Production build succeeds generating optimized bundle in `dist/` (`npm run build`).
- [ ] All 15 operational scenarios in the regression checklist are verified.
- [ ] No test suite triggers unhandled promise rejections or memory leak warnings.

---

## 12. Tests and Verification
- Run `npm test` and `npm run test:coverage` asserting coverage across critical utilities, authentication context, and review workflows.

---

## 13. Integration Points
- Validates the stability of all M3 deliverables across Phases 01–14.
- Prepares verified deliverables for Phase 16 final handoff.

---

## 14. Parallel Work Possible with Other Members
- M3 executes regression tests while M4 runs end-to-end integration tests on the backend.

---

## 15. What This Phase Unblocks
- Unblocks Phase 16 (Final Handoff and Production Deployment).

---

## 16. Potential Blockers and Failure Modes
- Canvas 2D context missing in standard JSDOM (Mitigation: Install `jest-canvas-mock` or provide mock 2D context in `src/test/setup.ts`).

---

## 17. Fallback Approach If Dependencies Are Unavailable
Not applicable. Vitest runs completely offline.

---

## 18. Documentation and Update Requirements
- Document test commands and regression results in `frontend/README.md`.
