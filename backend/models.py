"""SQLAlchemy 2.0 ORM models matching docs/02_TECHNICAL_SPECIFICATIONS/database-schema.md."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database import Base


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    """Authenticated personnel accounts (ADMIN / OPERATOR)."""

    __tablename__ = "users"

    user_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(100), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=_utc_now)


class Camera(Base):
    """Registered recorded video sources."""

    __tablename__ = "cameras"

    camera_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    display_name: Mapped[str] = mapped_column(String(100), nullable=False)
    source_type: Mapped[str] = mapped_column(String(20), nullable=False)
    source_uri: Mapped[str] = mapped_column(String(500), nullable=False)
    native_fps: Mapped[float] = mapped_column(Float, nullable=False, default=30.0)
    resolution_width: Mapped[int] = mapped_column(Integer, nullable=False)
    resolution_height: Mapped[int] = mapped_column(Integer, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=_utc_now)

    rules: Mapped[list["RuleConfigRecord"]] = relationship(
        back_populates="camera", cascade="all, delete-orphan"
    )


class RuleConfigRecord(Base):
    """Persisted polygon zones and rule thresholds per camera."""

    __tablename__ = "rule_configurations"
    __table_args__ = (Index("idx_rules_camera_id", "camera_id"),)

    rule_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    camera_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("cameras.camera_id", ondelete="CASCADE"), nullable=False
    )
    rule_type: Mapped[str] = mapped_column(String(50), nullable=False)
    target_class: Mapped[str] = mapped_column(String(30), nullable=False)
    geometry_data: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    parameters: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    is_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=_utc_now)

    camera: Mapped[Camera] = relationship(back_populates="rules")


class Violation(Base):
    """Master unconfirmed potential violation records awaiting human review."""

    __tablename__ = "violations"
    __table_args__ = (
        Index("idx_violations_camera_id", "camera_id"),
        Index("idx_violations_review_status", "review_status"),
        Index("idx_violations_created_at", "created_at"),
        Index("idx_violations_rule_type", "rule_type"),
    )

    violation_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    camera_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("cameras.camera_id", ondelete="CASCADE"), nullable=False
    )
    rule_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("rule_configurations.rule_id", ondelete="RESTRICT"), nullable=False
    )
    rule_type: Mapped[str] = mapped_column(String(50), nullable=False)
    severity: Mapped[str] = mapped_column(String(20), nullable=False)
    review_status: Mapped[str] = mapped_column(String(30), nullable=False, default="PENDING_REVIEW")
    primary_track_id: Mapped[int] = mapped_column(Integer, nullable=False)
    trigger_frame_index: Mapped[int] = mapped_column(Integer, nullable=False)
    trigger_pts_ms: Mapped[float] = mapped_column(Float, nullable=False)
    confidence_score: Mapped[float] = mapped_column(Float, nullable=False)
    spatial_context: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    behavior_metadata: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=_utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=_utc_now)

    camera: Mapped[Camera] = relationship()
    evidence: Mapped[Optional["Evidence"]] = relationship(
        back_populates="violation", uselist=False, cascade="all, delete-orphan"
    )
    audit_logs: Mapped[list["ReviewAuditLog"]] = relationship(
        back_populates="violation",
        order_by="ReviewAuditLog.action_timestamp.asc()",
        cascade="all, delete-orphan",
    )


class Evidence(Base):
    """One-to-one keyframe and H.264 clip metadata for each potential violation."""

    __tablename__ = "evidence"

    evidence_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    violation_id: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("violations.violation_id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )
    keyframe_path: Mapped[str] = mapped_column(String(500), nullable=False)
    clip_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    clip_status: Mapped[str] = mapped_column(String(20), nullable=False, default="PENDING")
    clip_duration_seconds: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    clip_metadata: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=_utc_now)

    violation: Mapped[Violation] = relationship(back_populates="evidence")


class ReviewAuditLog(Base):
    """Immutable audit trail of human review decisions."""

    __tablename__ = "review_audit_logs"
    __table_args__ = (
        Index("idx_audit_violation_id", "violation_id"),
        Index("idx_audit_user_id", "user_id"),
    )

    log_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    violation_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("violations.violation_id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.user_id", ondelete="RESTRICT"), nullable=False
    )
    previous_status: Mapped[str] = mapped_column(String(30), nullable=False)
    new_status: Mapped[str] = mapped_column(String(30), nullable=False)
    review_notes: Mapped[str] = mapped_column(Text, nullable=False)
    action_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=_utc_now)

    violation: Mapped[Violation] = relationship(back_populates="audit_logs")
    user: Mapped[User] = relationship()
