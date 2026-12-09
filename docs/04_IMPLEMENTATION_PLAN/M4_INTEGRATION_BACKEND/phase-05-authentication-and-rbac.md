# Phase 05: Authentication and RBAC

**Track:** M4 — Integration / Backend (Vaibhav)
**Depends on:** Phase 03 (users table)
**Unblocks:** Phase 06 (camera endpoints), M3 auth integration

---

## Purpose
Implement OAuth2 password flow with JWT tokens, bcrypt password hashing, and role-based access control (ADMIN, OPERATOR).

## Tasks
- [ ] 5.1: Implement bcrypt password hashing in `app/security/password.py`.
- [ ] 5.2: Implement JWT generation/validation in `app/security/jwt.py`.
- [ ] 5.3: Create `POST /api/v1/auth/login` returning `{access_token, token_type, expires_in_seconds, user}`.
- [ ] 5.4: Create `GET /api/v1/auth/me` returning current user profile.
- [ ] 5.5: Implement `get_current_user` dependency for route protection.
- [ ] 5.6: Implement `require_role(roles)` dependency for RBAC guards.

## Acceptance Criteria
- [ ] Valid credentials return JWT; invalid return 401.
- [ ] JWT expires after configured duration.
- [ ] Protected routes reject unauthenticated requests.
- [ ] Role-restricted endpoints reject insufficient roles with 403.

## Done When
Auth flow works end-to-end with role-based guards protecting endpoints.
