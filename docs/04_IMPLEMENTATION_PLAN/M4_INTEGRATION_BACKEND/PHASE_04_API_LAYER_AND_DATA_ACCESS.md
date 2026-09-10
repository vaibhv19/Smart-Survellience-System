# Phase 04 — API Layer and Data Access

**Document ID:** `M4-PHASE-04`  
**Track:** M4 — Integration / Backend / System Engineer (Vaibhav)
**Estimated Duration:** Days 11–14 (Stage 2 & 3 Master Timeline)  
**Deliverables:** Core REST API endpoints conforming to `BACKEND_API_SPEC.md`, Pydantic v2 DTO validation schemas, service layer data access abstraction, and comprehensive API tests.

---

## 1. Phase Objective
Implement the authoritative REST API layer and service abstraction adhering 100% to `BACKEND_API_SPEC.md`. This phase builds the route handlers, Pydantic validation schemas, and database service queries for cameras, violations, evidence, rules, and statistics. It ensures that incoming request payloads are strictly validated, SQL queries are encapsulated cleanly outside route handlers, and responses match the exact JSON structures expected by the M3 frontend.

---

## 2. Why This Phase Exists
A maintainable backend separates HTTP transport logic from database persistence. If route functions contain raw inline SQL or direct ORM session operations, testing becomes brittle and code duplication proliferates. Phase 04 guarantees:
- Strict contract conformance: Every endpoint path, query parameter, and JSON field matches `BACKEND_API_SPEC.md` without discrepancies.
- Clean service layer: Route handlers validate input and delegate to reusable service functions (`ViolationService`, `CameraService`, etc.).
- Robust query filtering and server-side pagination ensuring rapid response times.

---

## 3. Prerequisites
- Completion of Phase 02 (Application Foundation) and Phase 03 (Database Implementation).
- Authoritative API contracts in [Backend API Specification (`BACKEND_API_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md).

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** None directly.
- **M2 Dependency (Tracking & Rule Engine):** None directly.
- **M3 Dependency (Frontend / Dashboard):** The endpoints created in this phase directly unblock frontend data consumption.
- **External & System Dependencies:** FastAPI, SQLAlchemy 2.0, Pydantic v2.

---

## 5. Inputs
- Core endpoints specified in `BACKEND_API_SPEC.md`:
  - `GET /cameras` (List all registered cameras)
  - `GET /cameras/{camera_id}/snapshot` (JPEG reference frame)
  - `GET /violations` (Paginated list with multi-criteria filtering)
  - `GET /violations/{violation_id}` (Single violation detail)
  - `PATCH /violations/{violation_id}/review` (Human review determination)
  - `GET /rules` (List rule configurations)
  - `POST /rules/zones` (Configure polygon zone or tripwire)
  - `GET /statistics/overview` (Dashboard KPI metrics)

---

## 6. Detailed Implementation Tasks

### 6.1 Pydantic Validation Schemas (`app/schemas/`)
Define strict DTO models matching API contracts:
```python
# app/schemas/violation.py
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

class SpatialContextSchema(BaseModel):
    zone_id: Optional[str] = None
    bounding_box: List[float] = Field(..., description="[ymin, xmin, ymax, xmax] normalized")

class BehaviorMetadataSchema(BaseModel):
    dwell_time_seconds: Optional[float] = None
    notes: Optional[str] = None
    extra: Optional[Dict[str, Any]] = None

class EvidenceSchema(BaseModel):
    evidence_id: str
    keyframe_url: str
    clip_url: Optional[str] = None
    clip_status: str
    duration_seconds: Optional[float] = None

class ViolationListItemSchema(BaseModel):
    violation_id: str
    camera_id: str
    camera_name: str
    rule_type: str
    severity: str
    review_status: str
    confidence_score: float
    trigger_timestamp: datetime
    keyframe_url: str
    clip_status: str

class ViolationListResponse(BaseModel):
    total_count: int
    page: int
    limit: int
    items: List[ViolationListItemSchema]

class ReviewSubmissionSchema(BaseModel):
    review_status: str = Field(..., pattern="^(CONFIRMED|DISMISSED|UNDER_INVESTIGATION)$")
    review_notes: str = Field(..., min_length=10, description="Mandatory audit justification")
```

### 6.2 Data Access Service Modules (`app/services/`)
Encapsulate database queries in reusable service classes:
- **`ViolationService`:**
  - `get_violations(db, camera_id, rule_type, review_status, severity, sort_by, sort_order, page, limit)`: Implements efficient pagination with `offset` and `limit`, returning total count and paginated rows.
  - `get_violation_by_id(db, violation_id)`: Fetches full incident telemetry with joined evidence and audit records; raises `AppException("RESOURCE_NOT_FOUND", ...)` if missing.
  - `submit_review(db, violation_id, user_id, review_status, review_notes)`: Executes atomic transaction updating `review_status` on `Violation` and inserting a new `ReviewAuditLog` record.
- **`CameraService`:**
  - `get_cameras(db)`: Returns all cameras with operational health.
  - `get_snapshot_path(db, camera_id)`: Resolves reference JPEG frame for zone editor.

### 6.3 Route Handlers Implementation (`app/api/v1/endpoints/`)
Implement clean FastAPI route handlers:
- `violations.py`: Mounts `GET /` and `GET /{violation_id}` and `PATCH /{violation_id}/review`.
- `cameras.py`: Mounts `GET /` and `GET /{camera_id}/snapshot` (returning `FileResponse(..., media_type="image/jpeg")`).
- `rules.py`: Mounts `GET /` and `POST /zones`.
- `statistics.py`: Mounts `GET /overview`.

---

## 7. Expected Technical Outputs
1. Complete Pydantic schemas validating all incoming and outgoing JSON payloads.
2. Domain service layer decoupling database logic from route controllers.
3. Functional REST endpoints accessible via Swagger UI matching `BACKEND_API_SPEC.md`.
4. Automated test suite validating status codes, query filters, and validation rejections.

---

## 8. Files, Modules, and Components Created or Modified
- `backend/app/schemas/violation.py`
- `backend/app/schemas/camera.py`
- `backend/app/schemas/rule.py`
- `backend/app/schemas/statistics.py`
- `backend/app/services/violation_service.py`
- `backend/app/services/camera_service.py`
- `backend/app/api/v1/endpoints/violations.py`
- `backend/app/api/v1/endpoints/cameras.py`
- `backend/app/api/v1/endpoints/rules.py`
- `backend/app/api/v1/endpoints/statistics.py`
- `backend/tests/api/test_violations.py`

---

## 9. Data and API Requirements
- Conforms strictly to endpoint paths and schemas in `BACKEND_API_SPEC.md` Section 3, 4, 6, and 7.

---

## 10. Integration Points
- Upstream: Consumes database models from Phase 03.
- Downstream: Provides data endpoints consumed by Phase 05 (Auth integration) and M3 frontend.

---

## 11. Acceptance Criteria
- [ ] `GET /api/v1/violations?page=1&limit=20` returns HTTP 200 with paginated JSON structure.
- [ ] `GET /api/v1/violations?review_status=PENDING_REVIEW` filters results to only unreviewed incidents.
- [ ] `GET /api/v1/violations/non_existent_id` returns HTTP 404 with standard error JSON.
- [ ] `PATCH /api/v1/violations/{id}/review` with invalid status (e.g. `"GUILTY"`) returns HTTP 422 validation error.
- [ ] Submitting valid review notes updates status in database and creates corresponding audit record.

---

## 12. Tests and Verification
- Execute `pytest tests/api/test_violations.py` verifying query parameters, pagination boundaries, and validation rejection.
- Execute `pytest tests/api/test_cameras.py` verifying camera list retrieval.

---

## 13. Parallel Work Possible with Other Members
- M3 can begin replacing `mockApi.ts` with real REST calls against `/cameras` and `/violations`.
- M4 continues with authentication enforcement in Phase 05.

---

## 14. What This Phase Unblocks
- Unblocks Phase 05 (Authentication & RBAC) and Phase 08 (Violation Event Integration).

---

## 15. Potential Blockers and Failure Modes
- Slow query execution on large datasets (Mitigation: Enforce maximum limit of 100 items per page; verify composite indexes).

---

## 16. Fallback Approach If Dependencies Are Unavailable
If database models require adjustments, service layer can return mock Pydantic DTO instances temporarily to avoid blocking frontend integration.

---

## 17. Documentation Requirements
- Document all request parameters, query filters, and response models in `backend/README.md`.
