# Core Violation Scope Change & Reconciliation Audit

**Author:** Vaibhav — M4

---

## Executive Summary

The core violation scope has been officially frozen to **exactly four** high-impact safety and compliance violations.

### The Four Core Violations

| # | Violation | Enum | Severity | Target Classes | Spatial Heuristic | Persistence |
|---|---|---|---|---|---|---|
| 1 | **Smoking** | `SMOKING` | HIGH | `person`, `smoking_cue` | Cue in upper 40% of person box | M-of-N: ≥12/20 frames |
| 2 | **Helmet Violation** | `HELMET_VIOLATION` | HIGH | `person`, `helmet`, `motorcycle` | Rider↔motorcycle IoU, helmet absence in top 25% | ≥1.0s (30 frames) |
| 3 | **Restricted-Area Entry** | `RESTRICTED_AREA` | MEDIUM | `person` | Foot-point $[(x_1+x_2)/2, y_2]$ in polygon | Dwell ≥2.0s |
| 4 | **No-Parking** | `NO_PARKING` | LOW/MEDIUM | `vehicle`, `motorcycle` | Ground footprint in zone polygon, velocity <0.05 | Dwell ≥10.0s |

### Decommissioned from Core Scope

- **Phone Usage** (`PHONE_USAGE`) — Optional future extension only.
- **Crowd Gathering** (`CROWD_GATHERING`) — Optional future extension only.

---

## Cross-System Reconciliation

All of the following are aligned to the 4-rule scope:

| System Component | Status |
|---|---|
| M1 detection classes (`person`, `helmet`, `motorcycle`, `vehicle`, `smoking_cue`) | ✅ Aligned |
| M2 rule implementations (4 core + configurable engine) | ✅ Aligned |
| M2 entity associations (`PERSON_SMOKING_CUE`, `RIDER_MOTORCYCLE_HELMET`, `VEHICLE_PARKING_ZONE`) | ✅ Aligned |
| M3 UI severity badges and rule type filters | ✅ Aligned |
| M4 database `rule_type` enum values | ✅ Aligned |
| M4 backend API `rule_type` filter options | ✅ Aligned |
| Module Interface Contract (Contracts 1–8) | ✅ Aligned |
| Master Timeline milestones | ✅ Aligned |

---

## Impact on Each Track

### M1 (AI / Detection)
- 5 detection classes remain unchanged.
- No training pipeline changes required.

### M2 (Tracking / Rules)
- 4 core rule implementations.
- Deprecated phases (phone_usage, crowd_detection, line_crossing, movement) are optional extensions.
- `BaseRule` abstraction supports future rule additions without core changes.

### M3 (Frontend)
- Severity badges cover: HIGH (red), MEDIUM (orange), LOW (yellow).
- Rule type filter dropdown: 4 values.
- Analytics charts: 4 rule categories.

### M4 (Backend)
- Database `rule_type` column: 4 enum values.
- API filter parameters: 4 rule types.
- Statistics aggregation: 4 categories.

---

## References
- [PRD](../01_PROJECT_PLANNING/prd.md)
- [Module Interface Contract](../02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md)
- [AI Tracking Rules Spec](../02_TECHNICAL_SPECIFICATIONS/ai-tracking-rules-spec.md)
- [ADR-010: Four Core Violations](technical-decision-log.md)
