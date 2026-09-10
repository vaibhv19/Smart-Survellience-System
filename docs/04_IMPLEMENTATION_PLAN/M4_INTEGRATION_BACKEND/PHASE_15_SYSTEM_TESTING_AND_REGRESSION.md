# Phase 15 — System Testing and Regression

**Document ID:** `M4-PHASE-15`  
**Track:** M4 — Integration / Backend / System Engineer (Vaibhav)
**Estimated Duration:** Days 51–53 (Stage 9 Master Timeline)  
**Deliverables:** Comprehensive multi-category automated test suite (Unit, API, Database, RBAC, M1/M2, Evidence, E2E, Error Recovery), multi-rule regression test matrix across all 6 campus rules, and edge-case stress verification.

---

## 1. Phase Objective
Establish and execute a comprehensive system testing and regression verification suite across the integrated surveillance platform. This phase validates system resilience under adverse operating conditions (occlusion, multi-person crowds, low-light video, camera disconnects, database restarts, malformed events, unauthorized access), verifies rule behavior across all 6 supported campus rules, and measures actual operational performance metrics.

---

## 2. Why This Phase Exists
A surveillance system operating in a school or college must handle real-world edge cases without crashing, corrupting data, or generating excessive false alarms. Single-scenario testing is insufficient. Phase 15 guarantees:
- High reliability: The system recovers gracefully from stream drops, invalid inputs, and network interruptions.
- Multi-rule validation: Validates that expanding beyond the vertical slice to Helmet Violation, Phone Usage, High-Speed Running, Crowd Gathering, and Line Crossing rules does not break existing features.
- Empirically measured metrics: Documents actual measured FPS, latency, and throughput without inventing unverified numbers.
- Ethical presentation: Movement violations are tested strictly under non-punitive terminology (*"unusually high movement detected / possible running event"* rather than uncalibrated km/h physical speeds).

---

## 3. Prerequisites
- Completion of Phase 14 (End-to-End Vertical Slice Integration).
- All 6 rule implementations available in M2.
- Pytest testing harness configured.

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** Detection accuracy on test video sequences.
- **M2 Dependency (Tracking & Rule Engine):** Multi-rule evaluation logic.
- **M3 Dependency (Frontend / Dashboard):** UI stability under load.
- **External & System Dependencies:** `pytest`, `pytest-asyncio`, `httpx`.

---

## 5. Inputs
- Comprehensive test video suite (`data/videos/`):
  - `corridor_test_01.mp4`: Single person entering restricted zone.
  - `corridor_normal_01.mp4`: Persons walking through corridor without entering zone (Negative Test).
  - `gate_helmet_01.mp4`: Motorcycle rider with and without helmet.
  - `exam_phone_01.mp4`: Student holding phone in exam room.
  - `corridor_crowd_01.mp4`: 6 persons gathering in group $>10$ seconds.
  - `corridor_tripwire_01.mp4`: Person crossing virtual boundary line.
  - `corridor_running_01.mp4`: Person running at high speed through corridor.

---

## 6. Detailed Implementation Tasks

### 6.1 Multi-Category Test Suite Architecture
Structure test suites under `backend/tests/`:
```
tests/
├── unit/
│   ├── test_config.py
│   ├── test_security.py
│   ├── test_models.py
│   └── test_deduplication.py
├── api/
│   ├── test_auth.py
│   ├── test_cameras.py
│   ├── test_violations.py
│   ├── test_rules.py
│   ├── test_evidence.py
│   └── test_statistics.py
├── integration/
│   ├── test_m1_m2_pipeline.py
│   ├── test_m3_integration.py
│   └── test_end_to_end_vertical_slice.py
└── regression/
    ├── test_rule_matrix.py
    └── test_fault_tolerance.py
```

### 6.2 Multi-Rule Regression Test Matrix (`tests/regression/test_rule_matrix.py`)
1. **Normal Walking Test:** Normal pedestrian movement generates zero restricted-zone violations.
2. **Restricted Zone Entry Test (`RESTRICTED_AREA`):** Crossing polygon and remaining $>2$ seconds generates a potential violation event.
3. **Helmet Compliance Test (`HELMET_VIOLATION`):** Rider without helmet triggers violation; rider wearing helmet generates no violation.
4. **Phone Usage Test (`PHONE_USAGE`):** Entity holding phone in restricted exam zone triggers violation.
5. **Crowd Gathering Test (`CROWD_GATHERING`):** 5+ persons gathering within proximity threshold for $>10\text{s}$ triggers crowd event.
6. **Virtual Tripwire Test (`LINE_CROSSING`):** Crossing directional tripwire triggers boundary crossing event.
7. **Movement Velocity Test (`HIGH_SPEED_MOVEMENT`):** Unusually rapid pixel displacement triggers event, labeled strictly as *"unusually high movement detected / possible running event"* without claiming calibrated physical km/h speed.

### 6.3 Edge-Case & Fault Tolerance Tests (`tests/regression/test_fault_tolerance.py`)
- **Camera Stream Disconnect:** Kill video source; verify pipeline worker logs warning, enters reconnect loop, and resumes when source is restored without crashing API.
- **Database Temporary Disconnect:** Inject database lock; verify worker queues events in-memory and writes them upon database recovery.
- **Malformed Event Payload:** Submit corrupted Contract 5 event (missing fields); verify validation rejection with zero database corruption.
- **Unauthorized API Requests:** Attempt calling protected endpoints with forged, expired, or missing tokens; verify HTTP 401/403.
- **Duplicate Event Flooding:** Send 50 identical events within 1 second; verify deduplication filter persists only 1 record.

### 6.4 Performance Metric Measurement Protocol
Execute 10-minute continuous pipeline run and record actual metrics:
- Average processing FPS across active cameras.
- Average M1 inference latency (ms).
- Average M2 tracking and rule evaluation latency (ms).
- Average event-to-database persistence time (ms).
- Average evidence clip generation time (seconds).
- Average API query response time (ms).

---

## 7. Expected Technical Outputs
1. Automated test suite covering all 10 testing categories with $>85\%$ pass rate.
2. Verified regression matrix covering all 6 campus surveillance rules.
3. Verified error recovery and fault tolerance under simulated hardware disruptions.
4. Empirically measured performance telemetry log.

---

## 8. Files, Modules, and Components Created or Modified
- `backend/tests/regression/test_rule_matrix.py`
- `backend/tests/regression/test_fault_tolerance.py`
- `backend/tests/conftest.py`

---

## 9. Data and API Requirements
- Requires test video assets in `data/videos/`.

---

## 10. Integration Points
- Validates the complete system integration across M1, M2, M3, and M4.

---

## 11. Acceptance Criteria
- [ ] All unit, API, and integration test suites pass (`pytest tests/`).
- [ ] Negative test on normal walking footage produces zero false violations.
- [ ] Edge-case test verifies that camera disconnects do not crash the FastAPI server.
- [ ] Deduplication filter successfully blocks rapid duplicate violation events.
- [ ] Movement violation test verifies that output is labeled as *"unusually high movement detected / possible running event"*.
- [ ] No unhandled database transaction rollbacks or leaked file handles occur during continuous runs.

---

## 12. Tests and Verification
- Run `pytest tests/ -v` and inspect terminal test summary.
- Run `pytest --durations=10` to identify slow-running test suites.

---

## 13. Parallel Work Possible with Other Members
- M1/M2/M3 assist in analyzing test failure logs and refining module parameters.

---

## 14. What This Phase Unblocks
- Unblocks Phase 16 (Deployment & Demo Setup).

---

## 15. Potential Blockers and Failure Modes
- Test video file sizes causing slow git clones (Mitigation: Store test videos locally or in external storage; track only hash metadata).

---

## 16. Fallback Approach If Dependencies Are Unavailable
If video files are missing, synthetic NumPy frame generators provide continuous frame feeds for fault tolerance testing.

---

## 17. Documentation Requirements
- Document test commands, test matrix, and measured performance metrics in `backend/README.md`.
