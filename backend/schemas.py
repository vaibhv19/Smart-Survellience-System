"""Pydantic response and request schemas for FastAPI backend endpoints."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field

from contracts import Resolution, ReviewStatus, RuleType, Severity


class LoginRequest(BaseModel):
    """Login credentials submitted to POST /api/v1/auth/login."""

    username: str = Field(min_length=1)
    password: str = Field(min_length=1)


class UserProfile(BaseModel):
    """Authenticated staff profile without secrets."""

    user_id: str
    username: str
    full_name: str
    role: str


class LoginResponse(BaseModel):
    """JWT login response."""

    access_token: str
    token_type: str = "bearer"
    expires_in_seconds: int
    user: UserProfile


class CameraOut(BaseModel):
    """Registered camera summary."""

    camera_id: str
    display_name: str
    source_type: str
    source_uri: str
    native_fps: float
    resolution: Resolution
    is_active: bool


class ViolationSummary(BaseModel):
    """Paginated violation list item matching backend-api-spec.md."""

    violation_id: str
    camera_id: str
    camera_name: str
    rule_type: RuleType
    severity: Severity
    review_status: ReviewStatus
    confidence_score: float
    trigger_timestamp: datetime
    keyframe_url: str
    clip_status: str


class ViolationListResponse(BaseModel):
    """Paginated GET /api/v1/violations response."""

    total_count: int
    page: int
    limit: int
    items: list[ViolationSummary]


class EvidenceOut(BaseModel):
    """Evidence URLs and clip metadata nested inside ViolationDetail."""

    evidence_id: str
    keyframe_url: str
    clip_url: Optional[str] = None
    clip_status: str
    duration_seconds: Optional[float] = None
    clip_metadata: Optional[dict[str, Any]] = None


class AuditLogOut(BaseModel):
    """Immutable human review audit trail entry."""

    log_id: int
    violation_id: str
    user_id: str
    reviewer_username: Optional[str] = None
    previous_status: str
    new_status: str
    review_notes: str
    action_timestamp: datetime


class ViolationDetail(BaseModel):
    """Detailed single-violation response matching backend-api-spec.md."""

    violation_id: str
    camera_id: str
    camera_name: str
    rule_id: str
    rule_type: RuleType
    severity: Severity
    review_status: ReviewStatus
    primary_track_id: int
    trigger_frame_index: int
    confidence_score: float
    trigger_pts_ms: float
    created_at: datetime
    spatial_context: dict[str, Any]
    behavior_metadata: dict[str, Any]
    evidence: Optional[EvidenceOut] = None
    audit_history: list[AuditLogOut] = Field(default_factory=list)


class StatisticsOverview(BaseModel):
    """Dashboard summary KPI counts matching backend-api-spec.md."""

    total_violations_recorded: int
    pending_review_count: int
    confirmed_count: int
    dismissed_count: int
    under_investigation_count: int
    violations_by_rule_type: dict[str, int]
    violations_by_camera: dict[str, int]


class PipelineStatusResponse(BaseModel):
    """Status response for background video processing pipeline control endpoints."""

    running: bool
    loop_video: bool
    active_cameras: list[str]
    frames_processed: int
    events_queued: int
