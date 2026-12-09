"""Evidence media endpoints: keyframe JPEG delivery and HTTP 206 byte-range MP4 clip streaming."""

from __future__ import annotations

import pathlib
from typing import Iterator, Optional

from fastapi import APIRouter, Depends, Header, Request
from fastapi.responses import FileResponse, StreamingResponse

from backend.auth import get_media_user
from backend.config import Settings
from backend.errors import APIError
from backend.models import User

router = APIRouter(prefix="/evidence", tags=["Evidence"])

_CHUNK_SIZE = 64 * 1024


def _safe_resolve_file(base_dir: pathlib.Path, filename: str) -> pathlib.Path:
    if not filename or pathlib.Path(filename).name != filename:
        raise APIError(400, "BAD_REQUEST", "Invalid evidence filename.")
    candidate = (base_dir / filename).resolve()
    resolved_base = base_dir.resolve()
    if resolved_base not in candidate.parents or not candidate.is_file():
        raise APIError(404, "RESOURCE_NOT_FOUND", f"Evidence file {filename!r} not found.")
    return candidate


def _parse_byte_range(range_header: str, file_size: int) -> tuple[int, int]:
    if not range_header.startswith("bytes="):
        raise APIError(416, "RANGE_NOT_SATISFIABLE", "Unsupported Range unit; expected bytes=.")
    spec = range_header.removeprefix("bytes=").split(",")[0].strip()
    if "-" not in spec:
        raise APIError(416, "RANGE_NOT_SATISFIABLE", f"Invalid byte range {range_header!r}.")

    start_str, end_str = spec.split("-", 1)
    try:
        if start_str == "":
            suffix_len = int(end_str)
            if suffix_len <= 0:
                raise ValueError("negative suffix")
            start = max(0, file_size - suffix_len)
            end = file_size - 1
        else:
            start = int(start_str)
            end = int(end_str) if end_str != "" else file_size - 1
    except ValueError as exc:
        raise APIError(416, "RANGE_NOT_SATISFIABLE", f"Malformed byte range {range_header!r}.") from exc

    end = min(end, file_size - 1)
    if start < 0 or start > end or start >= file_size:
        raise APIError(416, "RANGE_NOT_SATISFIABLE", f"Requested range {start}-{end} out of bounds.")
    return start, end


def _iter_file_slice(path: pathlib.Path, start: int, end: int) -> Iterator[bytes]:
    remaining = end - start + 1
    with path.open("rb") as handle:
        handle.seek(start)
        while remaining > 0:
            chunk = handle.read(min(_CHUNK_SIZE, remaining))
            if not chunk:
                break
            remaining -= len(chunk)
            yield chunk


@router.get("/keyframes/{filename}")
def get_keyframe(
    filename: str,
    request: Request,
    _user: User = Depends(get_media_user),
) -> FileResponse:
    """Serve an annotated JPEG keyframe snapshot."""
    settings: Settings = request.app.state.settings
    file_path = _safe_resolve_file(settings.keyframes_dir, filename)
    return FileResponse(path=file_path, media_type="image/jpeg")


@router.get("/clips/{filename}")
def stream_clip(
    filename: str,
    request: Request,
    range_header: Optional[str] = Header(default=None, alias="Range"),
    _user: User = Depends(get_media_user),
):
    """Stream an H.264 MP4 evidence clip supporting HTTP 206 Partial Content byte ranges."""
    settings: Settings = request.app.state.settings
    file_path = _safe_resolve_file(settings.clips_dir, filename)
    file_size = file_path.stat().st_size

    if range_header is None:
        return FileResponse(
            path=file_path,
            media_type="video/mp4",
            headers={"Accept-Ranges": "bytes"},
        )

    start, end = _parse_byte_range(range_header, file_size)
    content_length = end - start + 1
    headers = {
        "Content-Range": f"bytes {start}-{end}/{file_size}",
        "Accept-Ranges": "bytes",
        "Content-Length": str(content_length),
    }
    return StreamingResponse(
        _iter_file_slice(file_path, start, end),
        status_code=206,
        media_type="video/mp4",
        headers=headers,
    )
