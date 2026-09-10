# Relational Database Schema Specification

**Project Title:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Document ID:** `DATABASE_SCHEMA.md`  
**Status:** Authoritative Technical Specification  
**Version:** 1.0.0  
**Primary Subsystem Owner:** Vaibhav — M4: Integration / Backend / System Engineer  
**Parent Context References:** [Project Context (`PROJECT_CONTEXT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/PROJECT_CONTEXT.md), [Product Requirements Document (`PRD.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/01_PROJECT_PLANNING/PRD.md), [System Architecture Specification (`SYSTEM_ARCHITECTURE.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/01_PROJECT_PLANNING/SYSTEM_ARCHITECTURE.md), [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md)  

---

## 1. Database Architecture & Design Principles

The database layer provides persistent, structured, ACID-compliant storage for operational surveillance records.
- **Relational Integrity:** Uses foreign key constraints and relational indexing to guarantee data consistency.
- **ORM Independence:** Built using **SQLAlchemy 2.0+ declarative models**, providing 100% portability between the development default (**SQLite**) and production target (**PostgreSQL**).
- **Auditability:** Every administrative review action produces an immutable audit record.
- **No Biometrics:** Strictly prohibits storing facial embeddings, biometric markers, or student personal directories.

---

## 2. Entity-Relationship (ER) Diagram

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

### 3.1 Table: `users`
- **Purpose:** Stores authenticated administrative and security personnel accounts.
- **Primary Key:** `user_id` (`VARCHAR(36)`)

| Column Name | Data Type | Constraints | Description |
|---|---|---|---|
| `user_id` | `VARCHAR(36)` | PK | UUID string identifying the user. |
| `username` | `VARCHAR(50)` | UNIQUE, NOT NULL | Alphanumeric login identifier. |
| `password_hash` | `VARCHAR(255)` | NOT NULL | Bcrypt hashed password. |
| `full_name` | `VARCHAR(100)` | NOT NULL | Display name of staff member. |
| `role` | `VARCHAR(20)` | NOT NULL | Role: `'ADMIN'` or `'OPERATOR'`. |
| `is_active` | `BOOLEAN` | NOT NULL, DEFAULT TRUE | Account state flag. |
| `created_at` | `DATETIME` | NOT NULL | Account creation timestamp. |

- **Indexes:** `idx_users_username` on `(username)`.

---

### 3.2 Table: `cameras`
- **Purpose:** Stores registered surveillance video sources and their technical parameters.
- **Primary Key:** `camera_id` (`VARCHAR(50)`)

| Column Name | Data Type | Constraints | Description |
|---|---|---|---|
| `camera_id` | `VARCHAR(50)` | PK | Unique slug (e.g., `'CAM_CORRIDOR_01'`). |
| `display_name` | `VARCHAR(100)` | NOT NULL | Descriptive location name. |
| `source_type` | `VARCHAR(20)` | NOT NULL | Source type: `'RECORDED_FILE'` or `'RTSP_STREAM'`. |
| `source_uri` | `VARCHAR(500)` | NOT NULL | Local path or network URL. |
| `native_fps` | `FLOAT` | NOT NULL, DEFAULT 30.0 | Frames per second. |
| `resolution_width` | `INTEGER` | NOT NULL | Frame horizontal resolution (e.g., 1920). |
| `resolution_height` | `INTEGER` | NOT NULL | Frame vertical resolution (e.g., 1080). |
| `is_active` | `BOOLEAN` | NOT NULL, DEFAULT TRUE | Ingestion switch. |
| `created_at` | `DATETIME` | NOT NULL | Registration timestamp. |

---

### 3.3 Table: `rule_configurations`
- **Purpose:** Persists active rule parameters, polygon boundaries, and tripwires per camera.
- **Primary Key:** `rule_id` (`VARCHAR(50)`)

| Column Name | Data Type | Constraints | Description |
|---|---|---|---|
| `rule_id` | `VARCHAR(50)` | PK | Unique identifier (e.g., `'RC_SERVER_01'`). |
| `camera_id` | `VARCHAR(50)` | FK, NOT NULL | Foreign key referencing `cameras(camera_id)`. |
| `rule_type` | `VARCHAR(50)` | NOT NULL | Type: `'RESTRICTED_AREA'`, `'PHONE_USAGE'`, etc. |
| `target_class` | `VARCHAR(30)` | NOT NULL | Primary target (e.g., `'person'`). |
| `geometry_data` | `JSON` | NOT NULL | Normalized vertices `[[x1,y1], [x2,y2], ...]`. |
| `parameters` | `JSON` | NOT NULL | Thresholds: dwell time, cooldown, IoU limits. |
| `is_enabled` | `BOOLEAN` | NOT NULL, DEFAULT TRUE | Active toggle for rule evaluator. |
| `updated_at` | `DATETIME` | NOT NULL | Last modification timestamp. |

- **Foreign Keys:** `FOREIGN KEY (camera_id) REFERENCES cameras(camera_id) ON DELETE CASCADE`.
- **Indexes:** `idx_rules_camera_id` on `(camera_id)`.

---

### 3.4 Table: `violations`
- **Purpose:** Master incident table recording every detected potential rule violation.
- **Primary Key:** `violation_id` (`VARCHAR(36)`)

| Column Name | Data Type | Constraints | Description |
|---|---|---|---|
| `violation_id` | `VARCHAR(36)` | PK | Canonical UUID string emitted by M2 rule engine. |
| `camera_id` | `VARCHAR(50)` | FK, NOT NULL | Foreign key referencing `cameras(camera_id)`. |
| `rule_id` | `VARCHAR(50)` | FK, NOT NULL | Foreign key referencing `rule_configurations(rule_id)`. |
| `rule_type` | `VARCHAR(50)` | NOT NULL | Canonical rule category. |
| `severity` | `VARCHAR(20)` | NOT NULL | Severity level: `'LOW'`, `'MEDIUM'`, `'HIGH'`. |
| `review_status` | `VARCHAR(30)` | NOT NULL, DEFAULT 'PENDING_REVIEW' | Triage state: `'PENDING_REVIEW'`, `'CONFIRMED'`, `'DISMISSED'`, `'UNDER_INVESTIGATION'`. |
| `primary_track_id` | `INTEGER` | NOT NULL | Ephemeral numerical track ID from ByteTrack. |
| `trigger_frame_index`| `INTEGER` | NOT NULL | Video frame index when violation triggered. |
| `trigger_pts_ms` | `FLOAT` | NOT NULL | Presentation timestamp in milliseconds. |
| `confidence_score` | `FLOAT` | NOT NULL | Model confidence metric (`0.0` to `1.0`). |
| `spatial_context` | `JSON` | NOT NULL | Bounding box coordinates and zone IDs. |
| `behavior_metadata`| `JSON` | NOT NULL | Dwell time, kinematics, association data. |
| `created_at` | `DATETIME` | NOT NULL | Server insertion timestamp. |
| `updated_at` | `DATETIME` | NOT NULL | Last review/update timestamp. |

- **Foreign Keys:**
  - `FOREIGN KEY (camera_id) REFERENCES cameras(camera_id) ON DELETE CASCADE`
  - `FOREIGN KEY (rule_id) REFERENCES rule_configurations(rule_id) ON DELETE RESTRICT`
- **Indexes:**
  - `idx_violations_camera_id` on `(camera_id)`
  - `idx_violations_review_status` on `(review_status)`
  - `idx_violations_created_at` on `(created_at DESC)`
  - `idx_violations_rule_type` on `(rule_type)`

---

### 3.5 Table: `evidence`
- **Purpose:** Stores physical filesystem paths and encoding metadata for media artifacts.
- **Primary Key:** `evidence_id` (`VARCHAR(36)`)

| Column Name | Data Type | Constraints | Description |
|---|---|---|---|
| `evidence_id` | `VARCHAR(36)` | PK | UUID string for the evidence record. |
| `violation_id` | `VARCHAR(36)` | FK, UNIQUE, NOT NULL | 1-to-1 foreign key to `violations(violation_id)`. |
| `keyframe_path` | `VARCHAR(500)` | NOT NULL | Relative path to annotated `.jpg` snapshot. |
| `clip_path` | `VARCHAR(500)` | NULLABLE | Relative path to H.264 `.mp4` video clip. |
| `clip_status` | `VARCHAR(20)` | NOT NULL, DEFAULT 'PENDING' | Status: `'PENDING'`, `'READY'`, `'FAILED'`. |
| `clip_duration_seconds`| `FLOAT` | NULLABLE | Exact duration of generated clip. |
| `clip_metadata` | `JSON` | NULLABLE | Codec info, resolution, start/end PTS. |
| `created_at` | `DATETIME` | NOT NULL | Storage creation timestamp. |

- **Foreign Keys:** `FOREIGN KEY (violation_id) REFERENCES violations(violation_id) ON DELETE CASCADE`.
- **Indexes:** `idx_evidence_violation_id` on `(violation_id)`.

---

### 3.6 Table: `review_audit_logs`
- **Purpose:** Immutable audit trail recording every human administrative review action.
- **Primary Key:** `log_id` (`INTEGER AUTOINCREMENT` / `SERIAL`)

| Column Name | Data Type | Constraints | Description |
|---|---|---|---|
| `log_id` | `INTEGER` | PK, AUTOINCREMENT | Monotonically increasing audit ID. |
| `violation_id` | `VARCHAR(36)` | FK, NOT NULL | Foreign key referencing `violations(violation_id)`. |
| `user_id` | `VARCHAR(36)` | FK, NOT NULL | Administrator who submitted the action. |
| `previous_status` | `VARCHAR(30)` | NOT NULL | Status before review. |
| `new_status` | `VARCHAR(30)` | NOT NULL | New status assigned by reviewer. |
| `review_notes` | `TEXT` | NOT NULL | Mandatory/optional notes justifying decision. |
| `action_timestamp` | `DATETIME` | NOT NULL | Exact wall-clock time of review action. |

- **Foreign Keys:**
  - `FOREIGN KEY (violation_id) REFERENCES violations(violation_id) ON DELETE CASCADE`
  - `FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE RESTRICT`
- **Indexes:**
  - `idx_audit_violation_id` on `(violation_id)`
  - `idx_audit_user_id` on `(user_id)`

---

## 4. SQLite Pragmas & Concurrency Configuration

When running SQLite for local execution, M4 will enforce the following connection initialization strings to prevent write-lock timeouts:
```sql
PRAGMA journal_mode = WAL;          -- Write-Ahead Logging for high concurrency
PRAGMA synchronous = NORMAL;        -- Balanced speed and durability
PRAGMA foreign_keys = ON;           -- Enforce relational constraint checks
PRAGMA busy_timeout = 15000;        -- 15-second timeout on lock contention
```

---

## 5. Open Decisions / To Be Finalized

1. **[Configurable] Video Clip Retention Schedule:** Default policy is to retain evidence media for 30 days unless an incident status is marked as `'CONFIRMED'`.
2. **[To Be Decided] Database Migration Tooling:** Standardize on Alembic for tracking SQLAlchemy schema migrations vs. automated `metadata.create_all()` for MVP simplicity.
3. **[Recommended] Default Administrator Account:** Seed database on first run with default credentials (`admin` / `Admin@123`) requiring immediate password update.
