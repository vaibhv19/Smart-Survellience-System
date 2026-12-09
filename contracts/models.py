"""Pydantic v2 data contracts aligned with docs/02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md."""

from __future__ import annotations

import math
import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

ALLOWED_CLASS_NAMES: tuple[str, ...] = ("person", "helmet", "motorcycle", "vehicle")

BBoxNormalized = tuple[float, float, float, float]
PointNormalized = tuple[float, float]


class RuleType(str, Enum):
    """Canonical rule types enabled in the solo demo scope."""

    RESTRICTED_AREA = "RESTRICTED_AREA"
    NO_PARKING = "NO_PARKING"
    HELMET_VIOLATION = "HELMET_VIOLATION"


class Severity(str, Enum):
    """Canonical violation severity levels."""

    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class ReviewStatus(str, Enum):
    """Human-in-the-loop review lifecycle statuses."""

    PENDING_REVIEW = "PENDING_REVIEW"
    CONFIRMED = "CONFIRMED"
    DISMISSED = "DISMISSED"
    UNDER_INVESTIGATION = "UNDER_INVESTIGATION"


class ClipStatus(str, Enum):
    """Evidence MP4 clip processing states."""

    PENDING = "PENDING"
    READY = "READY"
    FAILED = "FAILED"


class TrackState(str, Enum):
    """ByteTrack track lifecycle states."""

    NEW = "NEW"
    TRACKED = "TRACKED"
    LOST = "LOST"


def _validate_unit_float(value: float, label: str) -> float:
    if not math.isfinite(value) or not (0.0 <= value <= 1.0):
        raise ValueError(f"{label} must be finite and within [0.0, 1.0], got {value}")
    return float(value)


def _validate_point_normalized(point: PointNormalized) -> PointNormalized:
    x, y = point
    return (_validate_unit_float(x, "x"), _validate_unit_float(y, "y"))


def _validate_bbox_normalized(bbox: BBoxNormalized) -> BBoxNormalized:
    x1, y1, x2, y2 = (_validate_unit_float(coord, f"bbox[{idx}]") for idx, coord in enumerate(bbox))
    if not (x1 < x2):
        raise ValueError(f"bbox_normalized requires x1 < x2, got x1={x1}, x2={x2}")
    if not (y1 < y2):
        raise ValueError(f"bbox_normalized requires y1 < y2, got y1={y1}, y2={y2}")
    return (x1, y1, x2, y2)


def _validate_allowed_class_name(class_name: str) -> str:
    if class_name not in ALLOWED_CLASS_NAMES:
        raise ValueError(
            f"Unsupported class_name {class_name!r}; allowed classes: {ALLOWED_CLASS_NAMES}"
        )
    return class_name


class ContractBaseModel(BaseModel):
    """Shared Pydantic v2 base configuration for all module contracts."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Resolution(ContractBaseModel):
    """Video frame pixel dimensions."""

    width: int = Field(gt=0)
    height: int = Field(gt=0)


# ---------------------------------------------------------------------------
# Contract 1: Detection Output (Vision -> Tracking/Rules)
# ---------------------------------------------------------------------------


class Detection(ContractBaseModel):
    """Single-object normalized detection within a frame."""

    detection_id: str = ""
    class_name: str
    confidence: float = Field(ge=0.0, le=1.0)
    bbox_normalized: BBoxNormalized

    @field_validator("class_name")
    @classmethod
    def check_class_name(cls, value: str) -> str:
        return _validate_allowed_class_name(value)

    @field_validator("bbox_normalized")
    @classmethod
    def check_bbox(cls, value: BBoxNormalized) -> BBoxNormalized:
        return _validate_bbox_normalized(value)


class DetectionBatch(ContractBaseModel):
    """Contract 1 payload: detections for a single video frame."""

    schema_version: str = "1.0.0"
    camera_id: str = Field(min_length=1)
    frame_index: int = Field(ge=0)
    pts_timestamp_ms: float = Field(ge=0.0)
    native_resolution: Resolution
    detections: list[Detection] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Contract 2 & 3: Tracking Output & Track History (Internal Vision -> Rules)
# ---------------------------------------------------------------------------


class ActiveTrack(ContractBaseModel):
    """Single tracked object state emitted by Ultralytics ByteTrack."""

    track_id: int = Field(ge=1)
    class_name: str
    track_state: TrackState
    confidence: float = Field(ge=0.0, le=1.0)
    bbox_normalized: BBoxNormalized
    centroid_normalized: PointNormalized
    velocity_norm_per_sec: float = Field(ge=0.0)

    @field_validator("class_name")
    @classmethod
    def check_class_name(cls, value: str) -> str:
        return _validate_allowed_class_name(value)

    @field_validator("bbox_normalized")
    @classmethod
    def check_bbox(cls, value: BBoxNormalized) -> BBoxNormalized:
        return _validate_bbox_normalized(value)

    @field_validator("centroid_normalized")
    @classmethod
    def check_centroid(cls, value: PointNormalized) -> PointNormalized:
        return _validate_point_normalized(value)


class TrackedBatch(ContractBaseModel):
    """Contract 2 payload: tracked objects for a single frame."""

    schema_version: str = "1.0.0"
    camera_id: str = Field(min_length=1)
    frame_index: int = Field(ge=0)
    pts_timestamp_ms: float = Field(ge=0.0)
    active_tracks: list[ActiveTrack] = Field(default_factory=list)


class TrackedObject(ContractBaseModel):
    """Normalized tracked object with foot-point anchor emitted by the D1 vision pipeline."""

    track_id: int = Field(ge=1)
    class_name: str
    confidence: float = Field(ge=0.0, le=1.0)
    bbox_normalized: BBoxNormalized
    foot_point_normalized: PointNormalized
    track_state: TrackState = TrackState.TRACKED
    velocity_norm_per_sec: float = Field(default=0.0, ge=0.0)

    @field_validator("class_name")
    @classmethod
    def check_class_name(cls, value: str) -> str:
        return _validate_allowed_class_name(value)

    @field_validator("bbox_normalized")
    @classmethod
    def check_bbox(cls, value: BBoxNormalized) -> BBoxNormalized:
        return _validate_bbox_normalized(value)

    @field_validator("foot_point_normalized")
    @classmethod
    def check_foot_point(cls, value: PointNormalized) -> PointNormalized:
        return _validate_point_normalized(value)


class TrackedFrame(ContractBaseModel):
    """D1 frame-level output combining normalized tracked objects with video PTS metadata."""

    schema_version: str = "1.0.0"
    camera_id: str = Field(min_length=1)
    frame_index: int = Field(ge=0)
    pts_timestamp_ms: float = Field(ge=0.0)
    native_resolution: Resolution
    inference_ran: bool = True
    tracked_objects: list[TrackedObject] = Field(default_factory=list)


class TrajectoryPoint(ContractBaseModel):
    """Single historical sample in a track's rolling trajectory."""

    frame_index: int = Field(ge=0)
    pts_timestamp_ms: float = Field(ge=0.0)
    centroid_normalized: PointNormalized
    bbox_normalized: BBoxNormalized

    @field_validator("centroid_normalized")
    @classmethod
    def check_centroid(cls, value: PointNormalized) -> PointNormalized:
        return _validate_point_normalized(value)

    @field_validator("bbox_normalized")
    @classmethod
    def check_bbox(cls, value: BBoxNormalized) -> BBoxNormalized:
        return _validate_bbox_normalized(value)


class TrackHistory(ContractBaseModel):
    """Contract 3 payload: rolling temporal trajectory per active track."""

    track_id: int = Field(ge=1)
    class_name: str
    first_seen_ms: float = Field(ge=0.0)
    last_seen_ms: float = Field(ge=0.0)
    total_frames_active: int = Field(ge=1)
    trajectory: list[TrajectoryPoint] = Field(default_factory=list)

    @field_validator("class_name")
    @classmethod
    def check_class_name(cls, value: str) -> str:
        return _validate_allowed_class_name(value)

    @model_validator(mode="after")
    def check_timestamps(self) -> "TrackHistory":
        if self.last_seen_ms < self.first_seen_ms:
            raise ValueError("last_seen_ms must be >= first_seen_ms")
        return self


# ---------------------------------------------------------------------------
# Contract 5: Potential Violation Event (Rules -> Backend)
# ---------------------------------------------------------------------------


class SpatialContext(ContractBaseModel):
    """Normalized zone and bounding-box context at the trigger frame."""

    zone_id: str = Field(min_length=1)
    trigger_point_normalized: PointNormalized
    bounding_box_normalized: BBoxNormalized

    @field_validator("trigger_point_normalized")
    @classmethod
    def check_trigger_point(cls, value: PointNormalized) -> PointNormalized:
        return _validate_point_normalized(value)

    @field_validator("bounding_box_normalized")
    @classmethod
    def check_bbox(cls, value: BBoxNormalized) -> BBoxNormalized:
        return _validate_bbox_normalized(value)


class BehaviorMetadata(ContractBaseModel):
    """Temporal and relational evidence metadata for a potential violation."""

    dwell_time_seconds: float = Field(ge=0.0)
    associated_class: str = "none"
    associated_track_ids: list[int] = Field(default_factory=list)
    notes: str = ""


class PotentialViolationEvent(ContractBaseModel):
    """Contract 5 payload: unconfirmed potential violation event for human review."""

    schema_version: str = "1.0.0"
    violation_id: str = Field(default_factory=lambda: f"viol_{uuid.uuid4()}", min_length=1)
    camera_id: str = Field(min_length=1)
    rule_id: str = Field(min_length=1)
    rule_type: RuleType
    severity: Severity
    review_status: ReviewStatus = ReviewStatus.PENDING_REVIEW
    trigger_frame_index: int = Field(ge=0)
    trigger_pts_ms: float = Field(ge=0.0)
    primary_track_id: int = Field(ge=0)
    confidence_score: float = Field(ge=0.0, le=1.0)
    spatial_context: SpatialContext
    behavior_metadata: BehaviorMetadata


# ---------------------------------------------------------------------------
# Contract 6: Evidence Metadata (Backend -> Frontend)
# ---------------------------------------------------------------------------


class ClipMetadata(ContractBaseModel):
    """Technical metadata for a transcoded H.264 evidence clip."""

    duration_seconds: float = Field(ge=0.0)
    codec: str = Field(min_length=1)
    resolution: Resolution
    start_pts_ms: float = Field(ge=0.0)
    end_pts_ms: float = Field(ge=0.0)

    @model_validator(mode="after")
    def check_pts_range(self) -> "ClipMetadata":
        if self.end_pts_ms < self.start_pts_ms:
            raise ValueError("end_pts_ms must be >= start_pts_ms")
        return self


class EvidenceMetadata(ContractBaseModel):
    """Contract 6 payload: keyframe and H.264 video clip metadata."""

    schema_version: str = "1.0.0"
    violation_id: str = Field(min_length=1)
    keyframe_url: str = Field(min_length=1)
    clip_url: Optional[str] = None
    clip_status: ClipStatus
    clip_metadata: Optional[ClipMetadata] = None


# ---------------------------------------------------------------------------
# Contract 7: WebSocket Messages & Human Review Request (Backend <-> Frontend)
# ---------------------------------------------------------------------------


class NewIncidentData(ContractBaseModel):
    """Payload body for NEW_INCIDENT WebSocket alerts."""

    violation_id: str = Field(min_length=1)
    camera_id: str = Field(min_length=1)
    camera_name: str = Field(min_length=1)
    rule_type: RuleType
    severity: Severity
    review_status: ReviewStatus = ReviewStatus.PENDING_REVIEW
    trigger_timestamp: datetime
    keyframe_url: str = Field(min_length=1)
    clip_status: ClipStatus = ClipStatus.PENDING


class NewIncidentMessage(ContractBaseModel):
    """WebSocket broadcast emitted immediately when an incident + keyframe is stored."""

    event_type: Literal["NEW_INCIDENT"] = "NEW_INCIDENT"
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    data: NewIncidentData


class ClipReadyData(ContractBaseModel):
    """Payload body for CLIP_READY WebSocket notifications."""

    violation_id: str = Field(min_length=1)
    clip_url: str = Field(min_length=1)
    clip_status: ClipStatus = ClipStatus.READY
    duration_seconds: float = Field(ge=0.0)


class ClipReadyMessage(ContractBaseModel):
    """WebSocket broadcast emitted when async H.264 transcoding finishes."""

    event_type: Literal["CLIP_READY"] = "CLIP_READY"
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    data: ClipReadyData


class ReviewRequest(ContractBaseModel):
    """Human review triage payload for PATCH /api/v1/violations/{id}/review."""

    review_status: ReviewStatus
    review_notes: str = Field(min_length=1)

    @field_validator("review_status")
    @classmethod
    def check_target_review_status(cls, value: ReviewStatus) -> ReviewStatus:
        if value == ReviewStatus.PENDING_REVIEW:
            raise ValueError("review_status cannot transition to PENDING_REVIEW")
        return value


# ---------------------------------------------------------------------------
# Contract 8 & 9: Rule & Camera Configurations (config/*.yaml)
# ---------------------------------------------------------------------------


class RuleGeometry(ContractBaseModel):
    """Normalized polygon zone definition."""

    geometry_type: Literal["POLYGON"] = "POLYGON"
    vertices_normalized: list[PointNormalized] = Field(min_length=3)

    @field_validator("vertices_normalized")
    @classmethod
    def check_vertices(cls, vertices: list[PointNormalized]) -> list[PointNormalized]:
        return [_validate_point_normalized(pt) for pt in vertices]


class RuleParameters(ContractBaseModel):
    """Configurable thresholds for a rule."""

    dwell_time_seconds: float = Field(ge=0.0)
    cooldown_seconds: float = Field(ge=0.0)
    severity: Severity
    stationary_velocity_threshold: float = Field(default=0.05, ge=0.0)


class RuleConfiguration(ContractBaseModel):
    """Contract 8 payload: rule + zone definition."""

    schema_version: str = "1.0.0"
    rule_id: str = Field(min_length=1)
    camera_id: str = Field(min_length=1)
    rule_type: RuleType
    is_enabled: bool = True
    geometry: RuleGeometry
    parameters: RuleParameters


class CameraConfiguration(ContractBaseModel):
    """Contract 9 payload: registered recorded-video camera source."""

    schema_version: str = "1.0.0"
    camera_id: str = Field(min_length=1)
    display_name: str = Field(min_length=1)
    source_type: Literal["RECORDED_FILE"] = "RECORDED_FILE"
    source_uri: str = Field(min_length=1)
    native_fps: float = Field(gt=0.0)
    resolution: Resolution
    is_active: bool = True
