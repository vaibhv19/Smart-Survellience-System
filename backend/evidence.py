"""Two-phase evidence generation without rolling frame buffers.

Phase 1 renders an annotated JPEG keyframe from the trigger frame immediately.
Phase 2 cuts an 8s H.264 (+faststart) clip directly from the source .mp4 via ffmpeg
using [max(0, trigger_pts_ms - 3000), min(duration_ms, trigger_pts_ms + 5000)] in a worker thread.
"""

from __future__ import annotations

import logging
import pathlib
import shutil
import subprocess
from concurrent.futures import Future, ThreadPoolExecutor
from datetime import datetime, timezone
from typing import Optional, Sequence

import cv2
import imageio_ffmpeg
import numpy as np
from sqlalchemy.orm import Session, sessionmaker

from backend.config import Settings
from backend.models import Evidence
from backend.ws import ConnectionManager
from contracts import (
    ClipMetadata,
    ClipReadyData,
    ClipReadyMessage,
    ClipStatus,
    PotentialViolationEvent,
    Resolution,
    RuleConfiguration,
)
from vision.debug_draw import draw_zone_polygons, norm_bbox_to_pixels, norm_point_to_pixel

logger = logging.getLogger(__name__)


def find_ffmpeg_exe() -> str:
    """Resolve system ffmpeg executable, falling back to imageio-ffmpeg binary."""
    return shutil.which("ffmpeg") or imageio_ffmpeg.get_ffmpeg_exe()


def probe_video_info(video_path: pathlib.Path) -> tuple[float, int, int, float]:
    """Return ``(native_fps, width, height, duration_ms)`` from an .mp4 file."""
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open source video for clip extraction: {video_path}")
    try:
        fps = float(cap.get(cv2.CAP_PROP_FPS)) or 30.0
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) or 640
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) or 360
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 0
        duration_ms = (frame_count / fps) * 1000.0 if (fps > 0.0 and frame_count > 0) else 0.0
        return fps, width, height, duration_ms
    finally:
        cap.release()


def compute_clamped_clip_bounds_ms(
    trigger_pts_ms: float,
    video_duration_ms: float,
    pre_roll_ms: float = 3000.0,
    post_roll_ms: float = 5000.0,
) -> tuple[float, float]:
    """Clamp ``[trigger_pts_ms - pre_roll_ms, trigger_pts_ms + post_roll_ms]`` to video bounds."""
    raw_start = max(0.0, trigger_pts_ms - pre_roll_ms)
    raw_end = trigger_pts_ms + post_roll_ms
    if video_duration_ms > 0.0:
        end_ms = min(video_duration_ms, raw_end)
        start_ms = min(raw_start, max(0.0, end_ms - 200.0))
        return start_ms, max(start_ms + 100.0, end_ms)
    return raw_start, max(raw_start + 100.0, raw_end)


def render_keyframe_image(
    trigger_frame: Optional[np.ndarray],
    event: PotentialViolationEvent,
    *,
    rules_for_camera: Sequence[RuleConfiguration] = (),
    fallback_video_path: Optional[pathlib.Path] = None,
) -> np.ndarray:
    """Create annotated BGR frame showing zones, trigger bbox, foot point, and non-punitive HUD."""
    frame = trigger_frame.copy() if trigger_frame is not None else None
    if frame is None and fallback_video_path is not None and fallback_video_path.exists():
        cap = cv2.VideoCapture(str(fallback_video_path))
        if cap.isOpened():
            try:
                if event.trigger_frame_index > 0:
                    cap.set(cv2.CAP_PROP_POS_FRAMES, float(event.trigger_frame_index))
                ok, read_img = cap.read()
                if ok and read_img is not None:
                    frame = read_img
            finally:
                cap.release()

    if frame is None:
        frame = np.full((360, 640, 3), 28, dtype=np.uint8)

    if rules_for_camera:
        frame = draw_zone_polygons(frame, rules_for_camera, copy=True)

    height, width = frame.shape[:2]
    x1, y1, x2, y2 = norm_bbox_to_pixels(event.spatial_context.bounding_box_normalized, width, height)
    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 140, 255), 2)

    fx, fy = norm_point_to_pixel(event.spatial_context.trigger_point_normalized, width, height)
    cv2.circle(frame, (fx, fy), 5, (0, 60, 255), -1, lineType=cv2.LINE_AA)

    header = (
        f"Potential Violation: {event.rule_type.value} | "
        f"Track #{event.primary_track_id} | "
        f"PTS {event.trigger_pts_ms:.0f}ms | Review Required"
    )
    cv2.rectangle(frame, (0, 0), (width, 28), (18, 18, 18), -1)
    cv2.putText(frame, header, (10, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
    return frame


class EvidenceService:
    """Manages Phase 1 keyframe generation and Phase 2 async direct FFmpeg clip cutting."""

    def __init__(
        self,
        settings: Settings,
        session_factory: sessionmaker[Session],
        ws_manager: ConnectionManager,
        *,
        max_workers: int = 2,
    ) -> None:
        self.settings = settings
        self.session_factory = session_factory
        self.ws_manager = ws_manager
        self._executor = ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="evidence-ffmpeg")

    def ensure_dirs(self) -> None:
        """Create keyframe and clip directories if missing."""
        self.settings.keyframes_dir.mkdir(parents=True, exist_ok=True)
        self.settings.clips_dir.mkdir(parents=True, exist_ok=True)

    def keyframe_path_for(self, violation_id: str) -> pathlib.Path:
        return self.settings.keyframes_dir / f"KEY_{violation_id}.jpg"

    def clip_path_for(self, violation_id: str) -> pathlib.Path:
        return self.settings.clips_dir / f"CLIP_{violation_id}.mp4"

    def save_keyframe(
        self,
        event: PotentialViolationEvent,
        trigger_frame: Optional[np.ndarray],
        *,
        rules_for_camera: Sequence[RuleConfiguration] = (),
        fallback_video_path: Optional[pathlib.Path] = None,
    ) -> pathlib.Path:
        """Phase 1: annotate and persist trigger keyframe JPEG immediately."""
        self.ensure_dirs()
        annotated = render_keyframe_image(
            trigger_frame,
            event,
            rules_for_camera=rules_for_camera,
            fallback_video_path=fallback_video_path,
        )
        out_path = self.keyframe_path_for(event.violation_id)
        ok, encoded = cv2.imencode(".jpg", annotated, [int(cv2.IMWRITE_JPEG_QUALITY), 90])
        if not ok:
            raise RuntimeError(f"Failed to JPEG-encode keyframe for {event.violation_id}")
        out_path.write_bytes(encoded.tobytes())
        return out_path

    def submit_clip_job(
        self,
        *,
        violation_id: str,
        source_video_path: Optional[pathlib.Path],
        trigger_pts_ms: float,
    ) -> Future:
        """Phase 2: schedule asynchronous FFmpeg H.264 clip cut on a worker thread."""
        return self._executor.submit(
            self._generate_clip_worker,
            violation_id,
            source_video_path,
            trigger_pts_ms,
        )

    def _generate_clip_worker(
        self,
        violation_id: str,
        source_video_path: Optional[pathlib.Path],
        trigger_pts_ms: float,
    ) -> None:
        self.ensure_dirs()
        clip_path = self.clip_path_for(violation_id)
        try:
            if source_video_path is None or not source_video_path.exists():
                raise FileNotFoundError(f"Source video unavailable: {source_video_path}")

            _fps, width, height, duration_ms = probe_video_info(source_video_path)
            start_ms, end_ms = compute_clamped_clip_bounds_ms(
                trigger_pts_ms,
                duration_ms,
                pre_roll_ms=self.settings.clip_pre_roll_seconds * 1000.0,
                post_roll_ms=self.settings.clip_post_roll_seconds * 1000.0,
            )
            clip_duration_s = max(0.1, (end_ms - start_ms) / 1000.0)
            ffmpeg_exe = find_ffmpeg_exe()

            cmd = [
                ffmpeg_exe,
                "-y",
                "-ss",
                f"{start_ms / 1000.0:.3f}",
                "-i",
                str(source_video_path),
                "-t",
                f"{clip_duration_s:.3f}",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                "-an",
                str(clip_path),
            ]
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60, check=False)
            if proc.returncode != 0 or not clip_path.exists() or clip_path.stat().st_size == 0:
                raise RuntimeError(
                    f"ffmpeg exited with {proc.returncode}: {proc.stderr[-500:] if proc.stderr else ''}"
                )

            meta = ClipMetadata(
                duration_seconds=round(clip_duration_s, 3),
                codec="h264",
                resolution=Resolution(width=width, height=height),
                start_pts_ms=round(start_ms, 2),
                end_pts_ms=round(end_ms, 2),
            )
            with self.session_factory() as db:
                row = db.query(Evidence).filter(Evidence.violation_id == violation_id).first()
                if row is not None:
                    row.clip_path = str(clip_path)
                    row.clip_status = ClipStatus.READY.value
                    row.clip_duration_seconds = meta.duration_seconds
                    row.clip_metadata = meta.model_dump()
                    db.commit()

            msg = ClipReadyMessage(
                event_type="CLIP_READY",
                timestamp=datetime.now(timezone.utc),
                data=ClipReadyData(
                    violation_id=violation_id,
                    clip_url=f"/api/v1/evidence/clips/{clip_path.name}",
                    clip_status=ClipStatus.READY,
                    duration_seconds=meta.duration_seconds,
                ),
            )
            self.ws_manager.broadcast_sync(msg.model_dump(mode="json"))

        except Exception as exc:
            logger.warning("Evidence Phase 2 failed for %s (keeping keyframe): %s", violation_id, exc)
            try:
                with self.session_factory() as db:
                    row = db.query(Evidence).filter(Evidence.violation_id == violation_id).first()
                    if row is not None:
                        row.clip_status = ClipStatus.FAILED.value
                        db.commit()
            except Exception as db_exc:  # pragma: no cover
                logger.error("Failed to mark clip_status=FAILED for %s: %s", violation_id, db_exc)

    def shutdown(self, wait: bool = False) -> None:
        """Stop worker thread pool cleanly during shutdown."""
        self._executor.shutdown(wait=wait)
