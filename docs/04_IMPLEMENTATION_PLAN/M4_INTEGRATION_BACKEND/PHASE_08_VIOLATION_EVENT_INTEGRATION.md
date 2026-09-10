# Phase 08 — Violation Event Integration

**Document ID:** `M4-PHASE-08`  
**Track:** M4 — Integration / Backend / System Engineer (Vaibhav)
**Estimated Duration:** Days 26–28 (Stage 5 Master Timeline)  
**Deliverables:** Violation event ingestion interface (Contract 5), event validation, database persistence, event deduplication / cooldown idempotency, and real-time WebSocket alert broadcasting.

---

## 1. Phase Objective
Implement the violation event ingestion and persistence pipeline connecting M2's rule engine output to the backend. This phase validates incoming `PotentialViolationPayload` events against Contract 5 from `MODULE_INTERFACE_CONTRACT.md`, applies camera and temporal metadata, enforces cooldown deduplication to prevent database flooding, commits the incident to the database, and broadcasts a real-time `NEW_INCIDENT` alert over WebSockets to the M3 dashboard.

---

## 2. Why This Phase Exists
When M2 detects a rule breach (e.g. a person remaining in a restricted area), the system must immediately capture and persist the event. If the event is not validated, corrupt or duplicate data could enter the database. Phase 08 guarantees:
- Strict contract enforcement: Validates that all mandatory fields (`violation_id`, `camera_id`, `rule_type`, `severity`, `confidence_score`) conform to specification.
- Idempotency & cooldown: Prevents duplicate records from being generated for the same persistent entity within a configured cooldown interval (e.g. 30 seconds).
- Real-time responsiveness: Pushes alerts to active proctor dashboards within 500ms of occurrence.

---

## 3. Prerequisites
- Completion of Phase 03 (Database Implementation) and Phase 04 (API Layer).
- Event contract from [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md) Contract 5.

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** Bounding box coordinates and confidence scores.
- **M2 Dependency (Tracking & Rule Engine):** Emits `PotentialViolationPayload`.
- **M3 Dependency (Frontend / Dashboard):** Consumes WebSocket `NEW_INCIDENT` events.
- **External & System Dependencies:** FastAPI WebSockets, `asyncio.Queue`.

---

## 5. Inputs
- Contract 5 payload format from `MODULE_INTERFACE_CONTRACT.md`:
  ```json
  {
    "violation_id": "viol_b8c73d9e-5e32-4d2b-98cf-3c22b10934ef",
    "camera_id": "CAM_CORRIDOR_01",
    "rule_id": "RC_RESTRICTED_SERVER_01",
    "rule_type": "RESTRICTED_AREA",
    "severity": "HIGH",
    "review_status": "PENDING_REVIEW",
    "primary_track_id": 104,
    "confidence_score": 0.912,
    "trigger_frame_index": 210,
    "trigger_pts_ms": 7000.0,
    "spatial_context": {
      "zone_id": "ZONE_SERVER_ROOM",
      "bounding_box": [0.38, 0.31, 0.44, 0.67]
    },
    "behavior_metadata": {
      "dwell_time_seconds": 2.5,
      "notes": "Entity remained in zone exceeding 2.0s."
    }
  }
  ```

---

## 6. Detailed Implementation Tasks

### 6.1 Event Validation Schema (`app/schemas/internal.py`)
Implement strict Pydantic model for incoming violation events:
```python
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List

class IncomingViolationEvent(BaseModel):
    violation_id: str
    camera_id: str
    rule_id: str
    rule_type: str
    severity: str = Field(..., pattern="^(LOW|MEDIUM|HIGH)$")
    review_status: str = "PENDING_REVIEW"
    primary_track_id: Optional[int] = None
    trigger_frame_index: Optional[int] = None
    trigger_pts_ms: Optional[float] = None
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    spatial_context: Optional[Dict[str, Any]] = None
    behavior_metadata: Optional[Dict[str, Any]] = None
```

### 6.2 Cooldown & Deduplication Filter
Create `app/services/deduplication_filter.py`:
- Maintains in-memory cache of recent triggers: `(camera_id, rule_id, track_id) -> last_trigger_timestamp`.
- If an event arrives with the same key within `cooldown_seconds` (default: 30.0s), the event is suppressed to avoid duplicate database entries for a single continuous violation.

### 6.3 Event Persistence Service (`app/services/violation_service.py`)
Implement `persist_violation_event(db, event: IncomingViolationEvent)`:
- Inserts record into `violations` table with `review_status="PENDING_REVIEW"`.
- Creates preliminary `evidence` record with `clip_status="PENDING"`.
- Dispatches background evidence generation task to extract keyframe and video clip.
- Triggers WebSocket broadcast to active frontend subscribers.

### 6.4 Real-Time WebSocket Broadcaster (`app/services/websocket_manager.py`)
Implement WebSocket manager broadcasting real-time alert frames:
```python
from fastapi import WebSocket
from typing import List
import json
from app.core.logging import logger

class WebSocketManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket client connected. Total: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info(f"WebSocket client disconnected. Total: {len(self.active_connections)}")

    async def broadcast(self, event_type: str, data: dict):
        payload = json.dumps({"event_type": event_type, "data": data})
        for connection in list(self.active_connections):
            try:
                await connection.send_text(payload)
            except Exception as e:
                logger.warning(f"Error sending WebSocket message: {e}")
                self.disconnect(connection)

ws_manager = WebSocketManager()
```

---

## 7. Expected Technical Outputs
1. Strict Pydantic validator enforcing Contract 5 format.
2. In-memory deduplication filter suppressing repeated triggers within cooldown windows.
3. Database persistence function writing new incident records atomically.
4. WebSocket broadcaster pushing `NEW_INCIDENT` alerts to connected frontend clients.

---

## 8. Files, Modules, and Components Created or Modified
- `backend/app/schemas/internal.py`
- `backend/app/services/deduplication_filter.py`
- `backend/app/services/violation_service.py`
- `backend/app/services/websocket_manager.py`
- `backend/app/api/v1/endpoints/ws.py`
- `backend/tests/unit/test_violation_integration.py`

---

## 9. Data and API Requirements
- Internal ingestion via in-memory queue or `POST /api/v1/internal/events` (with internal token).
- WebSocket route: `ws://<host>:<port>/api/v1/ws/alerts`.

---

## 10. Integration Points
- Upstream: Receives events from M2 Rule Engine.
- Downstream: Triggers Phase 09 (Evidence Storage) and pushes alerts to M3 Main Dashboard (Phase 04).

---

## 11. Acceptance Criteria
- [ ] Valid Contract 5 event payload successfully persists into `violations` table.
- [ ] Incoming event missing mandatory `confidence_score` or `severity` is rejected with validation error.
- [ ] Two events with identical `(camera_id, rule_id, track_id)` received 2 seconds apart result in only one database entry (cooldown enforced).
- [ ] Successfully persisting an event broadcasts a `NEW_INCIDENT` WebSocket message to all connected clients within 500ms.

---

## 12. Tests and Verification
- Execute `pytest tests/unit/test_violation_integration.py` verifying validation, persistence, and deduplication logic.
- Test WebSocket connection using an async WebSocket test client verifying receipt of `NEW_INCIDENT` payload.

---

## 13. Parallel Work Possible with Other Members
- M2 tests rule firing against mock ingestion queue.
- M3 tests alert feed animations using WebSocket test script.

---

## 14. What This Phase Unblocks
- Unblocks Phase 09 (Evidence Storage & Retrieval) and Phase 14 (Vertical Slice Integration).

---

## 15. Potential Blockers and Failure Modes
- Disconnected WebSocket client causing broadcast hanging (Mitigation: Wrap `send_text` in `asyncio.wait_for(..., timeout=1.0)`).

---

## 16. Fallback Approach If Dependencies Are Unavailable
If M2 is not yet emitting live events, M4 uses a test script (`scripts/simulate_violation.py`) to inject synthetic Contract 5 events for integration testing.

---

## 17. Documentation Requirements
- Document event ingestion schema, deduplication parameters, and WebSocket event types in `backend/README.md`.
