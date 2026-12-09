# Phase 04: API Layer and Data Access

**Track:** M4 — Integration / Backend (Vaibhav)
**Depends on:** Phase 03 (database)
**Unblocks:** Phase 05 (auth), M3 frontend integration

---

## Purpose
Implement CRUD repository patterns, Pydantic v2 response schemas, and paginated list endpoints for all entities.

## Tasks
- [ ] 4.1: Create repository classes in `app/repositories/` (violations, cameras, rules).
- [ ] 4.2: Define Pydantic v2 request/response schemas in `app/schemas/`.
- [ ] 4.3: Implement `GET /api/v1/violations` with pagination, filtering (`camera_id`, `rule_type`, `review_status`, `severity`).
- [ ] 4.4: Implement `GET /api/v1/violations/{id}` with evidence URLs.
- [ ] 4.5: Implement `PATCH /api/v1/violations/{id}/review` (Contract 7).
- [ ] 4.6: Implement offset pagination (`page`, `limit`).

## Acceptance Criteria
- [ ] All CRUD endpoints return correct Pydantic-validated responses.
- [ ] Pagination works with configurable page size.
- [ ] Filters combine correctly (camera + status + date).
- [ ] Review endpoint updates status and creates audit log.

## Done When
Core REST API serves violations, cameras, and review endpoints with pagination.
