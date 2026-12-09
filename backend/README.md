# `backend` Package

Implemented in **Milestone D3** of [solo-demo-plan.md](../docs/04_IMPLEMENTATION_PLAN/solo-demo-plan.md):
- FastAPI REST endpoints + `/ws/alerts` WebSocket hub
- SQLAlchemy 2.0 + SQLite WAL (`Base.metadata.create_all()`, no Alembic)
- Single seeded `ADMIN` user + JWT auth
- Two-phase evidence worker (annotated JPEG + async `8s` H.264 clip with HTTP `206`)
- Single-process background pipeline thread feeding an event queue
