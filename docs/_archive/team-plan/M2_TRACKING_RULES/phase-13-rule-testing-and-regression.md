# Phase 13: Rule Testing and Regression Suite

**Track:** M2 — Tracking / Rules
**Depends on:** Phase 12 (configurable engine)
**Unblocks:** Phase 14 (final handoff)

---

## Purpose

Build a comprehensive automated test suite covering all 4 core rules under realistic and adversarial scenarios. Ensure no regressions when rules are modified or new rules are added.

---

## Test Categories

1. **Per-Rule Functional Tests:** Each rule evaluated in isolation with synthetic track data.
2. **Multi-Rule Concurrent Tests:** All 4 rules active simultaneously — verify no interference.
3. **Occlusion Recovery:** ByteTrack maintains ID through 10-frame occlusion; rule state preserved.
4. **Cooldown Deduplication:** No duplicate alerts within cooldown window.
5. **False Positive Stress Tests:** Negative footage (empty corridors, normal traffic) → zero false alerts.
6. **Tracking Metrics:** MOTA, IDF1 on synthetic sequences.

---

## Tasks

- [ ] 13.1: Author per-rule test fixtures with known ground truth.
- [ ] 13.2: Multi-rule concurrent execution tests.
- [ ] 13.3: Occlusion recovery scenario tests.
- [ ] 13.4: Cooldown deduplication tests.
- [ ] 13.5: Negative footage stress tests (target: 0 false positives on 5-minute empty corridor).
- [ ] 13.6: Track identity switching regression tests.

---

## Acceptance Criteria

- [ ] All 4 core rules pass functional tests with ≥95% accuracy.
- [ ] Zero false positives on negative test footage.
- [ ] Occlusion recovery: track ID consistent across 10-frame gap.
- [ ] No duplicate alerts within cooldown window.
- [ ] Full test suite runs in <60s.

---

## Done When

Comprehensive regression suite passes on all 4 core rules with zero FP on negative footage.
