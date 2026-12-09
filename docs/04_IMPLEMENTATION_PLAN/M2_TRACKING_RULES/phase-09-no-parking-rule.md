# Phase 09: No-Parking Violation Rule

**Track:** M2 — Tracking / Rules
**Depends on:** Phase 03 (association), Phase 04 (PIP, dwell, velocity)
**Unblocks:** Phase 12 (configurable engine)

---

## Purpose

Implement **Core Rule 4 (LOW/MEDIUM): No-Parking** — detecting unauthorized vehicles parked in designated no-parking zones.

---

## Rule Logic

1. **Spatial:** Vehicle/motorcycle ground-footprint centroid inside no-parking polygon.
2. **Stationary check:** Smoothed velocity `velocity_norm_per_sec` $< 0.05$ (effectively stopped).
3. **Dwell:** Trigger when $T_{\text{dwell}} \ge 5.0$s.
4. **Severity:** LOW (motorcycle) / MEDIUM (vehicle).
5. **Cooldown:** 60s per `(track_id, zone_id)`.

---

## Tasks

- [ ] 9.1: Implement `NoParkingRule` in `src/rules/no_parking_rule.py`.
- [ ] 9.2: Ground-footprint centroid extraction for vehicles.
- [ ] 9.3: Velocity gating to exclude moving traffic.
- [ ] 9.4: 5.0s dwell-time accumulation.
- [ ] 9.5: Contract 5 event emission with `rule_type: "NO_PARKING"`.
- [ ] 9.6: Unit tests: passing vehicle (no trigger), brief stop <5.0s (no trigger), parked ≥5.0s (trigger).

---

## FP Mitigation

- Velocity gating excludes vehicles simply passing through.
- 5.0s dwell threshold filters passenger drop-offs and loading/unloading.
- Zone polygons exclude active roadways.

---

## Acceptance Criteria

- [ ] Moving vehicle passing through zone does NOT trigger.
- [ ] Brief stop (<5.0s) does NOT trigger.
- [ ] Vehicle parked ≥5.0s triggers NO_PARKING event.
- [ ] Output conforms to Contract 5.

---

## Done When

`NoParkingRule` passes all unit tests including traffic filtering edge cases.
