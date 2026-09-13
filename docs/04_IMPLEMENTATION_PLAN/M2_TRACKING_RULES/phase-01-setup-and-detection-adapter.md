# Phase 01: Setup and Detection Input Adapter

**Track:** M2 — Tracking / Rules
**Depends on:** None (foundational phase)
**Unblocks:** Phase 02 (ByteTrack), all subsequent M2 phases

---

## Purpose

Set up M2's isolated development environment and build a detection adapter layer that consumes M1 outputs without coupling to YOLO or PyTorch. M2 must process live detections, mock generators, or recorded JSON fixtures identically.

---

## Objectives

1. Configure Python 3.10 venv (`filterpy`, `scipy`, `shapely`, `numpy<2.0.0`, `pydantic>=2.0.0`).
2. Implement `DetectionInputAdapter` validating and sanitizing `DetectionBatch` payloads (Contract 1).
3. Validate bounds: $0.0 \le x_1 < x_2 \le 1.0$; discard corrupt boxes.
4. Support multi-source ingestion: live detector, mock generator, offline JSON.
5. Unit test harness — M2 runs independently from Day 1.

---

## Tasks

- [ ] 1.1: Initialize `services/tracking/` directory and `requirements.txt`.
- [ ] 1.2: Implement Pydantic schemas (`Detection`, `DetectionBatch`) matching Contract 1.
- [ ] 1.3: Author `DetectionInputAdapter` with bounds validation, class filtering, centroid extraction.
- [ ] 1.4: File loader for offline JSON detection playback.
- [ ] 1.5: Unit tests for boundary sanitization, missing frames, empty lists.

---

## Directory Structure
```
services/tracking/
├── configs/
│   ├── tracker_params.yaml
│   └── rules_config.yaml
├── src/
│   ├── adapter.py              # DetectionInputAdapter
│   ├── tracker.py              # ByteTrack wrapper
│   ├── track_manager.py        # Track lifecycle
│   ├── rules/                  # Rule implementations
│   └── utils/
│       ├── geometry.py         # PIP, IoU, centroids
│       └── temporal.py         # Dwell timers, cooldowns
├── tests/
└── experiments/
```

---

## Acceptance Criteria

- [ ] Adapter accepts valid `DetectionBatch`, rejects out-of-bounds coordinates.
- [ ] Ingests mock generator output with zero errors across 300 frames.
- [ ] All unit tests pass without M1 deep learning packages installed.

---

## Done When

`DetectionInputAdapter` processes all three input sources (live, mock, JSON) with passing tests.
