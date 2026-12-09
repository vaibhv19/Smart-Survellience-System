# Phase 03: Database Implementation

**Track:** M4 — Integration / Backend (Vaibhav)
**Depends on:** Phase 02
**Unblocks:** Phase 04 (API layer), Phase 08 (violation persistence)

---

## Purpose
Implement SQLAlchemy 2.0 ORM models, SQLite WAL mode configuration, and database initialization for all 6 core entities.

## Entities
1. `users` — admin and operator accounts with bcrypt hashed passwords
2. `cameras` — registered video sources with status
3. `rule_configurations` — zone polygons, thresholds, enabled flags
4. `violations` — detected potential violations with review status
5. `evidence` — keyframe paths, clip paths, clip status
6. `review_audit_logs` — reviewer actions with timestamps and notes

## Tasks
- [ ] 3.1: Define ORM models in `app/models/`.
- [ ] 3.2: Configure SQLite pragmas: `journal_mode=WAL`, `synchronous=NORMAL`, `foreign_keys=ON`, `busy_timeout=15000`.
- [ ] 3.3: Create database initialization script with table creation.
- [ ] 3.4: Seed initial admin user and test camera records.
- [ ] 3.5: Add composite indexes for common query patterns.
- [ ] 3.6: Verify PostgreSQL compatibility via `DATABASE_URL` env var.

## Acceptance Criteria
- [ ] All 6 tables created with correct columns and indexes.
- [ ] WAL mode enabled (verified via `PRAGMA journal_mode`).
- [ ] Seed script creates admin user and test camera.
- [ ] Switching to PostgreSQL URL works without code changes.

## Done When
Database schema is operational with seed data and WAL mode verified.
