# Phase 14: M2 Final Integration Handoff

**Track:** M2 — Tracking / Rules
**Depends on:** Phase 12 (engine), Phase 13 (testing)
**Unblocks:** M4 pipeline runner integration

---

## Purpose

Package M2 as a turnkey subsystem for M4's `pipeline_runner.py`. Deliver a clean factory interface, document known limitations, and formally hand off to M4.

---

## Objectives

1. Create `TrackingRuleFactory` — single entry point returning a configured `RuleEngine`.
2. Ensure thread-safe execution for M4's threaded pipeline.
3. Document camera-specific limitations and tuning guidance.
4. Deliver `generate_mock_violation()` for M4 parallel testing.

---

## Tasks

- [ ] 14.1: Implement `TrackingRuleFactory.create(config) → RuleEngine`.
- [ ] 14.2: Verify thread-safety (no shared mutable state across camera instances).
- [ ] 14.3: Author `M2_LIMITATIONS.md` documenting known tracking edge cases.
- [ ] 14.4: Deliver `generate_mock_violation()` as standalone utility.
- [ ] 14.5: Formal handoff review with M4 (Vaibhav).

---

## Deliverables

1. `TrackingRuleFactory` with clean API.
2. `generate_mock_violation()` utility.
3. `M2_LIMITATIONS.md` (known edge cases, tuning parameters).
4. Updated `requirements.txt`.

---

## Acceptance Criteria

- [ ] M4 can instantiate M2 via `TrackingRuleFactory.create(config)` with zero M2-internal imports.
- [ ] Processing is thread-safe for multi-camera scenarios.
- [ ] `generate_mock_violation()` produces valid Contract 5 events.
- [ ] Handoff review completed and documented.

---

## Done When

M4 successfully integrates M2 via factory interface in `pipeline_runner.py`.
