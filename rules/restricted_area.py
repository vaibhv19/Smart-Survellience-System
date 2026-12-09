"""Restricted-area dwell rule evaluator for pedestrian foot-points inside configured polygons."""

from __future__ import annotations

import uuid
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


class RestrictedAreaRule(BaseRule):
    """Detects sustained pedestrian presence inside a configured RESTRICTED_AREA polygon."""

    def __init__(
        self,
        rule_config: RuleConfiguration,
        *,
        dwell_tracker: Optional[DwellTracker] = None,
    ) -> None:
        if rule_config.rule_type != RuleType.RESTRICTED_AREA:
            raise ValueError(
                f"RestrictedAreaRule requires rule_type=RESTRICTED_AREA, got {rule_config.rule_type}"
            )
        super().__init__(rule_config)
        self.dwell_tracker = dwell_tracker or DwellTracker()

    def evaluate(
        self,
        tracked_frame: TrackedFrame,
        camera_id: str,
    ) -> list[PotentialViolationEvent]:
        """Evaluate pedestrian foot-points against the restricted zone polygon."""
        if (
            not self.rule_config.is_enabled
            or camera_id != self.rule_config.camera_id
            or not tracked_frame.inference_ran
        ):
            return []

        events: list[PotentialViolationEvent] = []
        present_person_ids: set[int] = set()
        vertices = self.rule_config.geometry.vertices_normalized
        dwell_ms = self.rule_config.parameters.dwell_time_seconds * 1000.0
        cooldown_ms = self.rule_config.parameters.cooldown_seconds * 1000.0

        for obj in tracked_frame.tracked_objects:
            if obj.class_name != "person":
                continue
            present_person_ids.add(obj.track_id)
            fx, fy = foot_point(obj.bbox_normalized)
            inside = point_in_polygon(fx, fy, vertices)

            step = self.dwell_tracker.update(
                camera_id=camera_id,
                rule_id=self.rule_config.rule_id,
                track_id=obj.track_id,
                condition_met=inside,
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
                        rule_type=RuleType.RESTRICTED_AREA,
                        severity=self.rule_config.parameters.severity,
                        review_status=ReviewStatus.PENDING_REVIEW,
                        trigger_frame_index=tracked_frame.frame_index,
                        trigger_pts_ms=tracked_frame.pts_timestamp_ms,
                        primary_track_id=obj.track_id,
                        confidence_score=obj.confidence,
                        spatial_context=SpatialContext(
                            zone_id=self.rule_config.rule_id,
                            trigger_point_normalized=(round(fx, 6), round(fy, 6)),
                            bounding_box_normalized=obj.bbox_normalized,
                        ),
                        behavior_metadata=BehaviorMetadata(
                            dwell_time_seconds=round(step.dwell_seconds, 3),
                            associated_class="none",
                            associated_track_ids=[],
                            notes=(
                                f"Potential restricted-area dwell of {step.dwell_seconds:.2f}s "
                                "flagged for human review."
                            ),
                        ),
                    )
                )

        self.dwell_tracker.mark_absent_tracks_outside(
            camera_id=camera_id,
            rule_id=self.rule_config.rule_id,
            present_track_ids=present_person_ids,
            pts_ms=tracked_frame.pts_timestamp_ms,
        )
        return events
