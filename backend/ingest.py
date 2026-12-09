"""Thread-safe queue ingestion, 30s cooldown deduplication, persistence, evidence, and WS alert dispatch."""

from __future__ import annotations

import logging
import pathlib
import queue
import threading
import time
import uuid
from concurrent.futures import Future
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional

import numpy as np
from sqlalchemy.orm import Session, sessionmaker

from backend.config import Settings
from backend.evidence import EvidenceService
from backend.models import Camera, Evidence, RuleConfigRecord, Violation
from backend.ws import ConnectionManager
from contracts import (
    ClipStatus,
    NewIncidentData,
    NewIncidentMessage,
    PotentialViolationEvent,
    RuleConfiguration,
    RuleGeometry,
    RuleParameters,
)

logger = logging.getLogger(__name__)

CooldownKey = tuple[str, str, int]  # (camera_id, rule_type, primary_track_id)


@dataclass
class QueuedViolation:
    """Pipeline item carrying Contract 5 event plus the trigger frame (no rolling buffer)."""

    event: PotentialViolationEvent
    trigger_frame: Optional[np.ndarray] = None
    source_video_path: Optional[pathlib.Path] = None


class ViolationIngestor:
    """Consumes PotentialViolationEvent items from a queue, persists, and fans out evidence/WS alerts."""

    def __init__(
        self,
        settings: Settings,
        session_factory: sessionmaker[Session],
        evidence_service: EvidenceService,
        ws_manager: ConnectionManager,
        *,
        event_queue: Optional[queue.Queue[Optional[QueuedViolation]]] = None,
    ) -> None:
        self.settings = settings
        self.session_factory = session_factory
        self.evidence_service = evidence_service
        self.ws_manager = ws_manager
        self.queue: queue.Queue[Optional[QueuedViolation]] = event_queue or queue.Queue()
        self._cooldown_ms = settings.ingest_cooldown_seconds * 1000.0
        self._last_trigger_pts_ms: dict[CooldownKey, float] = {}
        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None

    def enqueue(self, item: QueuedViolation) -> None:
        """Push a violation event from the pipeline thread onto the ingestion queue."""
        self.queue.put(item)

    def _should_suppress_cooldown(self, event: PotentialViolationEvent) -> bool:
        key: CooldownKey = (event.camera_id, event.rule_type.value, event.primary_track_id)
        with self._lock:
            last_pts = self._last_trigger_pts_ms.get(key)
            if last_pts is not None:
                delta = event.trigger_pts_ms - last_pts
                # When delta < 0 (e.g., looped video restarted at pts=0), reset cooldown cleanly
                if 0.0 <= delta < self._cooldown_ms:
                    return True
            self._last_trigger_pts_ms[key] = event.trigger_pts_ms
            return False

    def ingest_one(
        self,
        item: QueuedViolation,
        *,
        dispatch_clip_job: bool = True,
    ) -> tuple[Optional[Violation], Optional[Future]]:
        """Process one violation event synchronously for persistence/Phase-1 and enqueue Phase-2 clip."""
        started = time.perf_counter()
        event = item.event
        if self._should_suppress_cooldown(event):
            logger.debug(
                "Ingestor suppressed duplicate event %s (%s track=%s pts=%.1f)",
                event.violation_id,
                event.rule_type.value,
                event.primary_track_id,
                event.trigger_pts_ms,
            )
            return None, None

        now = datetime.now(timezone.utc)
        camera_name = event.camera_id
        source_video = item.source_video_path
        rule_configs: list[RuleConfiguration] = []

        with self.session_factory() as db:
            cam = db.get(Camera, event.camera_id)
            if cam is not None:
                camera_name = cam.display_name
                if source_video is None and cam.source_uri:
                    source_video = pathlib.Path(cam.source_uri)
            else:
                raise ValueError(f"Unknown camera_id {event.camera_id!r} for violation {event.violation_id}")

            rule_row = db.get(RuleConfigRecord, event.rule_id)
            if rule_row is None:
                raise ValueError(f"Unknown rule_id {event.rule_id!r} for violation {event.violation_id}")

            cam_rules = db.query(RuleConfigRecord).filter(RuleConfigRecord.camera_id == event.camera_id).all()
            for r in cam_rules:
                try:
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
                except Exception:
                    continue

            keyframe_path = self.evidence_service.save_keyframe(
                event,
                item.trigger_frame,
                rules_for_camera=rule_configs,
                fallback_video_path=source_video,
            )

            violation = Violation(
                violation_id=event.violation_id,
                camera_id=event.camera_id,
                rule_id=event.rule_id,
                rule_type=event.rule_type.value,
                severity=event.severity.value,
                review_status=event.review_status.value,
                primary_track_id=event.primary_track_id,
                trigger_frame_index=event.trigger_frame_index,
                trigger_pts_ms=event.trigger_pts_ms,
                confidence_score=event.confidence_score,
                spatial_context=event.spatial_context.model_dump(),
                behavior_metadata=event.behavior_metadata.model_dump(),
                created_at=now,
                updated_at=now,
            )
            evidence = Evidence(
                evidence_id=f"evid_{uuid.uuid4()}",
                violation_id=event.violation_id,
                keyframe_path=str(keyframe_path),
                clip_path=None,
                clip_status=ClipStatus.PENDING.value,
                clip_duration_seconds=None,
                clip_metadata=None,
                created_at=now,
            )
            db.add(violation)
            db.add(evidence)
            db.commit()

        ws_msg = NewIncidentMessage(
            event_type="NEW_INCIDENT",
            timestamp=now,
            data=NewIncidentData(
                violation_id=event.violation_id,
                camera_id=event.camera_id,
                camera_name=camera_name,
                rule_type=event.rule_type,
                severity=event.severity,
                review_status=event.review_status,
                trigger_timestamp=now,
                keyframe_url=f"/api/v1/evidence/keyframes/{keyframe_path.name}",
                clip_status=ClipStatus.PENDING,
            ),
        )
        self.ws_manager.broadcast_sync(ws_msg.model_dump(mode="json"))
        latency_ms = (time.perf_counter() - started) * 1000.0
        logger.info(
            "Violation %s (%s track=%s) persisted + broadcast NEW_INCIDENT in %.1fms",
            event.violation_id,
            event.rule_type.value,
            event.primary_track_id,
            latency_ms,
        )

        clip_future: Optional[Future] = None
        if dispatch_clip_job:
            clip_future = self.evidence_service.submit_clip_job(
                violation_id=event.violation_id,
                source_video_path=source_video,
                trigger_pts_ms=event.trigger_pts_ms,
            )
        return violation, clip_future

    def start(self) -> None:
        """Start background consumer thread if not already running."""
        if self._thread is not None and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run_loop, name="violation-ingestor", daemon=True)
        self._thread.start()

    def stop(self, timeout: float = 3.0) -> None:
        """Stop consumer thread gracefully."""
        self._stop_event.set()
        self.queue.put(None)
        if self._thread is not None and self._thread.is_alive():
            self._thread.join(timeout=timeout)
        self._thread = None

    def _run_loop(self) -> None:
        while not self._stop_event.is_set():
            try:
                item = self.queue.get(timeout=0.25)
            except queue.Empty:
                continue
            if item is None:
                self.queue.task_done()
                break
            try:
                self.ingest_one(item)
            except Exception as exc:
                logger.exception("Failed ingesting queued violation: %s", exc)
            finally:
                self.queue.task_done()
