"""Admin pipeline control endpoints: POST /api/v1/pipeline/start and /stop."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, Request

from backend.auth import require_admin
from backend.models import User
from backend.pipeline_runner import PipelineRunner
from backend.schemas import PipelineStatusResponse

router = APIRouter(prefix="/pipeline", tags=["Pipeline"])


@router.post("/start", response_model=PipelineStatusResponse)
def start_pipeline(
    request: Request,
    loop_video: bool = Query(default=True),
    _admin: User = Depends(require_admin),
) -> PipelineStatusResponse:
    """Start the background video detection + rule pipeline thread (ADMIN only)."""
    pipeline: PipelineRunner = request.app.state.pipeline_runner
    pipeline.start(loop_video=loop_video)
    return PipelineStatusResponse(**pipeline.status())


@router.post("/stop", response_model=PipelineStatusResponse)
def stop_pipeline(
    request: Request,
    _admin: User = Depends(require_admin),
) -> PipelineStatusResponse:
    """Stop the background video detection + rule pipeline thread (ADMIN only)."""
    pipeline: PipelineRunner = request.app.state.pipeline_runner
    pipeline.stop()
    return PipelineStatusResponse(**pipeline.status())
