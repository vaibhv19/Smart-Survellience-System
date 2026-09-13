# Phase 10: Rule Configuration Backend

**Track:** M4 — Integration / Backend (Vaibhav)
**Depends on:** Phase 04 (API layer)

---

## Purpose
Implement rule configuration APIs allowing M3's zone editor to save polygon coordinates and M2's rule engine to load active configurations dynamically.

## Tasks
- [ ] 10.1: `GET /api/v1/rules` — list active rule configurations.
- [ ] 10.2: `POST /api/v1/rules/zones` — save zone polygon with validation.
- [ ] 10.3: Validate polygon vertices: ≥3 points, all in [0.0, 1.0].
- [ ] 10.4: `DELETE /api/v1/rules/{id}` — remove zone (ADMIN only).
- [ ] 10.5: Provide `RuleEngineConfig` Pydantic model for M2 consumption.

## Acceptance Criteria
- [ ] Zone save validates coordinate bounds.
- [ ] Saved zones persist and reload correctly.
- [ ] M2 can load config via Pydantic model.

## Done When
Rule configuration CRUD works with polygon validation.
