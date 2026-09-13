# Database Schema Specification

**Project:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions
**Owner:** Vaibhav — M4: Integration / Backend / System Engineer
**Parent:** [module-interface-contract.md](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md)

---

## 1. Design Principles

- **Relational Integrity:** Foreign key constraints and relational indexing guarantee data consistency.
- **ORM Independence:** Built with **SQLAlchemy 2.0+ declarative models** — 100% portable between **SQLite** (dev default) and **PostgreSQL** (production target).
- **Auditability:** Every review action creates an immutable audit record.
- **No Biometrics:** Strictly prohibits storing facial embeddings, biometric markers, or student identity data.

---

## 2. Entity-Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ REVIEW_AUDIT_LOGS : performs
    CAMERAS ||--o{ RULE_CONFIGURATIONS : has
    CAMERAS ||--o{ VIOLATIONS : captured_at
    RULE_CONFIGURATIONS ||--o{ VIOLATIONS : triggered_by
    VIOLATIONS ||--|| EVIDENCE : has_media
    VIOLATIONS ||--o{ REVIEW_AUDIT_LOGS : reviewed_in

    USERS {
        string user_id PK
        string username UK
        string password_hash
        string full_name
        string role
        boolean is_active
        datetime created_at
    }

    CAMERAS {
        string camera_id PK
        string display_name
        string source_type
        string source_uri
        float native_fps
        integer resolution_width
        integer resolution_height
        boolean is_active
        datetime created_at
    }

    RULE_CONFIGURATIONS {
        string rule_id PK
        string camera_id FK
        string rule_type
        string target_class
        json geometry_data
        json parameters
        boolean is_enabled
        datetime updated_at
    }

    VIOLATIONS {
        string violation_id PK
        string camera_id FK
        string rule_id FK
        string rule_type
        string severity
        string review_status
        integer primary_track_id
        integer trigger_frame_index
        float trigger_pts_ms
        float confidence_score
        json spatial_context
        json behavior_metadata
        datetime created_at
        datetime updated_at
    }

    EVIDENCE {
        string evidence_id PK
        string violation_id FK
        string keyframe_path
        string clip_path
        string clip_status
        float clip_duration_seconds
        json clip_metadata
        datetime created_at
    }

    REVIEW_AUDIT_LOGS {
        integer log_id PK
        string violation_id FK
        string user_id FK
        string previous_status
        string new_status
        string review_notes
        datetime action_timestamp
    }
```

---

## 3. Table Specifications

### 3.1 `users` — Authenticated personnel accounts
**PK:** `user_id` (`VARCHAR(36)`)

| Column | Type | Constraints | Description |
|---|---|---|---|
| `user_id` | `VARCHAR(36)` | PK | UUID string |
| `username` | `VARCHAR(50)` | UNIQUE, NOT NULL | Login identifier |
| `password_hash` | `VARCHAR(255)` | NOT NULL | Bcrypt hashed password |
| `full_name` | `VARCHAR(100)` | NOT NULL | Display name |
| `role` | `VARCHAR(20)` | NOT NULL | `'ADMIN'` or `'OPERATOR'` |
| `is_active` | `BOOLEAN` | NOT NULL, DEFAULT TRUE | Account state |
| `created_at` | `DATETIME` | NOT NULL | Creation timestamp |

**Indexes:** `idx_users_username` on `(username)`.

---

### 3.2 `cameras` — Registered video sources
**PK:** `camera_id` (`VARCHAR(50)`)

| Column | Type | Constraints | Description |
|---|---|---|---|
| `camera_id` | `VARCHAR(50)` | PK | Unique slug (e.g., `'CAM_CORRIDOR_01'`) |
| `display_name` | `VARCHAR(100)` | NOT NULL | Location name |
| `source_type` | `VARCHAR(20)` | NOT NULL | `'RECORDED_FILE'` or `'RTSP_STREAM'` |
| `source_uri` | `VARCHAR(500)` | NOT NULL | Local path or network URL |
| `native_fps` | `FLOAT` | NOT NULL, DEFAULT 30.0 | Frames per second |
| `resolution_width` | `INTEGER` | NOT NULL | Horizontal resolution (e.g., 1920) |
| `resolution_height` | `INTEGER` | NOT NULL | Vertical resolution (e.g., 1080) |
| `is_active` | `BOOLEAN` | NOT NULL, DEFAULT TRUE | Ingestion switch |
| `created_at` | `DATETIME` | NOT NULL | Registration timestamp |

---

### 3.3 `rule_configurations` — Active rules, polygons, and thresholds per camera
**PK:** `rule_id` (`VARCHAR(50)`)

| Column | Type | Constraints | Description |
|---|---|---|---|
| `rule_id` | `VARCHAR(50)` | PK | Unique ID (e.g., `'RC_SERVER_01'`) |
| `camera_id` | `VARCHAR(50)` | FK, NOT NULL | References `cameras(camera_id)` |
| `rule_type` | `VARCHAR(50)` | NOT NULL | `'SMOKING'`, `'HELMET_VIOLATION'`, `'RESTRICTED_AREA'`, `'NO_PARKING'` |
| `target_class` | `VARCHAR(30)` | NOT NULL | Primary target (e.g., `'person'`) |
| `geometry_data` | `JSON` | NOT NULL | Normalized vertices `[[x1,y1], [x2,y2], ...]` |
| `parameters` | `JSON` | NOT NULL | Thresholds: dwell time, cooldown, IoU limits |
| `is_enabled` | `BOOLEAN` | NOT NULL, DEFAULT TRUE | Active toggle |
| `updated_at` | `DATETIME` | NOT NULL | Last modified |

**FK:** `FOREIGN KEY (camera_id) REFERENCES cameras(camera_id) ON DELETE CASCADE`
**Indexes:** `idx_rules_camera_id` on `(camera_id)`.

---

### 3.4 `violations` — Master incident records
**PK:** `violation_id` (`VARCHAR(36)`)

| Column | Type | Constraints | Description |
|---|---|---|---|
| `violation_id` | `VARCHAR(36)` | PK | UUID from M2 rule engine |
| `camera_id` | `VARCHAR(50)` | FK, NOT NULL | References `cameras(camera_id)` |
| `rule_id` | `VARCHAR(50)` | FK, NOT NULL | References `rule_configurations(rule_id)` |
| `rule_type` | `VARCHAR(50)` | NOT NULL | Canonical rule category |
| `severity` | `VARCHAR(20)` | NOT NULL | `'LOW'`, `'MEDIUM'`, `'HIGH'` |
| `review_status` | `VARCHAR(30)` | NOT NULL, DEFAULT `'PENDING_REVIEW'` | `'PENDING_REVIEW'`, `'CONFIRMED'`, `'DISMISSED'`, `'UNDER_INVESTIGATION'` |
| `primary_track_id` | `INTEGER` | NOT NULL | Ephemeral ByteTrack ID |
| `trigger_frame_index` | `INTEGER` | NOT NULL | Video frame index at trigger |
| `trigger_pts_ms` | `FLOAT` | NOT NULL | Presentation timestamp (ms) |
| `confidence_score` | `FLOAT` | NOT NULL | Model confidence (0.0–1.0) |
| `spatial_context` | `JSON` | NOT NULL | Bounding box coords and zone IDs |
| `behavior_metadata` | `JSON` | NOT NULL | Dwell time, kinematics, associations |
| `created_at` | `DATETIME` | NOT NULL | Server insertion timestamp |
| `updated_at` | `DATETIME` | NOT NULL | Last review/update |

**FKs:**
- `FOREIGN KEY (camera_id) REFERENCES cameras(camera_id) ON DELETE CASCADE`
- `FOREIGN KEY (rule_id) REFERENCES rule_configurations(rule_id) ON DELETE RESTRICT`

**Indexes:** `idx_violations_camera_id`, `idx_violations_review_status`, `idx_violations_created_at` (DESC), `idx_violations_rule_type`.

---

### 3.5 `evidence` — Media artifacts (keyframes + clips)
**PK:** `evidence_id` (`VARCHAR(36)`)

| Column | Type | Constraints | Description |
|---|---|---|---|
| `evidence_id` | `VARCHAR(36)` | PK | UUID for evidence record |
| `violation_id` | `VARCHAR(36)` | FK, UNIQUE, NOT NULL | 1-to-1 link to `violations(violation_id)` |
| `keyframe_path` | `VARCHAR(500)` | NOT NULL | Relative path to annotated `.jpg` |
| `clip_path` | `VARCHAR(500)` | NULLABLE | Relative path to H.264 `.mp4` clip |
| `clip_status` | `VARCHAR(20)` | NOT NULL, DEFAULT `'PENDING'` | `'PENDING'`, `'READY'`, `'FAILED'` |
| `clip_duration_seconds` | `FLOAT` | NULLABLE | Exact clip duration |
| `clip_metadata` | `JSON` | NULLABLE | Codec info, resolution, start/end PTS |
| `created_at` | `DATETIME` | NOT NULL | Storage creation timestamp |

**FK:** `FOREIGN KEY (violation_id) REFERENCES violations(violation_id) ON DELETE CASCADE`
**Indexes:** `idx_evidence_violation_id` on `(violation_id)`.

---

### 3.6 `review_audit_logs` — Immutable human review trail
**PK:** `log_id` (`INTEGER AUTOINCREMENT`)

| Column | Type | Constraints | Description |
|---|---|---|---|
| `log_id` | `INTEGER` | PK, AUTOINCREMENT | Monotonically increasing audit ID |
| `violation_id` | `VARCHAR(36)` | FK, NOT NULL | References `violations(violation_id)` |
| `user_id` | `VARCHAR(36)` | FK, NOT NULL | Admin who submitted the action |
| `previous_status` | `VARCHAR(30)` | NOT NULL | Status before review |
| `new_status` | `VARCHAR(30)` | NOT NULL | New status assigned |
| `review_notes` | `TEXT` | NOT NULL | Justification notes |
| `action_timestamp` | `DATETIME` | NOT NULL | Wall-clock time of review |

**FKs:**
- `FOREIGN KEY (violation_id) REFERENCES violations(violation_id) ON DELETE CASCADE`
- `FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE RESTRICT`

**Indexes:** `idx_audit_violation_id`, `idx_audit_user_id`.

---

## 4. SQLite Pragmas

When running SQLite locally, M4 enforces these connection settings:
```sql
PRAGMA journal_mode = WAL;          -- Write-Ahead Logging for concurrency
PRAGMA synchronous = NORMAL;        -- Balanced speed and durability
PRAGMA foreign_keys = ON;           -- Enforce relational constraints
PRAGMA busy_timeout = 15000;        -- 15-second timeout on lock contention
```

---

## 5. Open Decisions

1. **[Configurable] Evidence Retention:** Default 30-day retention unless status is `'CONFIRMED'`.
2. **[TBD] Migration Tooling:** Alembic for tracking schema migrations vs. `metadata.create_all()` for MVP simplicity.
3. **[Recommended] Default Admin Account:** Seed DB on first run with `admin` / `Admin@123` requiring immediate password change.
