"""Idempotent database seeding for demo admin user, cameras, and rules."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Callable

import yaml
from sqlalchemy.orm import Session

from backend.config import Settings
from backend.models import Camera, RuleConfigRecord, User
from contracts import CameraConfiguration, RuleConfiguration

_RULE_TARGET_CLASS: dict[str, str] = {
    "RESTRICTED_AREA": "person",
    "NO_PARKING": "vehicle",
    "HELMET_VIOLATION": "motorcycle",
}


def seed_database(
    db: Session,
    settings: Settings,
    hash_password_fn: Callable[[str], str],
) -> None:
    """Seed one ADMIN user, cameras from YAML, and rules from YAML if absent."""
    existing_admin = db.query(User).filter(User.username == settings.demo_admin_username).first()
    if existing_admin is None:
        db.add(
            User(
                user_id=f"usr_{uuid.uuid4()}",
                username=settings.demo_admin_username,
                password_hash=hash_password_fn(settings.demo_admin_password),
                full_name=settings.demo_admin_full_name,
                role="ADMIN",
                is_active=True,
                created_at=datetime.now(timezone.utc),
            )
        )

    if settings.cameras_config_path.exists():
        raw_cams = yaml.safe_load(settings.cameras_config_path.read_text(encoding="utf-8")) or {}
        for item in raw_cams.get("cameras", []):
            cam = CameraConfiguration(**item)
            existing_cam = db.get(Camera, cam.camera_id)
            if existing_cam is None:
                db.add(
                    Camera(
                        camera_id=cam.camera_id,
                        display_name=cam.display_name,
                        source_type=cam.source_type,
                        source_uri=cam.source_uri,
                        native_fps=cam.native_fps,
                        resolution_width=cam.resolution.width,
                        resolution_height=cam.resolution.height,
                        is_active=cam.is_active,
                        created_at=datetime.now(timezone.utc),
                    )
                )

    db.flush()

    if settings.rules_config_path.exists():
        raw_rules = yaml.safe_load(settings.rules_config_path.read_text(encoding="utf-8")) or {}
        for item in raw_rules.get("rules", []):
            rule = RuleConfiguration(**item)
            existing_rule = db.get(RuleConfigRecord, rule.rule_id)
            if existing_rule is None:
                db.add(
                    RuleConfigRecord(
                        rule_id=rule.rule_id,
                        camera_id=rule.camera_id,
                        rule_type=rule.rule_type.value,
                        target_class=_RULE_TARGET_CLASS.get(rule.rule_type.value, "person"),
                        geometry_data=rule.geometry.model_dump(),
                        parameters=rule.parameters.model_dump(mode="json"),
                        is_enabled=rule.is_enabled,
                        updated_at=datetime.now(timezone.utc),
                    )
                )

    db.commit()
