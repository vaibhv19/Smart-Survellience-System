"""Violation query and human-review audit endpoints."""

from __future__ import annotations

import pathlib
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session, joinedload

from backend.auth import get_current_user, get_db, require_reviewer
from backend.errors import APIError
from backend.models import Evidence, ReviewAuditLog, User, Violation
from backend.schemas import (
    AuditLogOut,
    EvidenceOut,
    ViolationDetail,
    ViolationListResponse,
    ViolationSummary,
)
from contracts import ReviewRequest, ReviewStatus, RuleType, Severity

router = APIRouter(prefix="/violations", tags=["Violations"])

_ALLOWED_TRANSITIONS: dict[ReviewStatus, set[ReviewStatus]] = {
    ReviewStatus.PENDING_REVIEW: {
        ReviewStatus.CONFIRMED,
        ReviewStatus.DISMISSED,
        ReviewStatus.UNDER_INVESTIGATION,
    },
    ReviewStatus.UNDER_INVESTIGATION: {
        ReviewStatus.CONFIRMED,
        ReviewStatus.DISMISSED,
        ReviewStatus.UNDER_INVESTIGATION,
    },
    ReviewStatus.CONFIRMED: set(),
    ReviewStatus.DISMISSED: set(),
}


def _to_keyframe_url(ev: Optional[Evidence], violation_id: str) -> str:
    if ev is not None and ev.keyframe_path:
        return f"/api/v1/evidence/keyframes/{pathlib.Path(ev.keyframe_path).name}"
    return f"/api/v1/evidence/keyframes/KEY_{violation_id}.jpg"


def _to_clip_url(ev: Optional[Evidence]) -> Optional[str]:
    if ev is not None and ev.clip_path:
        return f"/api/v1/evidence/clips/{pathlib.Path(ev.clip_path).name}"
    return None


def _build_detail(row: Violation) -> ViolationDetail:
    ev_out: Optional[EvidenceOut] = None
    if row.evidence is not None:
        ev_out = EvidenceOut(
            evidence_id=row.evidence.evidence_id,
            keyframe_url=_to_keyframe_url(row.evidence, row.violation_id),
            clip_url=_to_clip_url(row.evidence),
            clip_status=row.evidence.clip_status,
            duration_seconds=row.evidence.clip_duration_seconds,
            clip_metadata=row.evidence.clip_metadata,
        )

    audit_out = [
        AuditLogOut(
            log_id=log.log_id,
            violation_id=log.violation_id,
            user_id=log.user_id,
            reviewer_username=log.user.username if log.user is not None else None,
            previous_status=log.previous_status,
            new_status=log.new_status,
            review_notes=log.review_notes,
            action_timestamp=log.action_timestamp,
        )
        for log in row.audit_logs
    ]

    return ViolationDetail(
        violation_id=row.violation_id,
        camera_id=row.camera_id,
        camera_name=row.camera.display_name if row.camera is not None else row.camera_id,
        rule_id=row.rule_id,
        rule_type=RuleType(row.rule_type),
        severity=Severity(row.severity),
        review_status=ReviewStatus(row.review_status),
        primary_track_id=row.primary_track_id,
        trigger_frame_index=row.trigger_frame_index,
        confidence_score=row.confidence_score,
        trigger_pts_ms=row.trigger_pts_ms,
        created_at=row.created_at,
        spatial_context=row.spatial_context,
        behavior_metadata=row.behavior_metadata,
        evidence=ev_out,
        audit_history=audit_out,
    )


@router.get("", response_model=ViolationListResponse)
def list_violations(
    camera_id: Optional[str] = Query(default=None),
    rule_type: Optional[RuleType] = Query(default=None),
    review_status: Optional[ReviewStatus] = Query(default=None),
    severity: Optional[Severity] = Query(default=None),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ViolationListResponse:
    """Query paginated unconfirmed/reviewed potential violations with filters."""
    query = db.query(Violation).options(
        joinedload(Violation.camera),
        joinedload(Violation.evidence),
    )
    if camera_id is not None:
        query = query.filter(Violation.camera_id == camera_id)
    if rule_type is not None:
        query = query.filter(Violation.rule_type == rule_type.value)
    if review_status is not None:
        query = query.filter(Violation.review_status == review_status.value)
    if severity is not None:
        query = query.filter(Violation.severity == severity.value)

    total_count = query.count()
    rows = (
        query.order_by(Violation.created_at.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    items = [
        ViolationSummary(
            violation_id=row.violation_id,
            camera_id=row.camera_id,
            camera_name=row.camera.display_name if row.camera is not None else row.camera_id,
            rule_type=RuleType(row.rule_type),
            severity=Severity(row.severity),
            review_status=ReviewStatus(row.review_status),
            confidence_score=row.confidence_score,
            trigger_timestamp=row.created_at,
            keyframe_url=_to_keyframe_url(row.evidence, row.violation_id),
            clip_status=row.evidence.clip_status if row.evidence is not None else "PENDING",
        )
        for row in rows
    ]
    return ViolationListResponse(total_count=total_count, page=page, limit=limit, items=items)


def _load_violation_or_404(db: Session, violation_id: str) -> Violation:
    row = (
        db.query(Violation)
        .options(
            joinedload(Violation.camera),
            joinedload(Violation.evidence),
            joinedload(Violation.audit_logs).joinedload(ReviewAuditLog.user),
        )
        .filter(Violation.violation_id == violation_id)
        .first()
    )
    if row is None:
        raise APIError(404, "RESOURCE_NOT_FOUND", f"Violation {violation_id!r} not found.")
    return row


@router.get("/{violation_id}", response_model=ViolationDetail)
def get_violation_detail(
    violation_id: str,
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ViolationDetail:
    """Retrieve complete evidence metadata and audit trail for one violation."""
    row = _load_violation_or_404(db, violation_id)
    return _build_detail(row)


@router.patch("/{violation_id}/review", response_model=ViolationDetail)
def review_violation(
    violation_id: str,
    payload: ReviewRequest,
    reviewer: User = Depends(require_reviewer),
    db: Session = Depends(get_db),
) -> ViolationDetail:
    """Record human review triage status and append an immutable audit log row."""
    row = _load_violation_or_404(db, violation_id)
    current_status = ReviewStatus(row.review_status)
    allowed_next = _ALLOWED_TRANSITIONS.get(current_status, set())

    if payload.review_status not in allowed_next:
        raise APIError(
            400,
            "INVALID_STATUS_TRANSITION",
            f"Cannot transition violation from {current_status.value} to {payload.review_status.value}.",
        )

    now = datetime.now(timezone.utc)
    audit_row = ReviewAuditLog(
        violation_id=row.violation_id,
        user_id=reviewer.user_id,
        previous_status=current_status.value,
        new_status=payload.review_status.value,
        review_notes=payload.review_notes,
        action_timestamp=now,
    )
    row.review_status = payload.review_status.value
    row.updated_at = now
    db.add(audit_row)
    db.commit()
    db.expire(row)

    refreshed = _load_violation_or_404(db, violation_id)
    return _build_detail(refreshed)
