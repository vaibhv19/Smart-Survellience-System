"""Tests for Pydantic v2 interface contracts, validators, mocks, and YAML configs."""

from __future__ import annotations

import pathlib

import pytest
import yaml
from pydantic import ValidationError

from contracts import (
    CameraConfiguration,
    ClipMetadata,
    ClipStatus,
    Detection,
    DetectionBatch,
    EvidenceMetadata,
    NewIncidentMessage,
    PotentialViolationEvent,
    Resolution,
    ReviewRequest,
    ReviewStatus,
    RuleConfiguration,
    RuleType,
    Severity,
    mock_clip_ready_message,
    mock_detection_batch,
    mock_detection_generator,
    mock_event,
    mock_evidence_metadata,
    mock_new_incident_message,
)

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]


# ---------------------------------------------------------------------------
# Contract 1: Detection & DetectionBatch
# ---------------------------------------------------------------------------


def test_valid_detection_batch_and_empty_detections() -> None:
    batch = mock_detection_batch(frame_index=5, class_name="person")
    assert batch.schema_version == "1.0.0"
    assert batch.detections[0].class_name == "person"

    empty_batch = DetectionBatch(
        camera_id="CAM_01",
        frame_index=0,
        pts_timestamp_ms=0.0,
        native_resolution=Resolution(width=1920, height=1080),
        detections=[],
    )
    assert empty_batch.detections == []


def test_mock_detection_generator_produces_valid_batches() -> None:
    batches = list(mock_detection_generator(num_frames=5))
    assert len(batches) == 5
    assert [b.frame_index for b in batches] == [0, 1, 2, 3, 4]


@pytest.mark.parametrize(
    "bad_bbox",
    [
        (-0.01, 0.2, 0.5, 0.8),
        (0.1, 0.2, 1.05, 0.8),
        (0.5, 0.2, 0.5, 0.8),  # x1 == x2
        (0.6, 0.2, 0.4, 0.8),  # x1 > x2
        (0.1, 0.7, 0.5, 0.3),  # y1 > y2
        (float("nan"), 0.2, 0.5, 0.8),
    ],
)
def test_detection_rejects_invalid_bbox(bad_bbox: tuple[float, float, float, float]) -> None:
    with pytest.raises(ValidationError):
        Detection(class_name="person", confidence=0.85, bbox_normalized=bad_bbox)


@pytest.mark.parametrize("bad_class", ["backpack", "dog", "phone", "smoking_cue", "car"])
def test_detection_rejects_unknown_class(bad_class: str) -> None:
    with pytest.raises(ValidationError):
        Detection(class_name=bad_class, confidence=0.85, bbox_normalized=(0.1, 0.2, 0.3, 0.4))


def test_detection_rejects_out_of_range_confidence() -> None:
    with pytest.raises(ValidationError):
        Detection(class_name="vehicle", confidence=1.2, bbox_normalized=(0.1, 0.2, 0.3, 0.4))


# ---------------------------------------------------------------------------
# Contract 5: PotentialViolationEvent & mock_event()
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "rule_type",
    [RuleType.RESTRICTED_AREA, RuleType.NO_PARKING, RuleType.HELMET_VIOLATION],
)
def test_mock_event_valid_for_demo_rule_types(rule_type: RuleType) -> None:
    event = mock_event(rule_type=rule_type)
    assert isinstance(event, PotentialViolationEvent)
    assert event.rule_type == rule_type
    assert event.review_status == ReviewStatus.PENDING_REVIEW
    assert event.violation_id.startswith("viol_")


def test_event_rejects_out_of_scope_rule_type_and_severity() -> None:
    payload = mock_event().model_dump()
    payload["rule_type"] = "SMOKING"
    with pytest.raises(ValidationError):
        PotentialViolationEvent(**payload)

    payload = mock_event().model_dump()
    payload["severity"] = "CRITICAL"
    with pytest.raises(ValidationError):
        PotentialViolationEvent(**payload)


def test_event_rejects_oob_spatial_context() -> None:
    payload = mock_event().model_dump()
    payload["spatial_context"]["trigger_point_normalized"] = (1.2, 0.5)
    with pytest.raises(ValidationError):
        PotentialViolationEvent(**payload)

    payload = mock_event().model_dump()
    payload["spatial_context"]["bounding_box_normalized"] = (0.6, 0.2, 0.4, 0.8)
    with pytest.raises(ValidationError):
        PotentialViolationEvent(**payload)


# ---------------------------------------------------------------------------
# Contract 6 & 7: EvidenceMetadata, WebSocket Messages, ReviewRequest
# ---------------------------------------------------------------------------


def test_evidence_metadata_valid_and_invalid_pts_range() -> None:
    evidence = mock_evidence_metadata("viol_abc")
    assert evidence.clip_status == ClipStatus.READY
    assert evidence.clip_metadata is not None
    assert evidence.clip_metadata.duration_seconds == 8.0

    with pytest.raises(ValidationError):
        EvidenceMetadata(
            violation_id="viol_abc",
            keyframe_url="/api/v1/evidence/keyframes/KEY_viol_abc.jpg",
            clip_status=ClipStatus.READY,
            clip_metadata=ClipMetadata(
                duration_seconds=8.0,
                codec="h264",
                resolution=Resolution(width=1920, height=1080),
                start_pts_ms=5000.0,
                end_pts_ms=2000.0,
            ),
        )


def test_websocket_messages_validate() -> None:
    incident_msg = mock_new_incident_message()
    assert incident_msg.event_type == "NEW_INCIDENT"
    assert incident_msg.data.clip_status == ClipStatus.PENDING

    clip_msg = mock_clip_ready_message(incident_msg.data.violation_id)
    assert clip_msg.event_type == "CLIP_READY"
    assert clip_msg.data.duration_seconds == 8.0

    bad_payload = incident_msg.model_dump()
    bad_payload["event_type"] = "WRONG_EVENT"
    with pytest.raises(ValidationError):
        NewIncidentMessage(**bad_payload)


def test_review_request_validation() -> None:
    req = ReviewRequest(
        review_status=ReviewStatus.CONFIRMED,
        review_notes="Verified person remained inside restricted zone.",
    )
    assert req.review_status == ReviewStatus.CONFIRMED

    with pytest.raises(ValidationError):
        ReviewRequest(review_status=ReviewStatus.PENDING_REVIEW, review_notes="Invalid revert")

    with pytest.raises(ValidationError):
        ReviewRequest(review_status=ReviewStatus.DISMISSED, review_notes="   ")


# ---------------------------------------------------------------------------
# Config YAML validation against Contracts 8 & 9
# ---------------------------------------------------------------------------


def test_yaml_configs_conform_to_contracts() -> None:
    cameras_raw = yaml.safe_load((REPO_ROOT / "config" / "cameras.yaml").read_text(encoding="utf-8"))
    rules_raw = yaml.safe_load((REPO_ROOT / "config" / "rules.yaml").read_text(encoding="utf-8"))

    cameras = [CameraConfiguration(**item) for item in cameras_raw["cameras"]]
    rules = [RuleConfiguration(**item) for item in rules_raw["rules"]]

    assert len(cameras) >= 2
    assert any(r.rule_type == RuleType.RESTRICTED_AREA and r.is_enabled for r in rules)
    assert any(r.rule_type == RuleType.NO_PARKING and r.is_enabled for r in rules)
    assert Severity.MEDIUM in {r.parameters.severity for r in rules}
