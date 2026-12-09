"""No-parking rule evaluator for stationary vehicles/motorcycles inside configured polygons."""

from __future__ import annotations

import math
import uuid
from collections import deque
from typing import Optional

from contracts import (
    BehaviorMetadata,
    PotentialViolationEvent,
    ReviewStatus,
    RuleConfiguration,
    RuleType,
    SpatialContext,
    TrackedFrame,
)
from rules.base import BaseRule
from rules.dwell import DwellTracker
from rules.geometry import foot_point, point_in_polygon

VEHICLE_CLASSES: tuple[str, ...] = ("vehicle", "motorcycle")


class NoParkingRule(BaseRule):
    """Detects vehicles or motorcycles stationary inside a configured NO_PARKING polygon."""

    def __init__(
        self,
        rule_config: RuleConfiguration,
        *,
        dwell_tracker: Optional[DwellTracker] = None,
        stationary_window_seconds: float = 1.0,
    ) -> None:
        if rule_config.rule_type != RuleType.NO_PARKING:
            raise ValueError(
                f"NoParkingRule requires rule_type=NO_PARKING, got {rule_config.rule_type}"
            )
        if stationary_window_seconds <= 0.0:
            raise ValueError(
                f"stationary_window_seconds must be > 0, got {stationary_window_seconds}"
            )
        super().__init__(rule_config)
        self.dwell_tracker = dwell_tracker or DwellTracker()
        self.stationary_window_ms = stationary_window_seconds * 1000.0
        self._position_history: dict[int, deque[tuple[float, float, float]]] = {}

    def _is_stationary(
        self,
        track_id: int,
        bx: float,
        by: float,
        pts_ms: float,
        *,
        inside: bool,
    ) -> tuple[bool, float]:
        """Check whether base-point displacement over the last N seconds stays below threshold."""
        if not inside:
            self._position_history.pop(track_id, None)
            return False, 0.0

        history = self._position_history.setdefault(track_id, deque())
        history.append((pts_ms, bx, by))
        while len(history) > 2 and (pts_ms - history[1][0]) >= self.stationary_window_ms:
            history.popleft()

        if len(history) < 2:
            return True, 0.0

        ref_pts, ref_x, ref_y = history[0]
        if pts_ms < ref_pts:
            # Handle out-of-order reset defensively
            history.clear()
            history.append((pts_ms, bx, by))
            return True, 0.0

        displacement = math.hypot(bx - ref_x, by - ref_y)
        threshold = self.rule_config.parameters.stationary_velocity_threshold
        return displacement < threshold, displacement

    def evaluate(
        self,
        tracked_frame: TrackedFrame,
        camera_id: str,
    ) -> list[PotentialViolationEvent]:
        """Evaluate vehicle/motorcycle base-points and stationary displacement inside zone."""
        if (
            not self.rule_config.is_enabled
            or camera_id != self.rule_config.camera_id
            or not tracked_frame.inference_ran
        ):
            return []

        events: list[PotentialViolationEvent] = []
        present_vehicle_ids: set[int] = set()
        vertices = self.rule_config.geometry.vertices_normalized
        dwell_ms = self.rule_config.parameters.dwell_time_seconds * 1000.0
        cooldown_ms = self.rule_config.parameters.cooldown_seconds * 1000.0

        for obj in tracked_frame.tracked_objects:
            if obj.class_name not in VEHICLE_CLASSES:
                continue
            present_vehicle_ids.add(obj.track_id)
            bx, by = foot_point(obj.bbox_normalized)
            inside = point_in_polygon(bx, by, vertices)
            stationary, displacement = self._is_stationary(
                obj.track_id,
                bx,
                by,
                tracked_frame.pts_timestamp_ms,
                inside=inside,
            )

            step = self.dwell_tracker.update(
                camera_id=camera_id,
                rule_id=self.rule_config.rule_id,
                track_id=obj.track_id,
                condition_met=inside and stationary,
                pts_ms=tracked_frame.pts_timestamp_ms,
                dwell_threshold_ms=dwell_ms,
                cooldown_ms=cooldown_ms,
            )
            if step.triggered:
                events.append(
                    PotentialViolationEvent(
                        violation_id=f"viol_{uuid.uuid4()}",
                        camera_id=camera_id,
                        rule_id=self.rule_config.rule_id,
                        rule_type=RuleType.NO_PARKING,
                        severity=self.rule_config.parameters.severity,
                        review_status=ReviewStatus.PENDING_REVIEW,
                        trigger_frame_index=tracked_frame.frame_index,
                        trigger_pts_ms=tracked_frame.pts_timestamp_ms,
                        primary_track_id=obj.track_id,
                        confidence_score=obj.confidence,
                        spatial_context=SpatialContext(
                            zone_id=self.rule_config.rule_id,
                            trigger_point_normalized=(round(bx, 6), round(by, 6)),
                            bounding_box_normalized=obj.bbox_normalized,
                        ),
                        behavior_metadata=BehaviorMetadata(
                            dwell_time_seconds=round(step.dwell_seconds, 3),
                            associated_class=obj.class_name,
                            associated_track_ids=[],
                            notes=(
                                f"Potential stationary {obj.class_name} dwell of "
                                f"{step.dwell_seconds:.2f}s (displacement={displacement:.4f}) "
                                "flagged for human review."
                            ),
                        ),
                    )
                )

        for absent_tid in list(self._position_history.keys()):
            if absent_tid not in present_vehicle_ids:
                self._position_history.pop(absent_tid, None)

        self.dwell_tracker.mark_absent_tracks_outside(
            camera_id=camera_id,
            rule_id=self.rule_config.rule_id,
            present_track_ids=present_vehicle_ids,
            pts_ms=tracked_frame.pts_timestamp_ms,
        )
        return events
