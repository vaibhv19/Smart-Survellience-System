# Phase 03: Authentication and Role-Aware UI

**Track:** M3 — Frontend / Dashboard
**Depends on:** Phase 01, Phase 02
**Unblocks:** Phase 04–11 (all authenticated views)

---

## Purpose

Implement the login page, JWT token management, `AuthContext`, and role-based element visibility (`ADMIN`, `OPERATOR`, `AUDITOR`).

---

## Tasks

- [ ] 3.1: Build Login page with username/password form.
- [ ] 3.2: Implement `POST /api/v1/auth/login` API call (mock initially).
- [ ] 3.3: Store JWT in `localStorage`; attach to all API requests via Axios interceptor.
- [ ] 3.4: Create `AuthContext` and `useAuth()` hook.
- [ ] 3.5: Implement `ProtectedRoute` wrapper — redirect unauthenticated users to login.
- [ ] 3.6: Role-based visibility: hide admin-only elements for OPERATOR/AUDITOR roles.
- [ ] 3.7: Implement logout with token cleanup.

---

## Acceptance Criteria

- [ ] Login succeeds with valid mock credentials; fails with invalid.
- [ ] JWT persists across page refreshes.
- [ ] Unauthenticated access redirects to `/login`.
- [ ] Admin-only UI elements are hidden for non-admin roles.
- [ ] Logout clears token and redirects to login.

---

## Done When

Auth flow works end-to-end with role-based UI gating and all tests passing.
