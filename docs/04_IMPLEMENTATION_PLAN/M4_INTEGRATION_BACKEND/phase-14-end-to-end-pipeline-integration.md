# Phase 14: End-to-End Pipeline Integration

**Track:** M4 — Integration / Backend (Vaibhav)
**Depends on:** Phase 12 (M1/M2 integration), M2 Phase 14 (handoff)

---

## Purpose
Assemble `pipeline_runner.py` — the master script wiring video decode → M1 detection → M2 tracking/rules → frame buffer → M4 persistence → WebSocket alerts.

## Tasks
- [ ] 14.1: Implement `pipeline_runner.py` in `services/pipeline/`.
- [ ] 14.2: Wire: VideoReader → M1 `DetectionAdapter` → M2 `RuleEngine` → ViolationIngestionService.
- [ ] 14.3: Thread-safe frame buffer for evidence extraction.
- [ ] 14.4: Multi-camera support (sequential or threaded).
- [ ] 14.5: Graceful shutdown on keyboard interrupt.
- [ ] 14.6: Run on benchmark video end-to-end.

## Acceptance Criteria
- [ ] Pipeline processes benchmark MP4 generating violations, evidence, and WebSocket alerts.
- [ ] All components communicate via defined contracts.
- [ ] No memory leaks during 10-minute continuous run.
- [ ] Graceful shutdown releases all resources.

## Done When
`pipeline_runner.py` processes video end-to-end producing DB records, evidence files, and live alerts.
