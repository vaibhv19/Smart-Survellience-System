"""Statistics summary endpoint: GET /api/v1/statistics/overview."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.auth import get_current_user, get_db
from backend.models import User, Violation
from backend.schemas import StatisticsOverview
from contracts import ReviewStatus

router = APIRouter(prefix="/statistics", tags=["Statistics"])


@router.get("/overview", response_model=StatisticsOverview)
def get_statistics_overview(
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> StatisticsOverview:
    """Return aggregate violation counts by status, rule type, and camera."""
    status_rows = (
        db.query(Violation.review_status, func.count(Violation.violation_id))
        .group_by(Violation.review_status)
        .all()
    )
    status_counts = {status: int(cnt) for status, cnt in status_rows}

    rule_rows = (
        db.query(Violation.rule_type, func.count(Violation.violation_id))
        .group_by(Violation.rule_type)
        .all()
    )
    camera_rows = (
        db.query(Violation.camera_id, func.count(Violation.violation_id))
        .group_by(Violation.camera_id)
        .all()
    )

    total = sum(status_counts.values())
    return StatisticsOverview(
        total_violations_recorded=total,
        pending_review_count=status_counts.get(ReviewStatus.PENDING_REVIEW.value, 0),
        confirmed_count=status_counts.get(ReviewStatus.CONFIRMED.value, 0),
        dismissed_count=status_counts.get(ReviewStatus.DISMISSED.value, 0),
        under_investigation_count=status_counts.get(ReviewStatus.UNDER_INVESTIGATION.value, 0),
        violations_by_rule_type={str(r): int(c) for r, c in rule_rows},
        violations_by_camera={str(cam): int(c) for cam, c in camera_rows},
    )
