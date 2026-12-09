# M2 — Tracking / Behavior / Rule Engine Implementation Track

## Track Lead
**M2 (Tracking / Behavior / Rule Engine Engineer)**

## Mission & Boundaries
M2 transforms single-frame detections into persistent tracks, maintains trajectory histories, computes multi-entity spatial associations, and evaluates institutional rules to emit structured `PotentialViolationEvent` events.

M2 does **not** own YOLO training, datasets, backend APIs, database schemas, frontend dashboards, or video file persistence. M2 operates in-memory between M1's `DetectionBatch` and M4's ingestion service.

## Phase Index

| # | Phase | Focus | Status |
|---|---|---|---|
| 01 | [Setup & Detection Adapter](./phase-01-setup-and-detection-adapter.md) | Tracking env, coordinate validation, decoupled adapter | Planned |
| 02 | [Multi-Object Tracking](./phase-02-multi-object-tracking.md) | ByteTrack, 8-state Kalman, persistent track IDs | Planned |
| 03 | [Track History & Association](./phase-03-track-history-and-association.md) | Rolling buffer ($K=90$), spatial IoU association | Planned |
| 04 | [Spatial & Temporal Features](./phase-04-spatial-temporal-features.md) | PIP math, tripwire crossing, dwell timers | Planned |
| 05 | [Restricted-Zone Rule](./phase-05-restricted-zone-rule.md) | **Core Rule 3 (MEDIUM):** Zone entry + dwell ≥2.0s | Planned |
| 06 | [First E2E Rule Pipeline](./phase-06-first-end-to-end-rule-integration.md) | Milestone 1: video → detection → tracking → rule event | Planned |
| 07 | [Helmet Rule](./phase-07-helmet-rule.md) | **Core Rule 2 (HIGH):** Rider no-helmet detection ≥1.0s | Planned |
| 08 | [Smoking Rule](./phase-08-smoking-rule.md) | **Core Rule 1 (HIGH):** Smoking persistence ≥3.0s | Planned |
| 09 | [No-Parking Rule](./phase-09-no-parking-rule.md) | **Core Rule 4 (LOW/MEDIUM):** Vehicle dwell ≥5.0s | Planned |
| 12 | [Configurable Rule Engine](./phase-12-configurable-rule-engine.md) | Master orchestrator, modular registry, hot-reload | Planned |
| 13 | [Rule Testing & Regression](./phase-13-rule-testing-and-regression.md) | Multi-scenario tests, occlusion, dedup | Planned |
| 14 | [M2 Final Handoff](./phase-14-m2-final-handoff.md) | Turnkey factory, limitations doc, delivery to M4 | Planned |

### Optional Extensions & Alternative Numbering Files

| File | Category | Status |
|---|---|---|
| [Phone Usage Rule](./phase-07-phone-usage-rule.md) | Optional Extension (decommissioned from core) | Optional |
| [Helmet Rule (Alt. Numbering)](./phase-08-helmet-rule.md) | Legacy duplicate of Phase 07 | Superseded by Phase 07 |
| [Crowd Detection Rule](./phase-09-crowd-detection-rule.md) | Optional Extension (decommissioned from core) | Optional |
| [Line Crossing Rule](./phase-10-line-crossing-rule.md) | Optional Extension (post-core) | Optional |
| [Rapid Movement Rule](./phase-11-movement-rule.md) | Optional Extension (post-core) | Optional |

---

## Key Integration Points

### From M1 (Perception)
- Consumes `DetectionBatch` (Contract 1).
- Fully decoupled: works identically on live YOLO, `mock_detection_generator()`, or JSON fixtures.

### To M4 (Backend)
- Emits `PotentialViolationEvent` (Contract 5): `violation_id` (UUIDv4), `rule_type`, `severity`, `review_status: "PENDING_REVIEW"`, `trigger_pts_ms`, `primary_track_id`, `spatial_context`.
- M4 handles DB persistence, FFmpeg clipping, WebSocket dispatch.

---

## Synchronization
See [Master Timeline](../00-master-timeline.md) for global checkpoints and cross-track dependencies.
