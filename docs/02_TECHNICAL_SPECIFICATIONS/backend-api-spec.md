# Backend REST & WebSocket API Specification

**Project:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions
**Owner:** Vaibhav — M4: Integration / Backend / System Engineer
**Parent:** [module-interface-contract.md](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md)

---

## 1. API Standards

- **Base URL:** `http://<host>:<port>/api/v1`
- **Protocol:** HTTP/1.1 with JSON payloads + WebSockets (`ws://<host>:<port>/ws/alerts`)
- **Auth:** OAuth2 Bearer Tokens (JWT) via `Authorization: Bearer <token>` header
- **Video Streaming:** Evidence clips served with **HTTP 206 Partial Content** for HTML5 player scrubbing
- **Error Format:**
  ```json
  {
    "error_code": "RESOURCE_NOT_FOUND",
    "message": "Detailed human-readable explanation.",
    "timestamp": "2026-09-10T14:30:00Z"
  }
  ```

---

## 2. Authentication & User Endpoints

### `POST /auth/login`
Authenticate staff and get a signed JWT token.
- **Auth:** Public
- **Request:**
  ```json
  {"username": "chief_proctor", "password": "SecurePassword123!"}
  ```
- **Response (200):**
  ```json
  {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer",
    "expires_in_seconds": 28800,
    "user": {
      "user_id": "usr_001",
      "username": "chief_proctor",
      "full_name": "Prof. R. K. Sharma",
      "role": "ADMIN"
    }
  }
  ```
- **Errors:** `400 Bad Request`, `401 Unauthorized`

### `GET /auth/me`
Get current authenticated user's profile.
- **Auth:** `ADMIN` or `OPERATOR`
- **Response (200):** Same user object as `/auth/login`.

---

## 3. Camera Endpoints

### `GET /cameras`
List all registered cameras with status.
- **Auth:** Authenticated
- **Response (200):**
  ```json
  [{
    "camera_id": "CAM_CORRIDOR_01",
    "display_name": "Academic Block A - Floor 2",
    "source_type": "RECORDED_FILE",
    "source_uri": "data/videos/corridor_test_01.mp4",
    "native_fps": 30.0,
    "resolution": {"width": 1920, "height": 1080},
    "is_active": true
  }]
  ```

### `GET /cameras/{camera_id}/snapshot`
Get a frozen JPEG reference frame for the polygon zone editor.
- **Auth:** Authenticated
- **Response (200):** Binary `Content-Type: image/jpeg`
- **Errors:** `404 Not Found` (camera missing or no decoded frame)

---

## 4. Violation & Review Endpoints

### `GET /violations`
Query paginated violation records with filters.
- **Auth:** Authenticated
- **Params:** `camera_id`, `rule_type`, `review_status`, `severity`, `page` (default 1), `limit` (default 20)
- **Response (200):**
  ```json
  {
    "total_count": 48, "page": 1, "limit": 20,
    "items": [{
      "violation_id": "viol_b8c73d9e-5e32-4d2b-98cf-3c22b10934ef",
      "camera_id": "CAM_CORRIDOR_01",
      "camera_name": "Academic Block A - Floor 2",
      "rule_type": "RESTRICTED_AREA",
      "severity": "HIGH",
      "review_status": "PENDING_REVIEW",
      "confidence_score": 0.912,
      "trigger_timestamp": "2026-09-10T14:31:55Z",
      "keyframe_url": "/api/v1/evidence/keyframes/KEY_b8c73d9e-5e32-4d2b-98cf-3c22b10934ef.jpg",
      "clip_status": "READY"
    }]
  }
  ```

### `GET /violations/{violation_id}`
Get full details and evidence links for a single violation.
- **Auth:** Authenticated
- **Response (200):**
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
    "trigger_pts_ms": 7000.0,
    "spatial_context": {
      "zone_id": "ZONE_SERVER_ROOM",
      "bounding_box_normalized": [0.38, 0.31, 0.44, 0.67]
    },
    "behavior_metadata": {
      "dwell_time_seconds": 2.5,
      "notes": "Entity remained in zone exceeding 2.0s."
    },
    "evidence": {
      "evidence_id": "evid_01",
      "keyframe_url": "/api/v1/evidence/keyframes/KEY_b8c73d9e.jpg",
      "clip_url": "/api/v1/evidence/clips/CLIP_b8c73d9e.mp4",
      "clip_status": "READY",
      "duration_seconds": 8.0
    },
    "audit_history": []
  }
  ```

### `PATCH /violations/{violation_id}/review`
Submit a human review decision.
- **Auth:** `ADMIN` or `OPERATOR`
- **Request:**
  ```json
  {
    "review_status": "CONFIRMED",
    "review_notes": "Verified student unauthorized entry into server room."
  }
  ```
  Valid statuses: `"CONFIRMED"`, `"DISMISSED"`, `"UNDER_INVESTIGATION"`
- **Response (200):** Updated violation with new audit log entry.
- **Errors:** `400 Bad Request`, `404 Not Found`

---

## 5. Evidence Streaming Endpoints

### `GET /evidence/keyframes/{filename}`
Serve the annotated keyframe image.
- **Auth:** Authenticated (or image token)
- **Response (200):** Binary `Content-Type: image/jpeg`

### `GET /evidence/clips/{filename}`
Stream the H.264 video clip with byte-range scrubbing.
- **Auth:** Authenticated
- **Response:** `206 Partial Content` (if `Range` header) or `200 OK` (full download). `Content-Type: video/mp4`

---

## 6. Rule & Zone Endpoints

### `GET /rules`
List all configured rules across cameras.
- **Auth:** Authenticated

### `POST /rules/zones`
Create or update a virtual polygon zone or tripwire.
- **Auth:** `ADMIN` only
- **Request:**
  ```json
  {
    "rule_id": "RC_SERVER_ROOM_01",
    "camera_id": "CAM_CORRIDOR_01",
    "rule_type": "RESTRICTED_AREA",
    "target_class": "person",
    "geometry": {
      "geometry_type": "POLYGON",
      "vertices_normalized": [[0.30, 0.20], [0.55, 0.20], [0.55, 0.80], [0.30, 0.80]]
    },
    "parameters": {
      "dwell_time_seconds": 2.0,
      "cooldown_seconds": 30.0,
      "severity": "HIGH"
    },
    "is_enabled": true
  }
  ```
- **Response (201):** Persisted rule configuration.

---

## 7. Statistics Endpoint

### `GET /statistics/overview`
Aggregated KPIs for the dashboard header cards.
- **Auth:** Authenticated
- **Response (200):**
  ```json
  {
    "total_violations_recorded": 142,
    "pending_review_count": 8,
    "confirmed_count": 118,
    "dismissed_count": 16,
    "violations_by_rule_type": {
      "SMOKING": 42, "HELMET_VIOLATION": 38,
      "RESTRICTED_AREA": 36, "NO_PARKING": 26
    },
    "violations_by_camera": {
      "CAM_CORRIDOR_01": 50, "CAM_GATE_01": 42,
      "CAM_DRIVEWAY_01": 32, "CAM_PAVILION_01": 18
    }
  }
  ```

---

## 8. AI Pipeline Ingestion (M2 → M4)

Two options for connecting M2's rule engine output to M4's backend:

1. **In-Memory Queue (Recommended Default):** M2 pushes `PotentialViolationEvent` to an `asyncio.Queue` consumed by M4's background worker inside the unified process.

2. **Local HTTP Endpoint (Decoupled Mode):**
   - **Endpoint:** `POST /api/v1/internal/events`
   - **Auth:** `X-Internal-Token: <SECRET_KEY>` header
   - **Body:** Conforms to Contract 5 from [module-interface-contract.md](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md)
   - **Response (202):** `{"status": "QUEUED", "violation_id": "viol_b8c73d9e"}`

---

## 9. Open Decisions

1. **[Recommended] In-Memory Queue Default:** Use `asyncio.Queue` for MVP to eliminate network latency on local workstations.
2. **[Configurable] JWT Expiration:** Default 8 hours (28,800 seconds) for evaluation sessions.
3. **[TBD] Static Media Auth:** Whether evidence URLs require Bearer headers via Axios blob fetching or short-lived query tokens (`?token=...`) inside HTML5 `<video src>` tags.
