# Phase 11 — Statistics and Dashboard APIs

**Document ID:** `M4-PHASE-11`  
**Track:** M4 — Integration / Backend / System Engineer (Vaibhav)
**Estimated Duration:** Days 37–40 (Stage 7 Master Timeline)  
**Deliverables:** Aggregated statistics endpoint (`GET /statistics/overview`), optimized SQL aggregation queries, multi-criteria group-by metrics, and caching layer.

---

## 1. Phase Objective
Implement the statistical aggregation service and KPI endpoints adhering to `BACKEND_API_SPEC.md` Section 7.1. This phase creates optimized SQL queries calculating executive dashboard metrics (total violations recorded, pending reviews, confirmed incidents, dismissed false alarms, incident breakdowns by rule category, and camera hotspot rankings) to provide instant situational awareness to campus leadership without requiring client-side computation.

---

## 2. Why This Phase Exists
Surveillance systems generate large volumes of time-series event records. If the frontend were forced to download every individual incident row to compute aggregate metrics, client browsers would suffer latency and memory exhaustion. Phase 11 guarantees:
- High performance: Database-level aggregation using `COUNT` and `GROUP BY` returns metrics in under 50ms.
- True representation: All KPI counts reflect actual persisted database state, eliminating fake or fabricated numbers.
- Frontend alignment: Matches the exact JSON structure expected by M3's Main Dashboard (Phase 04) and Analytics view (Phase 09).

---

## 3. Prerequisites
- Completion of Phase 03 (Database Implementation) and Phase 04 (API Layer).
- Statistics contracts in [Backend API Specification (`BACKEND_API_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md) Section 7.1.

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** None directly.
- **M2 Dependency (Tracking & Rule Engine):** None directly.
- **M3 Dependency (Frontend / Dashboard):** Consumes `GET /statistics/overview`.
- **External & System Dependencies:** SQLAlchemy 2.0 SQL aggregation functions.

---

## 5. Inputs
- Query parameters: optional `from_date` and `to_date` filters.
- Expected response schema from `BACKEND_API_SPEC.md` Section 7.1:
  ```json
  {
    "total_violations_recorded": 142,
    "pending_review_count": 8,
    "confirmed_count": 118,
    "dismissed_count": 16,
    "violations_by_rule_type": {
      "RESTRICTED_AREA": 62,
      "HELMET_VIOLATION": 44,
      "PHONE_USAGE": 26,
      "HIGH_SPEED_MOVEMENT": 10
    },
    "violations_by_camera": {
      "CAM_CORRIDOR_01": 72,
      "CAM_GATE_01": 44,
      "CAM_EXAM_01": 26
    }
  }
  ```

---

## 6. Detailed Implementation Tasks

### 6.1 Optimized SQL Aggregation Queries (`app/services/stats_service.py`)
Implement high-performance aggregation logic using SQLAlchemy functions:
```python
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.violation import Violation

class StatisticsService:
    @staticmethod
    def get_overview_statistics(db: Session) -> dict:
        # Total counts
        total_count = db.query(func.count(Violation.violation_id)).scalar() or 0
        pending_count = db.query(func.count(Violation.violation_id)).filter(Violation.review_status == "PENDING_REVIEW").scalar() or 0
        confirmed_count = db.query(func.count(Violation.violation_id)).filter(Violation.review_status == "CONFIRMED").scalar() or 0
        dismissed_count = db.query(func.count(Violation.violation_id)).filter(Violation.review_status == "DISMISSED").scalar() or 0

        # Breakdown by rule type
        rule_breakdown = (
            db.query(Violation.rule_type, func.count(Violation.violation_id))
            .group_by(Violation.rule_type)
            .all()
        )
        violations_by_rule_type = {rule: count for rule, count in rule_breakdown}

        # Breakdown by camera
        camera_breakdown = (
            db.query(Violation.camera_id, func.count(Violation.violation_id))
            .group_by(Violation.camera_id)
            .all()
        )
        violations_by_camera = {cam: count for cam, count in camera_breakdown}

        return {
            "total_violations_recorded": total_count,
            "pending_review_count": pending_count,
            "confirmed_count": confirmed_count,
            "dismissed_count": dismissed_count,
            "violations_by_rule_type": violations_by_rule_type,
            "violations_by_camera": violations_by_camera,
        }
```

### 6.2 Endpoint Implementation (`app/api/v1/endpoints/statistics.py`)
- `GET /api/v1/statistics/overview`:
  - Protected by `require_faculty` (accessible to all authenticated staff).
  - Returns `OverviewStatisticsResponse` schema matching specification.
- Short-lived in-memory caching: Caches response for 5 seconds to prevent database load spikes if multiple proctors open dashboards simultaneously.

---

## 7. Expected Technical Outputs
1. Optimized database aggregation service returning KPI metrics.
2. `GET /statistics/overview` endpoint matching `BACKEND_API_SPEC.md` Section 7.1.
3. Rapid query response times ($\le 50\text{ms}$).
4. Zero-count fallback handling when database contains no records.

---

## 8. Files, Modules, and Components Created or Modified
- `backend/app/services/stats_service.py`
- `backend/app/api/v1/endpoints/statistics.py`
- `backend/app/schemas/statistics.py`
- `backend/tests/api/test_statistics.py`

---

## 9. Data and API Requirements
- `GET /api/v1/statistics/overview`

---

## 10. Integration Points
- Upstream: Queries `violations` table populated by Phase 08.
- Downstream: Powers M3 Main Dashboard (Phase 04) and Analytics Reports (Phase 09).

---

## 11. Acceptance Criteria
- [ ] `GET /api/v1/statistics/overview` returns HTTP 200 with all 6 required fields.
- [ ] Sum of `confirmed_count`, `dismissed_count`, and `pending_review_count` equals `total_violations_recorded`.
- [ ] When no violations exist, endpoint returns zeroes and empty dictionaries without throwing exceptions.
- [ ] Response executes in under 50ms against 5,000 seeded database records.

---

## 12. Tests and Verification
- Execute `pytest tests/api/test_statistics.py` testing calculation accuracy against known test database fixtures.

---

## 13. Parallel Work Possible with Other Members
- M3 connects dashboard KPI cards to live `/statistics/overview` endpoint.
- M4 continues with module integration in Phase 12.

---

## 14. What This Phase Unblocks
- Unblocks Phase 13 (M3 Frontend Integration) and Phase 14 (Vertical Slice Demonstration).

---

## 15. Potential Blockers and Failure Modes
- Slow `GROUP BY` queries if indexes are missing (Mitigation: Verified index `idx_violations_status_time` from Phase 03).

---

## 16. Fallback Approach If Dependencies Are Unavailable
Not applicable. SQL queries execute against standard SQLite/PostgreSQL tables.

---

## 17. Documentation Requirements
- Document statistics fields and aggregation methodology in `backend/README.md`.
