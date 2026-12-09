# Phase 12: Configurable Rule Engine Orchestrator

**Track:** M2 — Tracking / Rules
**Depends on:** Phase 05–09 (all core rules implemented)
**Unblocks:** Phase 13 (testing), Phase 14 (final handoff)

---

## Purpose

Build the master `RuleEngine` orchestrator that dynamically loads, configures, and executes all active rules per camera. Supports runtime parameter hot-reloading from M4's database configuration.

---

## Objectives

1. Implement `RuleEngine` with modular rule registry pattern.
2. Load active rules from `RuleEngineConfig` (M4 database or static JSON fallback).
3. Execute all enabled rules per frame, collecting emitted events.
4. Support dynamic parameter updates (new zones, threshold changes) without restart.
5. Provide `BaseRule` interface for future rule extensions.

---

## Tasks

- [ ] 12.1: Implement `RuleEngine` in `src/rules/engine.py`.
- [ ] 12.2: Implement rule registry with `register_rule()` / `get_active_rules()`.
- [ ] 12.3: Implement config loader supporting both Pydantic models and static JSON.
- [ ] 12.4: Per-camera rule execution loop.
- [ ] 12.5: Hot-reload mechanism for zone coordinate updates.
- [ ] 12.6: Unit tests for multi-rule simultaneous execution.

---

## Acceptance Criteria

- [ ] Engine loads and executes all 4 core rules simultaneously.
- [ ] Disabling a rule via config stops its evaluation.
- [ ] Zone coordinate updates take effect without restart.
- [ ] Output is a list of `PotentialViolationEvent` events per frame.

---

## Done When

`RuleEngine` orchestrates all 4 rules with dynamic config loading and all tests passing.
