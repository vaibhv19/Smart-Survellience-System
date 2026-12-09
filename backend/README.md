# `backend` Package

Single-process FastAPI + SQLite WAL backend, async direct-cut FFmpeg evidence pipeline, and WebSocket alert hub (**Milestone D3** + **D5/D6** demo runner wiring).

## Modules
- [app.py](app.py): FastAPI application factory (`create_app`), lifespan DB initialization (`Base.metadata.create_all()`), idempotent seeding, background worker orchestration, and `/ws/alerts` endpoint.
- [config.py](config.py), [database.py](database.py), [models.py](models.py), [seed.py](seed.py): `.env` settings (`AUTO_START_PIPELINE`, `PIPELINE_LOOP_VIDEO`), SQLite WAL pragmas (`journal_mode=WAL`, `synchronous=NORMAL`, `foreign_keys=ON`, `busy_timeout=15000`), ORM tables (`users`, `cameras`, `rule_configurations`, `violations`, `evidence`, `review_audit_logs`), and seeding of one `ADMIN` user + YAML cameras/rules.
- [auth.py](auth.py), [errors.py](errors.py), [schemas.py](schemas.py): `passlib[bcrypt]` password hashing, HS256 JWT tokens, `get_media_user` (`Bearer` header or `?token=<jwt>` query param), `require_reviewer` (`ADMIN` or `OPERATOR`), `require_admin`, and spec-compliant JSON error envelopes (`error_code`, `message`, `timestamp`).
- [evidence.py](evidence.py): Two-phase evidence worker **without** an in-memory rolling frame buffer:
  - Phase 1: Renders annotated trigger frame JPEG (`storage/keyframes/KEY_<violation_id>.jpg`).
  - Phase 2: Cuts `8s` H.264 `yuv420p` (`-movflags +faststart`) clips directly from the source `.mp4` over `[max(0, trigger_pts_ms - 3000), min(duration_ms, trigger_pts_ms + 5000)]` in a worker thread (`shutil.which('ffmpeg')` or `imageio-ffmpeg`), updating `clip_status` to `READY` or `FAILED` (preserving keyframe on failure).
- [ingest.py](ingest.py), [ws.py](ws.py), [pipeline_runner.py](pipeline_runner.py): Thread-safe event queue with `30s` cooldown deduplication per `(camera_id, rule_type, primary_track_id)`, thread-safe `/ws/alerts` broadcasts (`NEW_INCIDENT`, `CLIP_READY`), and background `VideoSource -> DetectorTracker -> RuleEngine` loop.
- [routes/](routes): `auth.py`, `cameras.py`, `violations.py` (filters, pagination, validated review transitions + immutable audit logs), `evidence.py` (HTTP `206 Partial Content` clip byte-range streaming), `statistics.py`, and `pipeline.py` (`POST /api/v1/pipeline/start` and `/stop`).

## Run & Test Commands
- **Demo Launcher (auto-seeds & starts pipeline loop):** `python scripts/run_demo.py` (or `make demo`)
- **Reset DB & Storage:** `python scripts/reset_demo.py`
- **Integration Tests:** `python -m pytest backend/tests` (`5` passing `TestClient` tests covering SQLite WAL pragmas, auth, WebSocket `NEW_INCIDENT` + cooldown, filters, review + immutable audit log, real FFmpeg clip extraction, HTTP `206` byte-range streaming, and `FAILED` fallback).
