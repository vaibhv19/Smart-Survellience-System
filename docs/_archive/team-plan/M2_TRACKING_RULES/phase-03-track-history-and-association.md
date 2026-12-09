# Phase 03: Track History and Multi-Class Association

**Track:** M2 — Tracking / Rules
**Depends on:** Phase 02 (ByteTrack)
**Unblocks:** Phase 04 (spatial features), Phase 05–09 (rule implementations)

---

## Purpose

Maintain rolling trajectory histories per track and implement multi-class entity association logic. Rules need historical context (was the person inside the zone for 2.0 seconds?) and entity relationships (is this person riding that motorcycle?).

---

## Objectives

1. Implement circular trajectory buffer (`deque`, maxlen ≈ 90 frames) per track.
2. Store `(x_norm, y_norm, pts_timestamp_ms)` tuples.
3. Compute smoothed velocity over 15-frame rolling window.
4. Implement greedy association strategies:
   - **Person↔Smoking Cue:** Cue centroid in upper 60% of person box, IoU ≥ 0.30.
   - **Rider↔Motorcycle↔Helmet:** Person-motorcycle IoU ≥ 0.35 over ≥10 frames; check top 25% for helmet.
   - **Vehicle↔Parking Zone:** Ground footprint centroid vs. polygon.

---

## Tasks

- [ ] 3.1: Implement `TrackHistory` with circular buffer and velocity computation.
- [ ] 3.2: Implement `PersonSmokingAssociator` with upper-body region filtering.
- [ ] 3.3: Implement `RiderHelmetAssociator` with multi-frame persistence check.
- [ ] 3.4: Implement `VehicleParkingAssociator` with centroid-to-polygon mapping.
- [ ] 3.5: Unit tests for each associator with edge cases.

---

## Acceptance Criteria

- [ ] Track history stores 90 frames, oldest entries evicted correctly.
- [ ] Velocity computation is smooth (no jitter from single-frame noise).
- [ ] Association logic matches expected pairs in synthetic test scenarios.
- [ ] All coordinates remain in [0.0, 1.0] throughout.

---

## Done When

All associators produce correct pairings in unit tests with 90-frame trajectory histories.
