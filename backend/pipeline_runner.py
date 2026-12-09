"""Background single-process video pipeline runner feeding the violation ingestion queue.

Reads configured RECORDED_FILE cameras sequentially via vision/video_source ->
vision/detector_tracker -> rules.engine and passes ONLY the trigger frame and
trigger_pts_ms (via PotentialViolationEvent) to the ingestion queue (no rolling buffer).
"""

from __future__ import annotations

import logging
import pathlib
import threading
import time
from typing import Optional

import cv2
import numpy as np
from sqlalchemy.orm import Session, sessionmaker

from backend.config import Settings
from backend.ingest import QueuedViolation, ViolationIngestor
from backend.models import Camera, RuleConfigRecord
from contracts import RuleConfiguration, RuleGeometry, RuleParameters
from rules import RuleEngine
from vision.detector_tracker import DetectorTracker, load_inference_config
from vision.video_source import VideoSource

logger = logging.getLogger(__name__)


class PipelineRunner:
    """Runs VideoSource -> DetectorTracker -> RuleEngine in a daemon thread."""

    def __init__(
        self,
        settings: Settings,
        session_factory: sessionmaker[Session],
        ingestor: ViolationIngestor,
    ) -> None:
        self.settings = settings
        self.session_factory = session_factory
        self.ingestor = ingestor

        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._loop_video: bool = True
        self._frames_processed: int = 0
        self._events_queued: int = 0
        self._active_cameras: list[str] = []
        self._latest_frames: dict[str, np.ndarray] = {}

    @property
    def is_running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def status(self) -> dict[str, object]:
        with self._lock:
            return {
                "running": self.is_running,
                "loop_video": self._loop_video,
                "active_cameras": list(self._active_cameras),
                "frames_processed": self._frames_processed,
                "events_queued": self._events_queued,
            }

    def get_snapshot_jpeg(self, camera_id: str, fallback_video_uri: Optional[str] = None) -> Optional[bytes]:
        """Return latest captured frame as JPEG bytes, or frame 0 from ``fallback_video_uri``."""
        with self._lock:
            frame = self._latest_frames.get(camera_id)
            img = frame.copy() if frame is not None else None

        if img is None and fallback_video_uri:
            video_path = pathlib.Path(fallback_video_uri)
            if video_path.exists():
                try:
                    img = VideoSource(video_path).read_frame(0)
                except Exception as exc:
                    logger.warning("Snapshot fallback read failed for %s: %s", camera_id, exc)
                    return None

        if img is None:
            return None

        ok, buf = cv2.imencode(".jpg", img, [int(cv2.IMWRITE_JPEG_QUALITY), 88])
        return buf.tobytes() if ok else None

    def start(self, *, loop_video: bool = True) -> bool:
        """Start background pipeline thread; returns True if started, False if already running."""
        with self._lock:
            if self.is_running:
                return False
            self._loop_video = loop_video
            self._stop_event.clear()
            self._thread = threading.Thread(
                target=self._run,
                name="surveillance-pipeline",
                daemon=True,
            )
            self._thread.start()
            return True

    def stop(self, timeout: float = 5.0) -> bool:
        """Signal the pipeline thread to stop and join up to ``timeout`` seconds."""
        self._stop_event.set()
        thread = self._thread
        if thread is not None and thread.is_alive():
            thread.join(timeout=timeout)
        self._thread = None
        return True

    def _load_active_cameras_and_engine(self) -> tuple[list[tuple[str, pathlib.Path]], RuleEngine]:
        cameras: list[tuple[str, pathlib.Path]] = []
        rule_configs: list[RuleConfiguration] = []

        with self.session_factory() as db:
            cam_rows = (
                db.query(Camera)
                .filter(Camera.is_active.is_(True), Camera.source_type == "RECORDED_FILE")
                .all()
            )
            for cam in cam_rows:
                video_path = pathlib.Path(cam.source_uri)
                if video_path.exists():
                    cameras.append((cam.camera_id, video_path))
                else:
                    logger.warning("Skipping camera %s; video missing: %s", cam.camera_id, video_path)

            rule_rows = db.query(RuleConfigRecord).filter(RuleConfigRecord.is_enabled.is_(True)).all()
            for r in rule_rows:
                rule_configs.append(
                    RuleConfiguration(
                        rule_id=r.rule_id,
                        camera_id=r.camera_id,
                        rule_type=r.rule_type,
                        is_enabled=r.is_enabled,
                        geometry=RuleGeometry(**r.geometry_data),
                        parameters=RuleParameters(**r.parameters),
                    )
                )

        return cameras, RuleEngine(rule_configs)

    def _run(self) -> None:
        try:
            inf_cfg = load_inference_config(self.settings.inference_config_path)
            cameras, engine = self._load_active_cameras_and_engine()
            with self._lock:
                self._active_cameras = [cam_id for cam_id, _ in cameras]

            if not cameras:
                logger.warning("PipelineRunner started with 0 playable video files.")
                return

            tracker = DetectorTracker(config=inf_cfg)

            while not self._stop_event.is_set():
                for camera_id, video_path in cameras:
                    if self._stop_event.is_set():
                        break
                    tracker.reset_frame_state()
                    try:
                        with VideoSource(video_path) as source:
                            for frame_index, pts_ms, frame in source:
                                if self._stop_event.is_set():
                                    break
                                with self._lock:
                                    self._latest_frames[camera_id] = frame

                                result = tracker.process_frame(
                                    frame,
                                    camera_id=camera_id,
                                    fps=source.native_fps,
                                    frame_index=frame_index,
                                    pts_timestamp_ms=pts_ms,
                                )
                                events = engine.evaluate(result.tracked_frame, camera_id)

                                with self._lock:
                                    self._frames_processed += 1
                                    self._events_queued += len(events)

                                for ev in events:
                                    self.ingestor.enqueue(
                                        QueuedViolation(
                                            event=ev,
                                            trigger_frame=frame.copy(),
                                            source_video_path=video_path,
                                        )
                                    )
                    except Exception as exc:
                        logger.exception("Pipeline error on camera %s (%s): %s", camera_id, video_path, exc)

                if not self._loop_video:
                    break
                time.sleep(0.05)
        finally:
            with self._lock:
                self._active_cameras = []
