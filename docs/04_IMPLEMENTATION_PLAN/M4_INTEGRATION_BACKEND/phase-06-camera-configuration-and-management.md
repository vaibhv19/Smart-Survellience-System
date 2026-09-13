# Phase 06: Camera Configuration and Management

**Track:** M4 — Integration / Backend (Vaibhav)
**Depends on:** Phase 04 (API layer)

---

## Purpose
Implement camera metadata endpoints for registration, status tracking, and snapshot retrieval.

## Tasks
- [ ] 6.1: `GET /api/v1/cameras` — list all cameras with status.
- [ ] 6.2: `GET /api/v1/cameras/{id}` — camera detail.
- [ ] 6.3: `POST /api/v1/cameras` — register new camera (ADMIN only).
- [ ] 6.4: `GET /api/v1/cameras/{id}/snapshot` — latest JPEG snapshot.
- [ ] 6.5: Camera status tracking (ONLINE, OFFLINE).

## Acceptance Criteria
- [ ] Camera CRUD works with proper auth.
- [ ] Snapshot returns JPEG image bytes.
- [ ] Non-admin users get 403 on create/update.

## Done When
Camera endpoints serve metadata and snapshots.
