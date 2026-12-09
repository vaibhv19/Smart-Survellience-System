"""Deterministic MP4 video reader emitting video-PTS timestamps via OpenCV."""

from __future__ import annotations

import math
import pathlib
from typing import Iterator, Optional

import cv2
import numpy as np

from contracts import Resolution


def compute_pts_ms(frame_index: int, native_fps: float) -> float:
    """Compute deterministic video PTS in milliseconds from frame index and native FPS."""
    if frame_index < 0:
        raise ValueError(f"frame_index must be >= 0, got {frame_index}")
    if not math.isfinite(native_fps) or native_fps <= 0.0:
        raise ValueError(f"native_fps must be finite and > 0, got {native_fps}")
    return (frame_index / native_fps) * 1000.0


class VideoSource:
    """Reads an .mp4 file sequentially and yields ``(frame_index, pts_ms, frame)``."""

    def __init__(
        self,
        video_path: str | pathlib.Path,
        *,
        fps_override: Optional[float] = None,
    ) -> None:
        self.video_path = pathlib.Path(video_path)
        if not self.video_path.exists():
            raise FileNotFoundError(f"Video file not found: {self.video_path}")

        self._cap = cv2.VideoCapture(str(self.video_path))
        if not self._cap.isOpened():
            raise RuntimeError(f"Failed to open video file: {self.video_path}")

        raw_fps = float(self._cap.get(cv2.CAP_PROP_FPS))
        fps = float(fps_override) if fps_override is not None else raw_fps
        if not math.isfinite(fps) or fps <= 0.0:
            self._cap.release()
            raise ValueError(
                f"Invalid native FPS ({fps!r}) for video {self.video_path}; pass fps_override if needed"
            )

        self.native_fps: float = fps
        self.width: int = int(self._cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height: int = int(self._cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.frame_count: int = int(self._cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self._closed = False

    @property
    def resolution(self) -> Resolution:
        """Return native pixel resolution."""
        return Resolution(width=max(1, self.width), height=max(1, self.height))

    def read_frame(self, frame_index: int = 0) -> np.ndarray:
        """Read a single frame at ``frame_index`` without changing sequential iteration state."""
        if frame_index < 0:
            raise ValueError(f"frame_index must be >= 0, got {frame_index}")
        cap = cv2.VideoCapture(str(self.video_path))
        if not cap.isOpened():
            raise RuntimeError(f"Failed to open video file: {self.video_path}")
        try:
            if frame_index > 0:
                cap.set(cv2.CAP_PROP_POS_FRAMES, float(frame_index))
            ok, frame = cap.read()
            if not ok or frame is None:
                raise RuntimeError(f"Unable to read frame {frame_index} from {self.video_path}")
            return frame
        finally:
            cap.release()

    def close(self) -> None:
        """Release underlying OpenCV capture handle."""
        if not self._closed:
            self._cap.release()
            self._closed = True

    def __enter__(self) -> "VideoSource":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()

    def __iter__(self) -> Iterator[tuple[int, float, np.ndarray]]:
        frame_index = 0
        try:
            while not self._closed:
                ok, frame = self._cap.read()
                if not ok or frame is None:
                    break
                pts_ms = compute_pts_ms(frame_index, self.native_fps)
                yield frame_index, pts_ms, frame
                frame_index += 1
        finally:
            self.close()


def iter_video_frames(
    video_path: str | pathlib.Path,
    *,
    fps_override: Optional[float] = None,
) -> Iterator[tuple[int, float, np.ndarray]]:
    """Convenience generator yielding ``(frame_index, pts_ms, frame)`` from an .mp4."""
    with VideoSource(video_path, fps_override=fps_override) as source:
        yield from source
