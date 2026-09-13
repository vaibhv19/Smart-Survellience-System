# M2 — Tracking / Behavior / Rule Engine Implementation Track

## Track Lead
**M2 (Tracking / Behavior / Rule Engine Engineer)**

## Track Mission & Boundaries
M2 owns the temporal and behavioral reasoning stage of the surveillance pipeline: transforming single-frame object detections into persistent tracks, maintaining historical trajectory windows, computing multi-entity spatial associations, and evaluating institutional rule policies to emit structured `PotentialViolationEvent` payloads.

M2 does **not** own YOLO model training, dataset curation, backend API development, database schemas, frontend dashboards, or video file disk persistence. M2 operates in-memory between M1's perception output (`DetectionBatch`) and M4's system ingestion service (`PotentialViolationEvent`).

## Phase Index & Progression

| Phase # | Phase Document & Title | Objective & Focus | Status |
|---|---|---|---|
| **01** | [Phase 01 — Setup and Detection Adapter](./PHASE_01_SETUP_AND_DETECTION_ADAPTER.md) | Tracking environment baseline, coordinate sanitization, and decoupled detection adapter. | Planned |
| **02** | [Phase 02 — Multi-Object Tracking](./PHASE_02_MULTI_OBJECT_TRACKING.md) | ByteTrack multi-object tracking, 8-state Kalman filtering, and persistent anonymous track IDs. | Planned |
| **03** | [Phase 03 — Track History and Association](./PHASE_03_TRACK_HISTORY_AND_ASSOCIATION.md) | Rolling trajectory buffer ($K=90$) and spatial association (`PERSON_PHONE`, `RIDER_HELMET`). | Planned |
| **04** | [Phase 04 — Spatial & Temporal Features](./PHASE_04_SPATIAL_TEMPORAL_FEATURES.md) | Vectorized Ray-Casting point-in-polygon math, directional tripwire crossing, and dwell timers. | Planned |
| **05** | [Phase 05 — Restricted-Zone Entry Violation](./PHASE_05_RESTRICTED_ZONE_RULE.md) | **Rule 01 (Milestone 1 Core):** Restricted-area unauthorized entry and dwell time persistence ($\ge 2.0\text{s}$). | Planned |
| **06** | [Phase 06 — First End-to-End Rule Pipeline](./PHASE_06_FIRST_END_TO_END_RULE_INTEGRATION.md) | **Milestone 1 Core Integration:** End-to-end recorded video $	o$ detection $	o$ tracking $	o$ rule event. | Planned |
| **07** | [Phase 07 — Unauthorized Phone Usage Rule](./PHASE_07_PHONE_USAGE_RULE.md) | **Rule 02:** Academic area mobile phone usage detection and sustained upper-body association ($\ge 3.0\text{s}$). | Planned |
| **08** | [Phase 08 — No-Helmet Violation Rule](./PHASE_08_HELMET_RULE.md) | **Rule 03 (Milestone 2):** Campus two-wheeler no-helmet detection and rider absence reasoning ($\ge 1.0\text{s}$). | Planned |
| **09** | [Phase 09 — Crowd Gathering Rule](./PHASE_09_CROWD_DETECTION_RULE.md) | **Rule 04:** Unauthorized crowd gathering, confirmed track headcount, and spatial occupancy persistence ($\ge 5.0\text{s}$). | Planned |
| **10** | [Phase 10 — Boundary Line Crossing Rule](./PHASE_10_LINE_CROSSING_RULE.md) | **Rule 05:** Boundary intrusion and directional tripwire line crossing with single-shot trigger debounce. | Planned |
| **11** | [Phase 11 — Rapid Movement Rule](./PHASE_11_MOVEMENT_RULE.md) | **Rule 06:** Rapid movement and potential running detection via smoothed image-space displacement rate. | Planned |
| **12** | [Phase 12 — Configurable Rule Engine Orchestrator](./PHASE_12_CONFIGURABLE_RULE_ENGINE.md) | Master `RuleEngine` orchestrator, modular rule registry, and runtime dynamic parameter hot-reloading. | Planned |
| **13** | [Phase 13 — Rule Engine Testing & Regression](./PHASE_13_RULE_TESTING_AND_REGRESSION.md) | Automated 24-scenario test suite covering all rules, occlusion recovery, and duplicate suppression. | Planned |
| **14** | [Phase 14 — M2 Final Integration Handoff](./PHASE_14_M2_FINAL_HANDOFF.md) | Turnkey subsystem factory, camera limitations documentation, and formal integration delivery to M4. | Planned |

---

## Major Integration & Handoff Points

### 1. Ingestion from M1 (Perception)
- Consumes `DetectionBatch` conforming to `MODULE_INTERFACE_CONTRACT.md` Contract 1.
- Fully decoupled: M2 operates identically on live YOLO detections, M1's `mock_detection_generator()`, or precomputed JSON fixtures.

### 2. Handoff to M4 (System Lead / Backend)
- Emits `PotentialViolationEvent` conforming to `MODULE_INTERFACE_CONTRACT.md` Contract 5.
- Core event fields: `violation_id` (UUIDv4), `rule_type`, `severity`, `review_status: "PENDING_REVIEW"`, `trigger_pts_ms`, `primary_track_id`, and `spatial_context`.
- M4 receives verified events and handles PostgreSQL persistence, FFmpeg video clip transcoding, WebSocket dispatch, and evidence storage.

### 3. Synchronization with Master Timeline
Refer to [Master Timeline (`00_MASTER_TIMELINE.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/04_IMPLEMENTATION_PLAN/00_MASTER_TIMELINE.md) for global project checkpoints, cross-track dependencies, and demo milestones.
