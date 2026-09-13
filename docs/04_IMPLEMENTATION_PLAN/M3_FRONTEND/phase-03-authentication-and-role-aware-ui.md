# Phase 03 — Authentication and Role-Aware UI

**Document ID:** `M3-PHASE-03`  
**Track:** M3 — Frontend / Dashboard Engineer  
**Estimated Duration:** Days 7–9 (Stage 2 Master Timeline)  
**Deliverables:** Dedicated Login page (`/login`), secure JWT session management, `AuthContext` provider, `ProtectedRoute` wrapper, role-based navigation rendering (`ADMIN`, `SECURITY` / `OPERATOR`, `FACULTY`), and graceful 401 session expiration handling.

---

## 1. Phase Objective
Implement client-side authentication and role-aware access control according to `BACKEND_API_SPEC.md`. This includes building the proctorial staff login interface, storing and refreshing JWT access tokens, guarding private routes against unauthenticated access, conditionally rendering administrative UI controls based on user role (`ADMIN`, `SECURITY` / `OPERATOR`, `FACULTY`), and gracefully redirecting expired sessions.

---

## 2. Why This Phase Exists
A campus surveillance system handles sensitive visual data. Unauthorized individuals must not view live feeds or review incidents. Furthermore, proctors, security guards, and faculty have distinct operational permissions:
- `ADMIN` (Chief Proctor / System Admin): Full operational and administrative authority. Can monitor feeds, perform review actions, configure virtual camera zones, and alter detection rules.
- `SECURITY` / `OPERATOR` (Control Room Guard): Operational surveillance authority. Can monitor live feeds, view potential violations, and submit human review determinations (`CONFIRMED`, `DISMISSED`). Restricted from modifying rule configurations or system settings.
- `FACULTY` (Academic Dean / Faculty Viewer): Informational read-only authority. Can view the main dashboard, browse historical violations, and inspect analytics reports. Restricted from performing review determinations or editing camera zones.
- `STUDENT`: No login or system access permitted. Students are never authorized users of the surveillance platform.

> [!IMPORTANT]
> **Cardinal Security Principle:** Frontend role checks are strictly for UI ergonomics and workflow guidance. The M4 backend remains the sole authoritative enforcement point for authorization. Hiding a button in the frontend does not substitute for backend API token validation.

---

## 3. Prerequisites
- Completion of Phase 01 (Vite + TypeScript + Mock API) and Phase 02 (AppShell & Design System).
- Authentication specification from [Backend API Specification (`BACKEND_API_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md) Section 2.

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** None.
- **M2 Dependency (Tracking & Rule Engine):** None.
- **M4 Dependency (Backend & Integration):** `POST /api/v1/auth/login` and `GET /api/v1/auth/me` endpoints. When running independently, M3 uses `mockApi.ts`.

---

## 5. Inputs
- Login payload format: `{ username: string, password: string }`.
- Expected success response:
  ```json
  {
    "access_token": "eyJhbGciOiJIUzI1Ni...",
    "token_type": "bearer",
    "expires_in_seconds": 28800,
    "user": {
      "user_id": "usr_001",
      "username": "chief_proctor",
      "full_name": "Prof. R. K. Sharma",
      "role": "ADMIN"
    }
  }
  ```
- Error response: `401 Unauthorized` with `{ "error_code": "INVALID_CREDENTIALS", "message": "Invalid username or password" }`.

---

## 6. Detailed Implementation Tasks

### 6.1 Role Matrix & Permissions Mapping
Define strict user roles and permission sets in `src/types/auth.ts`:
```typescript
export type UserRole = 'ADMIN' | 'OPERATOR' | 'SECURITY' | 'FACULTY';

export interface UserProfile {
  user_id: string;
  username: string;
  full_name: string;
  role: UserRole;
}

export interface RolePermissions {
  canViewDashboard: boolean;
  canViewLiveFeeds: boolean;
  canViewIncidents: boolean;
  canPerformReview: boolean;
  canViewAnalytics: boolean;
  canManageRules: boolean;
  canManageCameras: boolean;
}

export const ROLE_PERMISSIONS: Record<UserRole, RolePermissions> = {
  ADMIN: {
    canViewDashboard: true,
    canViewLiveFeeds: true,
    canViewIncidents: true,
    canPerformReview: true,
    canViewAnalytics: true,
    canManageRules: true,
    canManageCameras: true,
  },
  OPERATOR: {
    canViewDashboard: true,
    canViewLiveFeeds: true,
    canViewIncidents: true,
    canPerformReview: true,
    canViewAnalytics: true,
    canManageRules: false,
    canManageCameras: true,
  },
  SECURITY: {
    canViewDashboard: true,
    canViewLiveFeeds: true,
    canViewIncidents: true,
    canPerformReview: true,
    canViewAnalytics: true,
    canManageRules: false,
    canManageCameras: true,
  },
  FACULTY: {
    canViewDashboard: true,
    canViewLiveFeeds: false,
    canViewIncidents: true,
    canPerformReview: false,
    canViewAnalytics: true,
    canManageRules: false,
    canManageCameras: false,
  },
};
```

### 6.2 Authentication State Management
Create `src/context/AuthContext.tsx`:
- State variables: `user: UserProfile | null`, `token: string | null`, `isAuthenticated: boolean`, `isLoading: boolean`.
- Initialization: On application mount, read token from `localStorage.getItem('surv_auth_token')`. If present, validate by calling `GET /auth/me` (or mock equivalent). If invalid/expired, clear storage.
- Login action: Calls `authService.login(username, password)`, persists token in `localStorage`, sets user profile in state, and navigates user to originally requested path or `/dashboard`.
- Logout action: Clears token, resets state to `null`, and redirects to `/login`.

### 6.3 Axios Authentication Interceptor
Configure `src/services/api.ts` with request and response interceptors:
- **Request Interceptor:** Automatically appends `Authorization: Bearer <token>` header to all outgoing requests if token exists in state or local storage.
- **Response Interceptor:** Detects `401 Unauthorized` responses. If a 401 is received, dispatches a session expiration notification, invokes `logout()`, and redirects the user to `/login?session_expired=true`.

### 6.4 Login Page Construction (`/login`)
Create `src/pages/Login.tsx`:
- Clean institutional branding with university crest placeholder and system title.
- Username and Password input fields with floating labels and inline validation.
- "Remember this workstation" checkbox.
- Submit button displaying inline loading spinner while request is in-flight.
- Error callout alert displaying user-friendly error messages (e.g. *"Invalid credentials. Please contact IT Security if locked out."*).
- System disclaimer: *"Restricted System: Authorized Campus Staff Only. All access is logged for audit compliance."*

### 6.5 Route Guarding & Role-Aware Navigation
- Create `src/components/auth/ProtectedRoute.tsx`:
  - Inspects `isAuthenticated`. If false and `isLoading` is false, redirects to `/login` preserving target location in `state.from`.
  - Inspects optional `allowedRoles?: UserRole[]`. If user role is not permitted (e.g. an `OPERATOR` attempting to access `/rules`), renders an `AccessDenied.tsx` view (*"403 Forbidden: Administrator Privileges Required"*).
- Update `App.tsx` with guarded route hierarchy:
  ```tsx
  <Routes>
    <Route path="/login" element={<LoginPage />} />
    <Route element={<ProtectedRoute><AppShell /></ProtectedRoute>}>
      <Route path="/" element={<Navigate to="/dashboard" replace />} />
      <Route path="/dashboard" element={<DashboardPage />} />
      <Route path="/live" element={<ProtectedRoute allowedRoles={['ADMIN', 'OPERATOR', 'SECURITY']}><LiveFeedsPage /></ProtectedRoute>} />
      <Route path="/incidents" element={<IncidentsPage />} />
      <Route path="/incidents/:id" element={<IncidentDetailPage />} />
      <Route path="/analytics" element={<AnalyticsPage />} />
      <Route path="/cameras" element={<ProtectedRoute allowedRoles={['ADMIN', 'OPERATOR', 'SECURITY']}><CamerasPage /></ProtectedRoute>} />
      {/* Admin Only Route */}
      <Route element={<ProtectedRoute allowedRoles={['ADMIN']} />}>
        <Route path="/rules" element={<RuleConfigPage />} />
      </Route>
    </Route>
    <Route path="*" element={<NotFoundPage />} />
  </Routes>
  ```
- In `Sidebar.tsx`, dynamically render navigation links based on `ROLE_PERMISSIONS[user.role]`:
  - Hide or disable the "Rule Engine" tab if `!permissions.canManageRules`.
  - Hide or disable "Live Feeds" if `!permissions.canViewLiveFeeds`.
- In `IncidentDetail.tsx`, hide or disable review action buttons if `!permissions.canPerformReview`, displaying a tooltip: *"Review actions restricted to Authorized Proctors and Security Personnel."*

---

## 7. Expected Technical Outputs
1. Completed `Login.tsx` view with validation and error states.
2. Functional `AuthContext` and `useAuth` hook.
3. Configured `api.ts` attaching Bearer tokens and catching 401 unauthenticated errors.
4. `ProtectedRoute` component enforcing authentication and role-based route blocking.
5. Role-aware permission matrix governing navigation and action visibility.

---

## 8. Frontend Files, Components, and Modules Created/Modified
- `frontend/src/pages/Login.tsx`
- `frontend/src/pages/AccessDenied.tsx`
- `frontend/src/context/AuthContext.tsx`
- `frontend/src/hooks/useAuth.ts`
- `frontend/src/components/auth/ProtectedRoute.tsx`
- `frontend/src/services/authService.ts`
- `frontend/src/services/api.ts`
- `frontend/src/types/auth.ts`
- `frontend/src/App.tsx`

---

## 9. Data and API Requirements
- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`
- Mock implementation returns simulated admin credentials (`chief_proctor`), security operator credentials (`guard_shift_1`), and faculty credentials (`prof_sharma`).

---

## 10. UI States and Visual Feedback
- **Login Inactive:** Standard clean credentials form.
- **Login Submitting:** Submit button disabled with spinning indicator; input fields locked.
- **Login Error:** High-contrast red banner displaying error reason.
- **Session Expired:** Toast notification displayed on login screen: *"Your session has expired. Please sign in again."*
- **Role Denied:** Route renders `AccessDenied` card with button to return to `/dashboard`.
- **Restricted Action:** Buttons disabled with informative tooltip explaining role limitations.

---

## 11. Acceptance Criteria
- [ ] **Unauthenticated Access Blocked:** An unauthenticated user cannot access protected pages (`/dashboard`, `/incidents`, `/live`, etc.) through normal navigation or direct URL entry; all attempts redirect directly to `/login`.
- [ ] **Authenticated Access Permitted:** An authenticated user can access all permitted pages according to their assigned role.
- [ ] **Restricted UI Controls Gated:** Restricted UI controls are hidden or disabled where appropriate (e.g. `/rules` is hidden in the sidebar for `OPERATOR` and `FACULTY`; review action buttons are disabled for `FACULTY`).
- [ ] **Session Expiration Handled Gracefully:** Expired or invalid authentication (simulated 401 response) clears client state and redirects to `/login` with an informational toast notification.
- [ ] **Logout Works Correctly:** Clicking "Sign Out" removes tokens from `localStorage`, resets React state to unauthenticated, and routes to `/login`.

---

## 12. Tests and Verification
- **Unit Tests (`AuthContext.test.tsx`):** Test login state updates, token storage persistence, and logout cleanup.
- **Route Guard Tests (`ProtectedRoute.test.tsx`):**
  - Verify redirection to `/login` when unauthenticated.
  - Verify access granted when authenticated.
  - Verify `AccessDenied` view rendered when user lacks required role.
- **Role Matrix Tests:** Test that `ADMIN` can access `/rules`, while `OPERATOR` and `FACULTY` are blocked.
- **Interceptor Tests:** Test that simulated 401 HTTP response triggers automatic logout callback.

---

## 13. Integration Points
- Upstream: Consumes `AppShell` from Phase 02.
- Downstream: Protects all subsequent functional views (Phases 04–11).
- Backend Handshake: Prepares exact Bearer token headers for M4 integration in Phase 12.

---

## 14. Parallel Work Possible with Other Members
- M4 can implement FastAPI JWT authentication endpoints in parallel. M3 tests with `mockApi.ts` until M4 deploys `/auth/login`.

---

## 15. What This Phase Unblocks
- Unblocks Phase 04 (Main Dashboard) and all subsequent views with authenticated, role-aware user sessions.

---

## 16. Potential Blockers and Failure Modes
- Token persistence desynchronization if browser restricts `localStorage` (Mitigation: Wrap `localStorage` calls in try/catch and provide in-memory session fallback).

---

## 17. Fallback Approach If Dependencies Are Unavailable
If M4 backend is not deployed, `authService.ts` falls back to `mockApi.ts` which provides immediate simulated login with predefined test accounts (`admin` / `password123`, `operator` / `password123`, and `faculty` / `password123`).

---

## 18. Documentation and Update Requirements
- Document test credentials, role matrix, and permission mapping in `frontend/README.md`.
