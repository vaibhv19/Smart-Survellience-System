"""Camera endpoints: GET /api/v1/cameras and GET /api/v1/cameras/{camera_id}/snapshot."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.orm import Session

from backend.auth import get_current_user, get_db
from backend.errors import APIError
from backend.models import Camera, User
from backend.pipeline_runner import PipelineRunner
from backend.schemas import CameraOut
from contracts import Resolution

router = APIRouter(prefix="/cameras", tags=["Cameras"])


@router.get("", response_model=list[CameraOut])
def list_cameras(
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[CameraOut]:
    """List registered video sources."""
    rows = db.query(Camera).order_by(Camera.camera_id.asc()).all()
    return [
        CameraOut(
            camera_id=cam.camera_id,
            display_name=cam.display_name,
            source_type=cam.source_type,
            source_uri=cam.source_uri,
            native_fps=cam.native_fps,
            resolution=Resolution(width=cam.resolution_width, height=cam.resolution_height),
            is_active=cam.is_active,
        )
        for cam in rows
    ]


@router.get("/{camera_id}/snapshot")
def get_camera_snapshot(
    camera_id: str,
    request: Request,
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    """Return latest captured JPEG frame or initial reference frame for a camera."""
    cam = db.get(Camera, camera_id)
    if cam is None:
        raise APIError(404, "RESOURCE_NOT_FOUND", f"Camera {camera_id!r} not found.")

    pipeline: PipelineRunner = request.app.state.pipeline_runner
    jpeg_bytes = pipeline.get_snapshot_jpeg(camera_id, fallback_video_uri=cam.source_uri)
    if jpeg_bytes is None:
        raise APIError(
            404,
            "RESOURCE_NOT_FOUND",
            f"No decoded frame available for camera {camera_id!r}.",
        )
    return Response(content=jpeg_bytes, media_type="image/jpeg")
