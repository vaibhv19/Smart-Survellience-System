# Phase 02: Multi-Object Tracking (ByteTrack)

**Track:** M2 — Tracking / Rules
**Depends on:** Phase 01 (detection adapter)
**Unblocks:** Phase 03 (track history), Phase 05 (first rule)

---

## Purpose

Integrate ByteTrack multi-object tracking to maintain consistent anonymous track IDs across frames. Tracks must persist through brief occlusions and recover from detection drops.

---

## Objectives

1. Integrate ByteTrack/BoT-SORT with 8-state Kalman filter: $[x, y, a, h, \dot{x}, \dot{y}, \dot{a}, \dot{h}]$.
2. Implement track lifecycle: `TENTATIVE` → `CONFIRMED` → `LOST` (up to 30 frames) → `DELETED`.
3. Produce consistent, anonymous integer `track_id` values.
4. Handle detection gaps via Kalman prediction.
5. Benchmark identity consistency (MOTA, IDF1) on synthetic sequences.

---

## Tasks

- [ ] 2.1: Implement `ByteTrackWrapper` in `services/tracking/src/tracker.py`.
- [ ] 2.2: Configure Kalman filter state vector and noise matrices.
- [ ] 2.3: Implement `TrackManager` managing lifecycle states.
- [ ] 2.4: Tune thresholds: `track_thresh=0.5`, `match_thresh=0.8`, `track_buffer=30`.
- [ ] 2.5: Unit tests for track creation, persistence, occlusion recovery.

---

## Acceptance Criteria

- [ ] Tracker produces consistent track IDs across 300 mock frames.
- [ ] 30-frame occlusion: track recovers with same ID.
- [ ] Zero crashes on empty detection frames.
- [ ] Track states transition correctly through lifecycle.

---

## Done When

ByteTrack processes 300+ frame sequence with stable track IDs and all tests passing.
