# Phase 10 — Rule Configuration Backend

**Document ID:** `M4-PHASE-10`  
**Track:** M4 — Integration / Backend / System Engineer (Vaibhav)
**Estimated Duration:** Days 33–36 (Stage 6 Master Timeline)  
**Deliverables:** Rule configuration persistence endpoints (`GET /rules`, `POST /rules/zones`), polygon vertex normalization validation, parameter range enforcement across all 6 rules, and runtime rule engine synchronization.

---

## 1. Phase Objective
Implement the backend rule configuration management layer and persistence endpoints adhering to `AI_TRACKING_RULES_SPEC.md` and `BACKEND_API_SPEC.md` Section 6. This phase validates and stores configurable parameters for all 6 campus surveillance rules (`RESTRICTED_AREA`, `HELMET_VIOLATION`, `PHONE_USAGE`, `HIGH_SPEED_MOVEMENT`, `CROWD_GATHERING`, `LINE_CROSSING`), validates scale-invariant polygon coordinates `[0.0, 1.0]`, restricts modifications to authenticated `ADMIN` users, and updates in-memory rule engine instances at runtime without restarting the application.

---

## 2. Why This Phase Exists
Different campus zones have different safety policies: an entrance gate enforces helmet rules, a computer laboratory restricts access during exam hours, and a main corridor monitors high-speed running. Hard-coding rule parameters in source code prevents dynamic campus administration. Phase 10 guarantees:
- Secure, validated persistence: Polygon vertices are strictly validated as valid normalized polygons (at least 3 vertices, coordinates within $[0.0, 1.0]$).
- Full 6-rule support: Backend accommodates spatial and non-spatial rule parameters alike.
- Role protection: Only authenticated users with `ADMIN` privileges can configure or alter campus safety rules.
- Hot-reload synchronization: When an administrator saves a new restricted zone in the frontend, the backend updates the active rule engine configuration in memory immediately.

---

## 3. Prerequisites
- Completion of Phase 03 (Database Implementation), Phase 04 (API Layer), and Phase 05 (Authentication & RBAC).
- Rule specifications from [AI Tracking Rules Specification (`AI_TRACKING_RULES_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/AI_TRACKING_RULES_SPEC.md).

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** Target class labels (`person`, `motorcycle`, `phone`).
- **M2 Dependency (Tracking & Rule Engine):** Ingests updated rule parameters into `RuleEngine` instances.
- **M3 Dependency (Frontend / Dashboard):** Consumes `GET /rules` and dispatches `POST /rules/zones`.
- **External & System Dependencies:** FastAPI, Pydantic v2, SQLAlchemy 2.0.

---

## 5. Inputs
- Zone configuration payload from `BACKEND_API_SPEC.md` Section 6.2:
  ```json
  {
    "rule_id": "RC_SERVER_ROOM_01",
    "camera_id": "CAM_CORRIDOR_01",
    "rule_type": "RESTRICTED_AREA",
    "target_class": "person",
    "geometry": {
      "type": "POLYGON",
      "vertices_normalized": [
        [0.30, 0.20],
        [0.55, 0.20],
        [0.55, 0.80],
        [0.30, 0.80]
      ]
    },
    "parameters": {
      "dwell_time_seconds": 2.0,
      "cooldown_seconds": 30.0,
      "severity": "HIGH"
    },
    "is_enabled": true
  }
  ```

---

## 6. Detailed Implementation Tasks

### 6.1 Rule Validation DTOs (`app/schemas/rule.py`)
Implement strict Pydantic validation supporting all 6 campus rules:
```python
from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Dict, Any

class GeometrySchema(BaseModel):
    type: str = Field(..., pattern="^(POLYGON|TRIPWIRE)$")
    vertices_normalized: List[List[float]]

    @field_validator("vertices_normalized")
    def validate_vertices(cls, v, values):
        if len(v) < 3:
            raise ValueError("Polygon geometry must contain at least 3 vertices.")
        for pt in v:
            if len(pt) != 2:
                raise ValueError("Each vertex must be a 2D coordinate [x, y].")
            if not (0.0 <= pt[0] <= 1.0 and 0.0 <= pt[1] <= 1.0):
                raise ValueError(f"Vertex coordinates {pt} must be normalized in range [0.0, 1.0].")
        return v

class RuleParametersSchema(BaseModel):
    dwell_time_seconds: Optional[float] = Field(2.0, ge=0.5, le=60.0)
    cooldown_seconds: Optional[float] = Field(30.0, ge=5.0, le=300.0)
    severity: str = Field("HIGH", pattern="^(LOW|MEDIUM|HIGH)$")
    crowd_threshold: Optional[int] = Field(5, ge=2, le=50)
    speed_threshold_pixels: Optional[float] = Field(15.0, ge=5.0, le=100.0)

class RuleCreateUpdateSchema(BaseModel):
    rule_id: str = Field(..., min_length=3, max_length=50)
    camera_id: str
    rule_type: str = Field(..., pattern="^(RESTRICTED_AREA|HELMET_VIOLATION|PHONE_USAGE|HIGH_SPEED_MOVEMENT|CROWD_GATHERING|LINE_CROSSING)$")
    target_class: str = "person"
    geometry: Optional[GeometrySchema] = None
    parameters: RuleParametersSchema
    is_enabled: bool = True
```

### 6.2 Rule Service Implementation (`app/services/rule_service.py`)
Implement domain persistence logic:
- `get_all_rules(db)`: Returns all configured rules across cameras.
- `save_zone_rule(db, rule_data: RuleCreateUpdateSchema)`:
  - Upserts rule record in `rule_configurations` table.
  - Notifies running pipeline orchestrator to refresh the active `RuleEngine` configuration for `camera_id`.

### 6.3 Rule Route Handlers (`app/api/v1/endpoints/rules.py`)
- `GET /api/v1/rules`: Returns list of all rule configurations (Protected by `require_faculty`).
- `POST /api/v1/rules/zones`: Creates or updates rule configuration (Protected strictly by `require_admin`).
- Returns HTTP 201 Created on success with persisted record.

---

## 7. Expected Technical Outputs
1. Pydantic validation schemas supporting all 6 campus rules.
2. `POST /rules/zones` and `GET /rules` endpoints matching `BACKEND_API_SPEC.md`.
3. Admin-only RBAC protection on rule modification endpoints.
4. Active pipeline hot-reload callback applying updated zones immediately.

---

## 8. Files, Modules, and Components Created or Modified
- `backend/app/schemas/rule.py`
- `backend/app/services/rule_service.py`
- `backend/app/api/v1/endpoints/rules.py`
- `backend/tests/api/test_rules.py`

---

## 9. Data and API Requirements
- `GET /api/v1/rules`
- `POST /api/v1/rules/zones`

---

## 10. Integration Points
- Upstream: Consumes `rule_configurations` table from Phase 03.
- Downstream: Supplies updated zone coordinates to M2 `RestrictedZoneRule` and M3 Canvas Editor (Phase 10).

---

## 11. Acceptance Criteria
- [ ] `GET /api/v1/rules` returns all active campus rule configurations.
- [ ] Submitting polygon with coordinates outside $[0.0, 1.0]$ returns HTTP 422 with descriptive validation error.
- [ ] Submitting polygon with fewer than 3 vertices is rejected with HTTP 422.
- [ ] All 6 rule types (`RESTRICTED_AREA`, `HELMET_VIOLATION`, `PHONE_USAGE`, `HIGH_SPEED_MOVEMENT`, `CROWD_GATHERING`, `LINE_CROSSING`) pass schema validation.
- [ ] Non-admin user attempting to post to `/rules/zones` receives HTTP 403 Forbidden.
- [ ] Valid zone submission persists to database and triggers in-memory rule engine update.

---

## 12. Tests and Verification
- Execute `pytest tests/api/test_rules.py` validating polygon bounds, rule enum types, RBAC blocking, and database upsert.

---

## 13. Parallel Work Possible with Other Members
- M3 tests canvas zone saving against `/rules/zones`.
- M4 continues with statistics APIs in Phase 11.

---

## 14. What This Phase Unblocks
- Unblocks Phase 13 (M3 Frontend Integration) and Phase 14 (Vertical Slice Demonstration).

---

## 15. Potential Blockers and Failure Modes
- Invalid polygon self-intersections causing OpenCV ray-casting anomalies in M2 (Mitigation: Recommend convex or simple polygons).

---

## 16. Fallback Approach If Dependencies Are Unavailable
If pipeline hot-reloading is disabled, rules are re-read from database upon pipeline worker restart.

---

## 17. Documentation Requirements
- Document rule parameter ranges and polygon validation rules in `backend/README.md`.
