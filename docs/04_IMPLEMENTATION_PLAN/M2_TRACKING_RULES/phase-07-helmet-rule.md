# Phase 07: Helmet Violation Rule

**Track:** M2 — Tracking / Rules
**Depends on:** Phase 03 (association), Phase 04 (spatial/temporal)
**Unblocks:** Phase 10 (configurable engine)

---

## Purpose

Implement **Core Rule 2 (HIGH): Helmet Violation** — detecting motorcycle riders without helmets on campus.

---

## Rule Logic

1. **Association:** Person-motorcycle IoU ≥ 0.35 sustained over ≥10 frames → classify as "rider."
2. **Head region:** Top 25% of rider bounding box.
3. **Helmet check:** If no `helmet` detection overlaps head region in ≥80% of frames over ≥1.0s → trigger.
4. **Severity:** HIGH.
5. **Cooldown:** 30s per `(track_id, camera_id)`.

---

## Tasks

- [ ] 7.1: Implement `HelmetViolationRule` in `src/rules/helmet_rule.py`.
- [ ] 7.2: Person↔motorcycle association with multi-frame persistence.
- [ ] 7.3: Head-region helmet absence check.
- [ ] 7.4: Temporal persistence verification (≥1.0s).
- [ ] 7.5: Contract 5 event emission with `rule_type: "HELMET_VIOLATION"`.
- [ ] 7.6: Unit tests: rider with helmet (no trigger), rider without helmet (trigger), pedestrian near motorcycle (no trigger).

---

## FP Mitigation

- Multi-frame persistence rejects momentary detection drops.
- Pedestrians walking near parked motorcycles are excluded (IoU too low over time).
- Turbans/hoodies: M1 Phase 08 expands negative training samples.

---

## Acceptance Criteria

- [ ] Rider without helmet for ≥1.0s triggers HELMET_VIOLATION event.
- [ ] Rider with helmet does NOT trigger.
- [ ] Pedestrian near parked motorcycle does NOT trigger.
- [ ] Output conforms to Contract 5.

---

## Done When

`HelmetViolationRule` passes all unit tests including FP edge cases.
