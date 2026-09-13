# Phase 05: Restricted-Zone Entry Rule (Milestone 1 Core)

**Track:** M2 — Tracking / Rules
**Depends on:** Phase 02 (ByteTrack), Phase 04 (PIP, dwell timers)
**Unblocks:** Phase 06 (E2E integration), Milestone 1

---

## Purpose

Build the first complete rule: **Restricted-Area Entry (`RESTRICTED_AREA`)**. Violations must not trigger from brief doorway passes — only sustained unauthorized presence.

---

## Objectives

1. Implement `RestrictedZoneRule` inheriting from `BaseRule`.
2. Evaluate person tracks against polygonal zones using bottom-center foot-point.
3. Trigger only when dwell ≥ $\tau_{\text{dwell}}$ (default 2.0s).
4. Emit `PotentialViolationPayload` with UUIDv4, PTS, zone ID, `PENDING_REVIEW`.
5. 30s cooldown per `(track_id, zone_id)`.

---

## Tasks

- [ ] 5.1: Define abstract `BaseRule` in `src/rules/base_rule.py`.
- [ ] 5.2: Implement `RestrictedZoneRule` in `src/rules/restricted_zone.py`.
- [ ] 5.3: Foot-point extraction: $\text{foot} = [(x_1+x_2)/2, y_2]$.
- [ ] 5.4: Dwell-time evaluation against threshold.
- [ ] 5.5: Contract 5 `PotentialViolationPayload` construction.
- [ ] 5.6: Unit tests: brief transit (no trigger), persistent stay (trigger), zone exit (reset), cooldown suppression.

---

## Rule State Machine

```
 Track Enters Zone
        │
        ▼
  [ACCUMULATING]
  dwell_time += Δpts
        │
        ├── dwell < 2.0s AND still inside → continue accumulating
        ├── track exits zone → reset to OUTSIDE
        └── dwell ≥ 2.0s → EMIT PotentialViolationPayload
                                    │
                                    ▼
                              [IN_COOLDOWN]
                              30s cooldown
                                    │
                                    └── cooldown expires → OUTSIDE
```

---

## Acceptance Criteria

- [ ] Brief corridor transit (<2s) does NOT trigger.
- [ ] 2.5s persistent stay inside polygon DOES trigger.
- [ ] Second violation within 30s cooldown is suppressed.
- [ ] Output conforms to Contract 5 schema.
- [ ] All unit tests pass.

---

## Done When

`RestrictedZoneRule` correctly triggers on sustained zone occupancy with all edge cases tested.
