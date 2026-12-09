"""Configurable rule engine loading config/rules.yaml and dispatching frames per camera."""

from __future__ import annotations

import pathlib
from typing import Optional, Sequence

import yaml

from contracts import (
    PotentialViolationEvent,
    RuleConfiguration,
    RuleType,
    TrackedFrame,
)
from rules.base import BaseRule
from rules.dwell import DwellTracker
from rules.no_parking import NoParkingRule
from rules.restricted_area import RestrictedAreaRule


def build_rule(
    rule_config: RuleConfiguration,
    *,
    dwell_tracker: Optional[DwellTracker] = None,
) -> Optional[BaseRule]:
    """Instantiate the appropriate BaseRule subclass for an enabled demo rule config."""
    if not rule_config.is_enabled:
        return None
    if rule_config.rule_type == RuleType.RESTRICTED_AREA:
        return RestrictedAreaRule(rule_config, dwell_tracker=dwell_tracker)
    if rule_config.rule_type == RuleType.NO_PARKING:
        return NoParkingRule(rule_config, dwell_tracker=dwell_tracker)
    raise NotImplementedError(
        f"Rule type {rule_config.rule_type.value} is not enabled in the current demo build"
    )


class RuleEngine:
    """Loads validated RuleConfiguration entries and evaluates enabled rules per camera."""

    def __init__(
        self,
        rule_configs: Sequence[RuleConfiguration],
        *,
        dwell_tracker: Optional[DwellTracker] = None,
    ) -> None:
        self.dwell_tracker = dwell_tracker or DwellTracker()
        self.rule_configs: list[RuleConfiguration] = list(rule_configs)
        self._rules_by_camera: dict[str, list[BaseRule]] = {}

        for cfg in self.rule_configs:
            rule = build_rule(cfg, dwell_tracker=self.dwell_tracker)
            if rule is not None:
                self._rules_by_camera.setdefault(cfg.camera_id, []).append(rule)

    @classmethod
    def from_yaml(
        cls,
        rules_path: str | pathlib.Path = "config/rules.yaml",
    ) -> "RuleEngine":
        """Load rules from YAML file (e.g., config/rules.yaml) and construct engine."""
        cfg_path = pathlib.Path(rules_path)
        if not cfg_path.exists():
            raise FileNotFoundError(f"Rules config not found: {cfg_path}")
        raw = yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}
        rule_configs = [RuleConfiguration(**item) for item in raw.get("rules", [])]
        return cls(rule_configs)

    @property
    def rules_by_camera(self) -> dict[str, list[BaseRule]]:
        """Mapping from camera_id to enabled rule evaluator instances."""
        return {cam: list(rules) for cam, rules in self._rules_by_camera.items()}

    def get_rules_for_camera(self, camera_id: str) -> list[BaseRule]:
        """Return enabled rules configured for ``camera_id``."""
        return list(self._rules_by_camera.get(camera_id, []))

    def evaluate(
        self,
        tracked_frame: TrackedFrame,
        camera_id: Optional[str] = None,
    ) -> list[PotentialViolationEvent]:
        """Run all enabled rules for the camera against ``tracked_frame``."""
        target_camera = camera_id or tracked_frame.camera_id
        events: list[PotentialViolationEvent] = []
        for rule in self._rules_by_camera.get(target_camera, []):
            events.extend(rule.evaluate(tracked_frame, target_camera))
        return events
