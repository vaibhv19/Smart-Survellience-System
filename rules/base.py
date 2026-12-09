"""Abstract base class for pure-Python surveillance rule evaluators."""

from __future__ import annotations

from abc import ABC, abstractmethod

from contracts import PotentialViolationEvent, RuleConfiguration, TrackedFrame


class BaseRule(ABC):
    """Base contract implemented by every stateless-interface rule evaluator."""

    def __init__(self, rule_config: RuleConfiguration) -> None:
        self.rule_config = rule_config

    @abstractmethod
    def evaluate(
        self,
        tracked_frame: TrackedFrame,
        camera_id: str,
    ) -> list[PotentialViolationEvent]:
        """Evaluate one tracked frame for ``camera_id`` and emit potential violations."""
