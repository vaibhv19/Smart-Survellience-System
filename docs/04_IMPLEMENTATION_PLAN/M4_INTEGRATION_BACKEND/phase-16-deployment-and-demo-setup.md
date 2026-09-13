# Phase 16: Deployment and Demo Setup

**Track:** M4 — Integration / Backend (Vaibhav)
**Depends on:** Phase 15 (testing complete)

---

## Purpose
Create `docker-compose.yml` for local orchestration, database seeding, and automated startup health checks.

## Tasks
- [ ] 16.1: Author `docker-compose.yml` with backend, frontend, and DB services.
- [ ] 16.2: Create database seeding script (admin user, test cameras, sample zones).
- [ ] 16.3: Implement `/health` endpoint with dependency checks (DB, filesystem).
- [ ] 16.4: Automated startup sequence verification.
- [ ] 16.5: Document deployment steps in `DEPLOYMENT.md`.
- [ ] 16.6: Prepare demo video fallbacks for viva presentation.

## Acceptance Criteria
- [ ] `docker-compose up` starts all services.
- [ ] Health endpoint verifies all dependencies.
- [ ] Seeded database has initial data for demo.
- [ ] Demo can run on a single laptop.

## Done When
Docker orchestration works for single-machine local deployment.
