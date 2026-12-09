"""FastAPI application entrypoint wiring SQLite WAL, seed data, REST routes, /ws/alerts, and workers."""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from backend.auth import hash_password
from backend.config import Settings, get_settings
from backend.database import create_db_engine, init_db
from backend.errors import register_exception_handlers
from backend.evidence import EvidenceService
from backend.ingest import ViolationIngestor
from backend.pipeline_runner import PipelineRunner
from backend.routes import auth, cameras, evidence, pipeline, statistics, violations
from backend.seed import seed_database
from backend.ws import ConnectionManager


def create_app(settings: Optional[Settings] = None) -> FastAPI:
    """Construct and configure the FastAPI application instance."""
    resolved_settings = settings or get_settings()
    engine, session_factory = create_db_engine(resolved_settings.database_url)
    ws_manager = ConnectionManager()
    evidence_service = EvidenceService(resolved_settings, session_factory, ws_manager)
    ingestor = ViolationIngestor(
        resolved_settings,
        session_factory,
        evidence_service,
        ws_manager,
    )
    pipeline_runner = PipelineRunner(resolved_settings, session_factory, ingestor)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        ws_manager.set_event_loop(asyncio.get_running_loop())
        init_db(engine)
        with session_factory() as db:
            seed_database(db, resolved_settings, hash_password)
        ingestor.start()
        if resolved_settings.auto_start_pipeline:
            pipeline_runner.start(loop_video=resolved_settings.pipeline_loop_video)
        try:
            yield
        finally:
            pipeline_runner.stop()
            ingestor.stop()
            evidence_service.shutdown(wait=False)
            engine.dispose()

    app = FastAPI(
        title="Campus AI Surveillance Demo API",
        version="0.1.0",
        description=(
            "Single-process backend for potential rule violation review, "
            "two-phase FFmpeg evidence, and WebSocket alerts."
        ),
        lifespan=lifespan,
    )

    app.state.settings = resolved_settings
    app.state.engine = engine
    app.state.session_factory = session_factory
    app.state.ws_manager = ws_manager
    app.state.evidence_service = evidence_service
    app.state.ingestor = ingestor
    app.state.pipeline_runner = pipeline_runner

    app.add_middleware(
        CORSMiddleware,
        allow_origins=resolved_settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_exception_handlers(app)

    api_prefix = "/api/v1"
    app.include_router(auth.router, prefix=api_prefix)
    app.include_router(cameras.router, prefix=api_prefix)
    app.include_router(violations.router, prefix=api_prefix)
    app.include_router(evidence.router, prefix=api_prefix)
    app.include_router(statistics.router, prefix=api_prefix)
    app.include_router(pipeline.router, prefix=api_prefix)

    @app.websocket("/ws/alerts")
    async def alerts_websocket(websocket: WebSocket) -> None:
        await ws_manager.connect(websocket)
        try:
            while True:
                await websocket.receive_text()
        except WebSocketDisconnect:
            ws_manager.disconnect(websocket)
        except Exception:
            ws_manager.disconnect(websocket)

    return app


app = create_app()
