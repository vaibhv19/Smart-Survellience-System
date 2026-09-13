# Backend REST & WebSocket API Specification

**Project Title:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Document ID:** `BACKEND_API_SPEC.md`  
**Status:** Authoritative Technical Specification  
**Version:** 1.0.0  
**Primary Subsystem Owner:** Vaibhav — M4: Integration / Backend / System Engineer  
**Parent Context References:** [Project Context (`PROJECT_CONTEXT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/PROJECT_CONTEXT.md), [Product Requirements Document (`PRD.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/01_PROJECT_PLANNING/PRD.md), [System Architecture Specification (`SYSTEM_ARCHITECTURE.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/01_PROJECT_PLANNING/SYSTEM_ARCHITECTURE.md), [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md)  

---

## 1. API Architecture & Standards

- **Base URL:** `http://<host>:<port>/api/v1`
- **Protocol:** HTTP/1.1 with JSON payloads (`application/json`) and WebSockets (`ws://<host>:<port>/ws/alerts`).
- **Authentication:** Standard OAuth2 Bearer Tokens (JWT) passed in the `Authorization: Bearer <token>` header.
- **Media Streaming Standard:** Static evidence video clips must be served with explicit **HTTP 206 Partial Content (Byte Range Requests)** support to enable HTML5 video player scrubbing in web browsers.
- **Error Response Format:** Uniform error object across all endpoints:
  ```json
  {
    "error_code": "RESOURCE_NOT_FOUND",
    "message": "Detailed human-readable explanation of error.",
    "timestamp": "2026-09-10T14:30:00Z"
  }
  ```

---

## 2. Authentication & User Management Endpoints

### 2.1 `POST /auth/login`
- **Purpose:** Authenticate staff and exchange credentials for a signed JWT access token.
- **Auth Requirement:** Public
- **Request Body:**
  ```json
  {
    "username": "chief_proctor",
    "password": "SecurePassword123!"
  }
  ```
- **Response (`200 OK`):**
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
- **Status Codes:** `200 OK`, `400 Bad Request`, `401 Unauthorized`.

### 2.2 `GET /auth/me`
- **Purpose:** Retrieve the profile of the currently authenticated user.
- **Auth Requirement:** Authenticated (`ADMIN` or `OPERATOR`).
- **Response (`200 OK`):** Same user object as in `/auth/login`.

---

## 3. Camera Management Endpoints

### 3.1 `GET /cameras`
- **Purpose:** Retrieve a list of all registered cameras and their current operational status.
- **Auth Requirement:** Authenticated.
- **Response (`200 OK`):**
  ```json
  [
    {
      "camera_id": "CAM_CORRIDOR_01",
      "display_name": "Academic Block A - Floor 2",
      "source_type": "RECORDED_FILE",
      "source_uri": "data/videos/corridor_test_01.mp4",
      "native_fps": 30.0,
      "resolution": {"width": 1920, "height": 1080},
      "is_active": true
    }
  ]
  ```

### 3.2 `GET /cameras/{camera_id}/snapshot`
- **Purpose:** Return a frozen JPEG reference frame of the camera view for the frontend polygon zone editor.
- **Auth Requirement:** Authenticated.
- **Response (`200 OK`):** Binary stream with `Content-Type: image/jpeg`.
- **Status Codes:** `200 OK`, `404 Not Found` (if camera does not exist or stream has not decoded a frame).

---

## 4. Violation Incidents & Review Endpoints

### 4.1 `GET /violations`
- **Purpose:** Query paginated potential violation records with multi-criteria filtering.
- **Auth Requirement:** Authenticated.
- **Query Parameters:**
  - `camera_id` (optional string): Filter by specific camera.
  - `rule_type` (optional string): e.g., `RESTRICTED_AREA`, `HELMET_VIOLATION`.
  - `review_status` (optional string): `PENDING_REVIEW`, `CONFIRMED`, `DISMISSED`.
  - `severity` (optional string): `LOW`, `MEDIUM`, `HIGH`.
  - `page` (optional int, default 1), `limit` (optional int, default 20).
- **Response (`200 OK`):**
  ```json
  {
    "total_count": 48,
    "page": 1,
    "limit": 20,
    "items": [
      {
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
      }
    ]
  }
  ```

### 4.2 `GET /violations/{violation_id}`
- **Purpose:** Retrieve the full diagnostic details and evidence links for a single violation incident.
- **Auth Requirement:** Authenticated.
- **Response (`200 OK`):**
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
      "bounding_box": [0.38, 0.31, 0.44, 0.67]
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

### 4.3 `PATCH /violations/{violation_id}/review`
- **Purpose:** Submit a human administrative review decision on a potential violation.
- **Auth Requirement:** Authenticated (`ADMIN` or `OPERATOR`).
- **Request Body:**
  ```json
  {
    "review_status": "CONFIRMED",
    "review_notes": "Verified student unauthorized entry into server room."
  }
  ```
  *Valid `review_status` values:* `"CONFIRMED"`, `"DISMISSED"`, `"UNDER_INVESTIGATION"`.
- **Response (`200 OK`):** Updated violation record with newly generated audit log entry.
- **Status Codes:** `200 OK`, `400 Bad Request`, `404 Not Found`.

---

## 5. Evidence Streaming Endpoints

### 5.1 `GET /evidence/keyframes/{filename}`
- **Purpose:** Serve the annotated still keyframe snapshot image.
- **Auth Requirement:** Authenticated (or authenticated image token).
- **Response (`200 OK`):** Binary stream with `Content-Type: image/jpeg`.

### 5.2 `GET /evidence/clips/{filename}`
- **Purpose:** Stream the generated H.264 video clip with byte-range scrubbing support.
- **Auth Requirement:** Authenticated.
- **Response:**
  - `206 Partial Content` if `Range` header is present (standard browser video player).
  - `200 OK` if full video is downloaded.
  - `Content-Type: video/mp4`.

---

## 6. Rule & Zone Configuration Endpoints

### 6.1 `GET /rules`
- **Purpose:** Retrieve all configured rules across all cameras.
- **Auth Requirement:** Authenticated.
- **Response (`200 OK`):** List of rule configuration objects.

### 6.2 `POST /rules/zones`
- **Purpose:** Create or update a virtual polygon zone or virtual tripwire line.
- **Auth Requirement:** Authenticated (`ADMIN` only).
- **Request Body:**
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
- **Response (`201 Created`):** Persisted rule configuration object.

---

## 7. Statistical & Analytics Endpoints

### 7.1 `GET /statistics/overview`
- **Purpose:** Provide aggregated KPIs for the main dashboard header cards.
- **Auth Requirement:** Authenticated.
- **Response (`200 OK`):**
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

## 8. AI Pipeline Ingestion Interface (M2 $\rightarrow$ M4)

To connect M2's rule engine output to M4's backend persistence, the system supports two implementation options:
1. **In-Memory Thread Queue (Recommended Default):** M2 pushes `PotentialViolationPayload` to an `asyncio.Queue` consumed directly by M4's background worker task inside the unified application process.
2. **Local HTTP Ingestion Endpoint (Decoupled Mode):**
   - **Endpoint:** `POST /api/v1/internal/events`
   - **Auth Requirement:** Internal secret header: `X-Internal-Token: <SECRET_KEY>`.
   - **Request Body:** Conforms strictly to Contract 5 from [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md).
   - **Response (`202 Accepted`):**
     ```json
     {"status": "QUEUED", "event_id": "evt_b8c73d9e"}
     ```

---

## 9. Open Decisions / To Be Finalized

1. **[Recommended] In-Memory Queue Default:** Adopt Option 1 (in-memory `asyncio.Queue`) for MVP and final defense to eliminate network serialization latency on local workstations.
2. **[Configurable] JWT Expiration Window:** Default token validity set to 8 hours (28,800 seconds) for convenience during evaluation sessions.
3. **[To Be Decided] Static Media Authentication:** Whether keyframe/clip URLs require Bearer headers via Axios blob fetching or can use short-lived query tokens (`?token=...`) inside native HTML5 `<video src="...">` tags.
