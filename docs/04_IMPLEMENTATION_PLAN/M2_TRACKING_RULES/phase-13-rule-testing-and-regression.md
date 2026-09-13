# Phase 13: Rule Engine Stress Testing, False Positive Suppression, and Edge Case Stabilization

## 1. Phase Title
**Phase 13: Comprehensive 24-Scenario Rule Engine Verification, Edge Case Stress Testing, and Regression Suite**

---

## 2. Purpose
The purpose of this phase is to execute an exhaustive, rigorous quality-assurance and regression test suite across the tracking and rule evaluation subsystem. Surveillance rule engines deployed in real-world institutions frequently fail when encountering edge cases: temporary occlusions behind pillars, pedestrians walking along boundaries without crossing, motorcycles carried or parked, rapid light fluctuations, and intermittent missing detections. This phase subjects the tracking and rule engine to 24 distinct synthetic and recorded test scenarios, verifying high precision and zero false-positive runaway triggers.

---

## 3. Objective
1. Implement automated test harness executing all 24 standardized behavioral test cases.
2. Test track ID persistence through synthetic 15-frame occlusions.
3. Test boundary cases: lingering on zone edges, transit crowds ($< 5\text{s}$), unhelmeted pedestrians, and permitted movement directions.
4. Verify debounce and cooldown stability: assert that lingering violators generate exactly one alert per configured cooldown window.
5. Measure and record execution latency, duplicate event rates, and event precision/recall.

---

## 4. Prerequisites
- Phase 12 completed (`RuleEngine` operational with all 6 rules).
- Standardized test fixtures and benchmark clips available.

---

## 5. Dependencies on Previous M2 Phases
- **M2 Phases 01–12:** Complete tracking and rule engine stack.

---

## 6. Dependencies on M1
- Benchmark detection sequences for real-video regression tests.

---

## 7. Dependencies on M4
- Verification of test event ingestion compatibility.

---

## 8. Tasks
- [ ] Task 13.1: Author automated scenario runner `services/tracking/tests/test_scenarios.py`.
- [ ] Task 13.2: Implement 24 explicit scenario test cases covering all 6 rules and edge conditions.
- [ ] Task 13.3: Execute boundary jitter stress test (jittering coordinates $\pm 0.02$ along zone perimeter).
- [ ] Task 13.4: Execute missing-frame resilience test (randomly dropping $10\%$ of detection frames).
- [ ] Task 13.5: Execute concurrent multi-rule stress test (simultaneous restricted-zone entry, phone usage, and crowd gathering).
- [ ] Task 13.6: Compile comprehensive M2 Stability and Verification Report in `ai/experiments/m2_verification_report.md`.

---

## 9. Detailed Implementation Activities

### 9.1 The 24 Standardized Test Scenarios
| ID | Scenario Description | Expected Outcome |
|---|---|---|
| **S01** | Normal pedestrian walking across corridor. | 0 alerts; continuous track ID. |
| **S02** | Student walks into restricted zone and dwells $\ge 2.0\text{s}$. | Exactly 1 `RESTRICTED_AREA` alert. |
| **S03** | Student enters restricted zone and exits after $1.2\text{s}$. | 0 alerts (dwell threshold not met). |
| **S04** | Student brushes against zone perimeter for 2 frames. | 0 alerts (noise suppressed). |
| **S05** | Student remains in restricted zone for 25s continuously. | Exactly 1 alert (30s cooldown active). |
| **S06** | Student leaves zone and re-enters after 35s. | Exactly 2 alerts (cooldown expired). |
| **S07** | Phone detected on desk, no student nearby. | 0 alerts (no person association). |
| **S08** | Student seated with phone for $1.5\text{s}$ then puts away. | 0 alerts (persistence threshold not met). |
| **S09** | Student seated with phone in hand for $\ge 3.0\text{s}$. | Exactly 1 `PHONE_USAGE` alert. |
| **S10** | Passing proctor holds phone near student's waist. | 0 alerts (outside upper-body zone). |
| **S11** | Two-wheeler rider wearing helmet enters gate. | 0 alerts (compliant rider). |
| **S12** | Two-wheeler rider without helmet enters gate ($\ge 1.0\text{s}$).| Exactly 1 `HELMET_VIOLATION` alert. |
| **S13** | Pedestrian walks past gate without helmet. | 0 alerts (not associated with bike). |
| **S14** | Parked stationary motorcycle without rider. | 0 alerts (no rider track). |
| **S15** | Group of 6 students walking through lobby in $2.5\text{s}$. | 0 alerts (transit crowd). |
| **S16** | Group of 6 students lingering in lobby for $\ge 5.0\text{s}$. | Exactly 1 `CROWD_DENSITY` alert. |
| **S17** | Group of 4 students lingering for 10s. | 0 alerts (below threshold of 5). |
| **S18** | Person crosses tripwire in designated violation direction.| Exactly 1 `LINE_CROSSING` alert. |
| **S19** | Person crosses tripwire in permitted reverse direction. | 0 alerts (direction filtered). |
| **S20** | Person walks along line without crossing. | 0 alerts (no intersection). |
| **S21** | Normal pedestrian walking pace in stairwell ($v \approx 0.08$). | 0 alerts (normal movement). |
| **S22** | Student running down stairwell for $\ge 1.0\text{s}$ ($v \ge 0.30$).| Exactly 1 `HIGH_SPEED_MOVEMENT` alert. |
| **S23** | Track occluded behind pillar for 8 frames then reappears.| Same `track_id` preserved; 0 spurious alerts. |
| **S24** | Random $10\%$ frame dropout in video stream. | Kalman filter bridges gaps; rules evaluate cleanly. |

---

## 10. Expected Technical Outputs
- Automated 24-scenario test harness in `services/tracking/tests/test_scenarios.py`.
- Stress test report: `ai/experiments/m2_verification_report.md`.

---

## 11. Inputs
- Synthetic test generators, benchmark video sequences, rule configuration profiles.

---

## 12. Outputs
- Quantified pass/fail test matrix and latency profiles across all 24 scenarios.

---

## 13. Files / Modules / Artifacts Expected to be Created
- `services/tracking/tests/test_scenarios.py`
- `ai/experiments/m2_verification_report.md`

---

## 14. Interface / Handoff Information
- Proves subsystem stability prior to final integration handoff in Phase 14.

---

## 15. Acceptance Criteria
- [ ] All 24 test scenarios pass with $100\%$ expected outcome compliance.
- [ ] Zero unhandled exceptions or memory leaks observed during continuous execution.
- [ ] Duplicate event rate is strictly $0.0\%$ during active cooldown windows.
- [ ] Total rule engine latency remains $< 5.0\text{ms}$ per frame under full 24-scenario load.

---

## 16. Tests
```bash
pytest services/tracking/tests/test_scenarios.py -v
```

---

## 17. Metrics to Measure
- **Scenario Pass Rate:** Exactly 24 / 24 ($100\%$).
- **Peak Memory Usage:** $< 25\text{MB}$ RAM for tracking state.

---

## 18. Parallel Work Possible for M1 / M3 / M4
- **M1:** Assembling final viva demo presentation slides.
- **M3:** Conducting cross-browser visual verification on frontend dashboard.
- **M4:** Finalizing system integration tests and local Docker Compose setup.

---

## 19. What This Phase Unblocks
- **Unblocks Phase 14 (Final M2 Handoff):** Subsystem is formally verified and hardened for final delivery.

---

## 20. Potential Blockers
- **Intermittent ID Switch on Synthetic Edge Case:**
  - *Mitigation:* Tune `match_thresh` in ByteTrack configuration.

---

## 21. Fallback Strategy
- If a secondary rule scenario fails, disable that specific rule in configuration while preserving the core passing rules.

---

## 22. Documentation Required
- Publish complete 24-scenario pass/fail audit in `ai/experiments/m2_verification_report.md`.

---

## 23. Definition of Done
Phase 13 is complete when all 24 scenarios pass automated regression testing and the stability report is signed off.
