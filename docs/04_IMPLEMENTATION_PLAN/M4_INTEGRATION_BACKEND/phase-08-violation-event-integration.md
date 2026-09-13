# Phase 08: Violation Event Integration

**Track:** M4 — Integration / Backend (Vaibhav)
**Depends on:** Phase 03 (DB), Phase 04 (API)
**Unblocks:** Phase 09 (evidence), Milestone 1

---

## Purpose
Ingest `PotentialViolationPayload` events from M2, enforce 30s cooldown deduplication, persist to database, and broadcast WebSocket alerts.

## Tasks
- [ ] 8.1: Implement `ViolationIngestionService` consuming Contract 5 events.
- [ ] 8.2: Validate payload against Pydantic schema.
- [ ] 8.3: Implement 30s cooldown deduplication per `(camera_id, rule_type, primary_track_id)`.
- [ ] 8.4: Persist validated events to `violations` table.
- [ ] 8.5: Implement WebSocket manager for `/ws/alerts`.
- [ ] 8.6: Broadcast `NEW_INCIDENT` JSON message to connected clients.

## Acceptance Criteria
- [ ] Valid events persist to DB; invalid are rejected.
- [ ] Duplicate events within 30s are suppressed.
- [ ] WebSocket clients receive `NEW_INCIDENT` within 1s of persistence.
- [ ] `review_status` initialized as `PENDING_REVIEW`.

## Done When
Events flow from M2 → DB → WebSocket with cooldown deduplication.
