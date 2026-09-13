# Definition of Done (DoD) & Quality Standards

**Integration Lead:** Vaibhav — M4

---

## Core Principle

> "Code written" ≠ "Work completed."

```
"CODE WRITTEN" (Local Progress)         "WORK COMPLETED" (Production Done)
─ Logic drafted locally                  ─ Merged via approved PR
─ Runs on developer's machine only       ─ Tests pass with zero regressions
─ Untested edge cases                    ─ Conforms to interface contracts
─ Contracts unverified                   ─ Downstream integration verified
```

---

## Universal DoD Checklist (All Tracks)

Every PR must satisfy ALL of the following before merging to `develop`:

- [ ] **Code compiles/runs** without errors or warnings.
- [ ] **Unit tests pass** — zero failures, zero regressions.
- [ ] **Interface contract compliance** — output matches Pydantic schemas from `module-interface-contract.md`.
- [ ] **Peer review** — at least 1 teammate has reviewed and approved.
- [ ] **Documentation updated** — docstrings, README changes, config comments.
- [ ] **No hardcoded secrets** — API keys, passwords, absolute paths.
- [ ] **Branch up-to-date** — rebased on latest `develop` before merge.

---

## Track-Specific DoD Additions

### M1 (AI / Detection)
- [ ] Coordinate outputs in [0.0, 1.0] — verified by assertion.
- [ ] Deterministic seed produces identical outputs across 2 runs.
- [ ] `DetectionBatch` Pydantic validation passes.
- [ ] Latency documented (ms per frame).

### M2 (Tracking / Rules)
- [ ] No YOLO/PyTorch imports in M2 codebase.
- [ ] `PotentialViolationPayload` conforms to Contract 5.
- [ ] Track ID consistency verified across 300-frame test.
- [ ] Cooldown deduplication unit tested.

### M3 (Frontend)
- [ ] `npm run build` produces zero warnings.
- [ ] All views render in dark mode without overflow.
- [ ] Mock ↔ live API toggle works via env variable.
- [ ] Interactive elements have unique `data-testid`.

### M4 (Backend / Integration)
- [ ] API endpoints return correct HTTP status codes.
- [ ] DB operations use WAL mode — verified.
- [ ] WebSocket messages conform to Contract 6 schema.
- [ ] Evidence files are valid (JPEG renders, H.264 plays).

---

## Milestone-Level DoD

A milestone is "Done" when:
1. All assigned track phases are individually "Done."
2. Cross-track integration demo runs end-to-end.
3. No critical or high-priority bugs remain open.
4. Documentation reflects current system state.

---

## References
- [Module Interface Contract](../02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md)
- [Git Workflow](git-workflow.md)
- [Task Tracking](task-tracking.md)
