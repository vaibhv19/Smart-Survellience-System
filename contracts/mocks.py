"""Deterministic mock helpers for parallel backend, rules, and frontend development."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Iterator

from contracts.models import (
    BehaviorMetadata,
    ClipMetadata,
    ClipReadyData,
    ClipReadyMessage,
    ClipStatus,
    Detection,
    DetectionBatch,
    EvidenceMetadata,
    NewIncidentData,
    NewIncidentMessage,
    PotentialViolationEvent,
    Resolution,
    ReviewStatus,
    RuleType,
    Severity,
    SpatialContext,
)


def mock_event(
    rule_type: RuleType | str = RuleType.RESTRICTED_AREA,
    camera_id: str = "CAM_CORRIDOR_01",
    rule_id: str = "RC_RESTRICTED_SERVER_01",
    severity: Severity | str = Severity.MEDIUM,
    primary_track_id: int = 42,
    dwell_time_seconds: float = 2.0,
) -> PotentialViolationEvent:
    """Create a valid Contract 5 PotentialViolationEvent for testing and mock flows."""
    resolved_rule = RuleType(rule_type)
    resolved_severity = Severity(severity)
    associated_class = "vehicle" if resolved_rule == RuleType.NO_PARKING else "none"
    return PotentialViolationEvent(
        schema_version="1.0.0",
        violation_id=f"viol_{uuid.uuid4()}",
        camera_id=camera_id,
        rule_id=rule_id,
        rule_type=resolved_rule,
        severity=resolved_severity,
        review_status=ReviewStatus.PENDING_REVIEW,
        trigger_frame_index=150,
        trigger_pts_ms=5000.0,
        primary_track_id=primary_track_id,
        confidence_score=0.88,
        spatial_context=SpatialContext(
            zone_id="ZONE_SERVER_ROOM" if resolved_rule == RuleType.RESTRICTED_AREA else "ZONE_FIRE_LANE",
            trigger_point_normalized=(0.35, 0.65),
            bounding_box_normalized=(0.30, 0.25, 0.40, 0.65),
        ),
        behavior_metadata=BehaviorMetadata(
            dwell_time_seconds=dwell_time_seconds,
            associated_class=associated_class,
            associated_track_ids=[],
            notes="Mock potential violation event for integration testing.",
        ),
    )


def generate_mock_violation(rule_type: RuleType | str = RuleType.RESTRICTED_AREA) -> PotentialViolationEvent:
    """Alias matching docs/02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md."""
    return mock_event(rule_type=rule_type)


def mock_detection_batch(
    frame_index: int = 0,
    camera_id: str = "MOCK_CAM",
    fps: float = 30.0,
    class_name: str = "person",
) -> DetectionBatch:
    """Create a valid Contract 1 DetectionBatch for a single frame."""
    shift = min(frame_index * 0.001, 0.5)
    return DetectionBatch(
        schema_version="1.0.0",
        camera_id=camera_id,
        frame_index=frame_index,
        pts_timestamp_ms=(frame_index / fps) * 1000.0,
        native_resolution=Resolution(width=1920, height=1080),
        detections=[
            Detection(
                detection_id=f"det_{frame_index:04d}_01",
                class_name=class_name,
                confidence=0.90,
                bbox_normalized=(0.30 + shift, 0.40, 0.38 + shift, 0.85),
            )
        ],
    )


def mock_detection_generator(
    num_frames: int = 300,
    camera_id: str = "MOCK_CAM",
    fps: float = 30.0,
) -> Iterator[DetectionBatch]:
    """Yield Contract 1 DetectionBatch payloads across synthetic video frames."""
    for idx in range(num_frames):
        yield mock_detection_batch(frame_index=idx, camera_id=camera_id, fps=fps)


def mock_evidence_metadata(violation_id: str = "viol_demo_001") -> EvidenceMetadata:
    """Create a valid Contract 6 EvidenceMetadata payload."""
    return EvidenceMetadata(
        schema_version="1.0.0",
        violation_id=violation_id,
        keyframe_url=f"/api/v1/evidence/keyframes/KEY_{violation_id}.jpg",
        clip_url=f"/api/v1/evidence/clips/CLIP_{violation_id}.mp4",
        clip_status=ClipStatus.READY,
        clip_metadata=ClipMetadata(
            duration_seconds=8.0,
            codec="h264",
            resolution=Resolution(width=1920, height=1080),
            start_pts_ms=2000.0,
            end_pts_ms=10000.0,
        ),
    )


def mock_new_incident_message(event: PotentialViolationEvent | None = None) -> NewIncidentMessage:
    """Create a valid NEW_INCIDENT WebSocket payload from a PotentialViolationEvent."""
    viol = event or mock_event()
    now = datetime.now(timezone.utc)
    return NewIncidentMessage(
        event_type="NEW_INCIDENT",
        timestamp=now,
        data=NewIncidentData(
            violation_id=viol.violation_id,
            camera_id=viol.camera_id,
            camera_name="Academic Block A - Floor 2",
            rule_type=viol.rule_type,
            severity=viol.severity,
            review_status=viol.review_status,
            trigger_timestamp=now,
            keyframe_url=f"/api/v1/evidence/keyframes/KEY_{viol.violation_id}.jpg",
            clip_status=ClipStatus.PENDING,
        ),
    )


def mock_clip_ready_message(violation_id: str = "viol_demo_001") -> ClipReadyMessage:
    """Create a valid CLIP_READY WebSocket payload."""
    return ClipReadyMessage(
        event_type="CLIP_READY",
        timestamp=datetime.now(timezone.utc),
        data=ClipReadyData(
            violation_id=violation_id,
            clip_url=f"/api/v1/evidence/clips/CLIP_{violation_id}.mp4",
            clip_status=ClipStatus.READY,
            duration_seconds=8.0,
        ),
    )
