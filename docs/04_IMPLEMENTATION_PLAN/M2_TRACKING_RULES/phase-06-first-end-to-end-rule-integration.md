# Phase 06: First End-to-End Rule Pipeline Integration

**Track:** M2 — Tracking / Rules
**Depends on:** Phase 05 (Restricted-Zone Rule), M1 Phase 04/07 (DetectionAdapter)
**Unblocks:** Milestone 1 (Vertical Slice 1)

---

## Purpose

Prove the complete M1→M2 pipeline on recorded video: frame decode → YOLO detection → ByteTrack tracking → restricted-zone rule → `PotentialViolationPayload` emission. This is the M2 contribution to Milestone 1.

---

## Objectives

1. Connect M1's `DetectionAdapter` output directly to M2's `DetectionInputAdapter`.
2. Process `corridor_test_01.mp4` end-to-end with live person tracking.
3. Configure a test polygon (server room doorway) and verify dwell-time triggering.
4. Emit valid Contract 5 events to M4's ingestion queue.
5. Verify ≥15 FPS sustained throughput.

---

## Tasks

- [ ] 6.1: Wire M1 detector → M2 adapter → ByteTrack → RestrictedZoneRule.
- [ ] 6.2: Configure test polygon for benchmark video.
- [ ] 6.3: Run on `corridor_test_01.mp4` — verify violation triggers.
- [ ] 6.4: Validate emitted events against Contract 5 schema.
- [ ] 6.5: Profile FPS and track consistency.
- [ ] 6.6: Document integration results and known limitations.

---

## Acceptance Criteria

- [ ] Person entering restricted zone for ≥2.0s generates a valid event.
- [ ] Brief transit (<2s) does not generate false alerts.
- [ ] Zero Contract 5 schema validation errors.
- [ ] Sustained ≥15 FPS on test hardware.
- [ ] M4 can successfully ingest the emitted events.

---

## Done When

End-to-end recorded video pipeline produces correct violation events; M4 integration confirmed.
