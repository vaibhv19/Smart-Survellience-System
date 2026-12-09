# Phase 08: Smoking Violation Rule

**Track:** M2 — Tracking / Rules
**Depends on:** Phase 03 (association), Phase 04 (temporal features)
**Unblocks:** Phase 12 (configurable engine)

---

## Purpose

Implement **Core Rule 1 (HIGH): Smoking** — detecting students smoking on campus using spatial association and temporal persistence.

---

## Rule Logic

1. **Association:** `smoking_cue` centroid in upper 60% of `person` bounding box, highest IoU wins (≥0.30).
2. **Temporal:** Temporal persistence — ≥3.0s (e.g., 60 out of 90 frames at 30 FPS).
3. **Severity:** HIGH.
4. **Cooldown:** 45s per `(track_id, camera_id)`.

---

## Tasks

- [ ] 8.1: Implement `SmokingRule` in `src/rules/smoking_rule.py`.
- [ ] 8.2: Person↔smoking_cue upper-body region association.
- [ ] 8.3: $M$-of-$N$ sliding window counter.
- [ ] 8.4: Contract 5 event emission with `rule_type: "SMOKING"`.
- [ ] 8.5: Unit tests: sustained smoking (trigger), brief eating gesture (no trigger), smoking cue on ground (no trigger).

---

## FP Mitigation

- $M$-of-$N$ persistence rejects eating, drinking, hand-to-face gestures (typically <5 frames).
- Ground-level cue filtering: only cues in upper 60% of person box qualify.
- Mandatory human review for all flagged incidents.

---

## Acceptance Criteria

- [ ] Person with smoking cue for ≥3.0s (60/90 frames) triggers SMOKING event.
- [ ] Brief hand gesture (3 frames) does NOT trigger.
- [ ] Smoking cue on ground near person does NOT trigger.
- [ ] Output conforms to Contract 5.

---

## Done When

`SmokingRule` passes all unit tests including FP edge cases.
