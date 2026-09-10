# Phase 03 — Database Implementation

**Document ID:** `M4-PHASE-03`  
**Track:** M4 — Integration / Backend / System Engineer (Vaibhav)
**Estimated Duration:** Days 7–10 (Stage 2 Master Timeline)  
**Deliverables:** SQLAlchemy 2.0 Declarative Models, Alembic database migration environment, database session factory with SQLite concurrency PRAGMAs, composite performance indexes, and database bootstrap/seed script.

---

## 1. Phase Objective
Implement the relational database schema strictly according to `DATABASE_SCHEMA.md`. This phase creates the SQLAlchemy 2.0 declarative entity models (`users`, `cameras`, `rule_configurations`, `violations`, `evidence`, `review_audit_logs`), configures SQLite for zero-configuration local development while preserving 100% portability to PostgreSQL, sets up Alembic database migrations, applies required relational indexes, and implements an automated database seed script.

---

## 2. Why This Phase Exists
A surveillance system demands strict ACID transaction guarantees and immutable audit trails. When an AI rule violation is detected or an administrator reviews an incident, records must be permanently stored with referential integrity. Phase 03 guarantees:
- Complete relational consistency across cameras, rules, violations, evidence, and audit logs.
- Performance optimization: composite indexes on `(camera_id, review_status, created_at)` allow instantaneous queries even with thousands of records.
- SQLite concurrency hardening: connection hooks enforce Write-Ahead Logging (WAL) and busy timeouts to eliminate write-lock collisions during concurrent ingestion and proctor reviews.
- Seamless developer bootstrap: a single seed command populates realistic test data enabling immediate API and frontend testing.

---

## 3. Prerequisites
- Completion of Phase 01 (Environment Setup) and Phase 02 (Application Foundation).
- Authoritative relational schema specification in [Database Schema Specification (`DATABASE_SCHEMA.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/DATABASE_SCHEMA.md).

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** Class names and confidence score precision.
- **M2 Dependency (Tracking & Rule Engine):** Primary track IDs, dwell time values, and polygon vertex JSON formats.
- **M3 Dependency (Frontend / Dashboard):** Review status enums and query filter fields.
- **External & System Dependencies:** SQLAlchemy 2.0, Alembic, SQLite3.

---

## 5. Inputs
- Table specifications and relationships from `DATABASE_SCHEMA.md` Section 3:
  - `users`: `user_id` (`VARCHAR(36)` PK), `username` (`VARCHAR(50)` UK), `password_hash` (`VARCHAR(255)`), `full_name` (`VARCHAR(100)`), `role` (`VARCHAR(20)`), `is_active` (`BOOLEAN`), `created_at` (`DATETIME`).
  - `cameras`: `camera_id` (`VARCHAR(50)` PK), `display_name` (`VARCHAR(100)`), `source_type` (`VARCHAR(20)`), `source_uri` (`VARCHAR(500)`), `native_fps` (`FLOAT`), `resolution_width` (`INTEGER`), `resolution_height` (`INTEGER`), `is_active` (`BOOLEAN`), `created_at` (`DATETIME`).
  - `rule_configurations`: `rule_id` (`VARCHAR(50)` PK), `camera_id` (`VARCHAR(50)` FK), `rule_type` (`VARCHAR(50)`), `target_class` (`VARCHAR(30)`), `geometry_data` (`JSON`), `parameters` (`JSON`), `is_enabled` (`BOOLEAN`), `updated_at` (`DATETIME`).
  - `violations`: `violation_id` (`VARCHAR(36)` PK), `camera_id` (`VARCHAR(50)` FK), `rule_id` (`VARCHAR(50)` FK), `rule_type` (`VARCHAR(50)`), `severity` (`VARCHAR(20)`), `review_status` (`VARCHAR(30)`), `primary_track_id` (`INTEGER`), `trigger_frame_index` (`INTEGER`), `trigger_pts_ms` (`FLOAT`), `confidence_score` (`FLOAT`), `spatial_context` (`JSON`), `behavior_metadata` (`JSON`), `created_at` (`DATETIME`), `updated_at` (`DATETIME`).
  - `evidence`: `evidence_id` (`VARCHAR(36)` PK), `violation_id` (`VARCHAR(36)` FK, UK), `keyframe_path` (`VARCHAR(500)`), `clip_path` (`VARCHAR(500)`), `clip_status` (`VARCHAR(20)`), `clip_duration_seconds` (`FLOAT`), `clip_metadata` (`JSON`), `created_at` (`DATETIME`).
  - `review_audit_logs`: `log_id` (`INTEGER` PK AUTOINCREMENT), `violation_id` (`VARCHAR(36)` FK), `user_id` (`VARCHAR(36)` FK), `previous_status` (`VARCHAR(30)`), `new_status` (`VARCHAR(30)`), `review_notes` (`TEXT`), `action_timestamp` (`DATETIME`).

---

## 6. Detailed Implementation Tasks

### 6.1 Database Engine & SQLite Concurrency PRAGMAs (`app/db/session.py`)
Configure SQLAlchemy engine with mandatory SQLite PRAGMAs defined in `DATABASE_SCHEMA.md` Section 4:
```python
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from app.core.config import settings

connect_args = {"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    echo=False,
)

# Enforce SQLite PRAGMAs for high concurrency and relational integrity
if "sqlite" in settings.DATABASE_URL:
    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA journal_mode = WAL;")
        cursor.execute("PRAGMA synchronous = NORMAL;")
        cursor.execute("PRAGMA foreign_keys = ON;")
        cursor.execute("PRAGMA busy_timeout = 15000;")
        cursor.close()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

### 6.2 Declarative Entity Models (`app/models/`)
Implement models matching exact column specifications:
- **`user.py`:** Table `users` (`user_id`, `username`, `password_hash`, `full_name`, `role`, `is_active`, `created_at`).
- **`camera.py`:** Table `cameras` (`camera_id` `VARCHAR(50)` PK, `display_name`, `source_type`, `source_uri`, `native_fps`, `resolution_width`, `resolution_height`, `is_active`, `created_at`).
- **`rule.py`:** Table `rule_configurations` (`rule_id` `VARCHAR(50)` PK, `camera_id` `VARCHAR(50)` FK, `rule_type`, `target_class`, `geometry_data`, `parameters`, `is_enabled`, `updated_at`).
- **`violation.py`:** Table `violations` (`violation_id` `VARCHAR(36)` PK, `camera_id` `VARCHAR(50)` FK, `rule_id` `VARCHAR(50)` FK, `rule_type`, `severity`, `review_status`, `primary_track_id`, `trigger_frame_index`, `trigger_pts_ms`, `confidence_score`, `spatial_context`, `behavior_metadata`, `created_at`, `updated_at`).
  - Indexes: `idx_violations_camera_id`, `idx_violations_review_status`, `idx_violations_created_at`, `idx_violations_rule_type`, `idx_violations_cam_status_time`.
- **`evidence.py`:** Table `evidence` (`evidence_id` `VARCHAR(36)` PK, `violation_id` `VARCHAR(36)` FK UK, `keyframe_path`, `clip_path`, `clip_status`, `clip_duration_seconds`, `clip_metadata`, `created_at`).
- **`audit.py`:** Table `review_audit_logs` (`log_id` `INTEGER` PK AUTOINCREMENT, `violation_id` `VARCHAR(36)` FK, `user_id` `VARCHAR(36)` FK, `previous_status`, `new_status`, `review_notes`, `action_timestamp`).

### 6.3 Alembic Migration Configuration
- Configure `alembic/env.py` to import `Base.metadata`.
- Generate baseline migration: `alembic revision --autogenerate -m "Initial schema setup"`.
- Apply migration: `alembic upgrade head`.

### 6.4 Database Seeding Script (`scripts/seed_db.py`)
Create automated bootstrap script inserting:
1. Default Admin user: `chief_proctor` (Password: `SecurePassword123!`, Role: `ADMIN`).
2. Default Operator user: `guard_shift_1` (Password: `SecurePassword123!`, Role: `OPERATOR`).
3. Default Faculty user: `prof_sharma` (Password: `SecurePassword123!`, Role: `FACULTY`).
4. 3 Campus Cameras: `CAM_CORRIDOR_01` (Academic Block A), `CAM_GATE_01` (Main Gate), `CAM_EXAM_01` (Exam Hall).
5. Initial Rules: `RC_SERVER_ROOM_01` (Restricted Area), `RC_GATE_HELMET_01` (Helmet), `RC_EXAM_PHONE_01` (Phone).
6. 5 Sample Potential Violations with mock evidence links.

---

## 7. Expected Technical Outputs
1. Complete SQLAlchemy declarative models in `app/models/` matching `DATABASE_SCHEMA.md` exactly.
2. Working Alembic migration history generating clean tables.
3. SQLite database with WAL mode and foreign key enforcement at `data/surveillance.db`.
4. Automated seed script creating test accounts, cameras, rules, and sample incidents.

---

## 8. Files, Modules, and Components Created or Modified
- `backend/app/db/session.py`
- `backend/app/models/__init__.py`
- `backend/app/models/user.py`
- `backend/app/models/camera.py`
- `backend/app/models/rule.py`
- `backend/app/models/violation.py`
- `backend/app/models/evidence.py`
- `backend/app/models/audit.py`
- `backend/alembic.ini`
- `backend/alembic/env.py`
- `backend/scripts/seed_db.py`

---

## 9. Data and API Requirements
- Conforms strictly to table definitions in `DATABASE_SCHEMA.md` Section 3.

---

## 10. Integration Points
- Upstream: Consumes schema definitions from `DATABASE_SCHEMA.md`.
- Downstream: Supplies data layer to Phase 04 (APIs), Phase 05 (Auth), and Phase 08 (Violations).

---

## 11. Acceptance Criteria
- [ ] Running `alembic upgrade head` creates all 6 tables with correct primary keys, foreign keys, and indexes.
- [ ] Running `python scripts/seed_db.py` executes without error and inserts test users, cameras, rules, and sample violations.
- [ ] SQLite connection PRAGMAs enforce `foreign_keys=ON`, `journal_mode=WAL`, and `busy_timeout=15000`.
- [ ] Attempting to insert a duplicate username raises an integrity constraint violation.
- [ ] Querying `violations` filtered by `camera_id` and `review_status` utilizes the composite index `idx_violations_cam_status_time`.

---

## 12. Tests and Verification
- Write unit tests in `tests/unit/test_models.py` verifying model instantiation, relationship loading, and JSON serialization.
- Test foreign key cascade behavior when a violation is deleted (associated evidence record is cascaded).

---

## 13. Parallel Work Possible with Other Members
- M3 can inspect the seeded database to confirm mock API fixtures match exact field names.
- M4 continues with API endpoint construction.

---

## 14. What This Phase Unblocks
- Unblocks Phase 04 (API Layer & Data Access) and Phase 05 (Authentication & RBAC).

---

## 15. Potential Blockers and Failure Modes
- Database file locked error in SQLite during concurrent write tests (Mitigation: WAL mode and busy timeout configured in session engine).

---

## 16. Fallback Approach If Dependencies Are Unavailable
If Alembic encounters migration conflict during early prototyping, the helper script `init_db.py` provides `Base.metadata.create_all(bind=engine)` as a direct fallback.

---

## 17. Documentation Requirements
- Document database initialization commands, Alembic migration workflow, and seed account credentials in `backend/README.md`.
