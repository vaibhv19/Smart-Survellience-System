"""PTS-based dwell accumulator and per-(camera, rule, track) cooldown state machine."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class DwellState(str, Enum):
    """Temporal rule evaluation states using deterministic video PTS."""

    OUTSIDE = "OUTSIDE"
    ACCUMULATING = "ACCUMULATING"
    TRIGGERED = "TRIGGERED"
    COOLDOWN = "COOLDOWN"


TrackKey = tuple[str, str, int]  # (camera_id, rule_id, track_id)


@dataclass
class _TrackDwellRecord:
    state: DwellState = DwellState.OUTSIDE
    entry_pts_ms: Optional[float] = None
    cooldown_until_pts_ms: Optional[float] = None


@dataclass(frozen=True)
class DwellStep:
    """Result of advancing one track's dwell state machine on a frame."""

    state: DwellState
    triggered: bool
    dwell_seconds: float


class DwellTracker:
    """Tracks continuous PTS dwell and cooldown windows per ``(camera_id, rule_id, track_id)``."""

    def __init__(self) -> None:
        self._records: dict[TrackKey, _TrackDwellRecord] = {}

    def get_state(self, camera_id: str, rule_id: str, track_id: int) -> DwellState:
        """Return current state for a tracked entity in a specific rule/camera."""
        record = self._records.get((camera_id, rule_id, track_id))
        return record.state if record is not None else DwellState.OUTSIDE

    def active_track_ids(self, camera_id: str, rule_id: str) -> list[int]:
        """Return track IDs that currently have state entries for ``(camera_id, rule_id)``."""
        return [
            tid
            for (cam, rule, tid), rec in self._records.items()
            if cam == camera_id and rule == rule_id and rec.state != DwellState.OUTSIDE
        ]

    def mark_absent_tracks_outside(
        self,
        camera_id: str,
        rule_id: str,
        present_track_ids: set[int],
        pts_ms: float,
    ) -> None:
        """Reset dwell for previously active tracks that are no longer present in the frame."""
        for (cam, rule, tid), rec in list(self._records.items()):
            if cam == camera_id and rule == rule_id and tid not in present_track_ids:
                if rec.state != DwellState.OUTSIDE:
                    self.update(
                        camera_id=camera_id,
                        rule_id=rule_id,
                        track_id=tid,
                        condition_met=False,
                        pts_ms=pts_ms,
                        dwell_threshold_ms=0.0,
                        cooldown_ms=0.0,
                    )

    def update(
        self,
        *,
        camera_id: str,
        rule_id: str,
        track_id: int,
        condition_met: bool,
        pts_ms: float,
        dwell_threshold_ms: float,
        cooldown_ms: float,
    ) -> DwellStep:
        """Advance state machine for one ``(camera_id, rule_id, track_id)`` using video PTS."""
        if pts_ms < 0.0:
            raise ValueError(f"pts_ms must be >= 0, got {pts_ms}")
        if dwell_threshold_ms < 0.0 or cooldown_ms < 0.0:
            raise ValueError("dwell_threshold_ms and cooldown_ms must be >= 0")

        key: TrackKey = (camera_id, rule_id, track_id)
        rec = self._records.setdefault(key, _TrackDwellRecord())

        if not condition_met:
            rec.entry_pts_ms = None
            rec.state = DwellState.OUTSIDE
            return DwellStep(state=DwellState.OUTSIDE, triggered=False, dwell_seconds=0.0)

        if rec.cooldown_until_pts_ms is not None and pts_ms < rec.cooldown_until_pts_ms:
            rec.state = DwellState.COOLDOWN
            return DwellStep(state=DwellState.COOLDOWN, triggered=False, dwell_seconds=0.0)

        if rec.cooldown_until_pts_ms is not None and pts_ms >= rec.cooldown_until_pts_ms:
            rec.cooldown_until_pts_ms = None
            rec.entry_pts_ms = None

        if rec.entry_pts_ms is None:
            rec.entry_pts_ms = pts_ms

        dwell_ms = max(0.0, pts_ms - rec.entry_pts_ms)
        dwell_seconds = dwell_ms / 1000.0

        if dwell_ms >= dwell_threshold_ms:
            rec.entry_pts_ms = None
            if cooldown_ms > 0.0:
                rec.cooldown_until_pts_ms = pts_ms + cooldown_ms
                rec.state = DwellState.COOLDOWN
            else:
                rec.cooldown_until_pts_ms = None
                rec.state = DwellState.OUTSIDE
            return DwellStep(state=DwellState.TRIGGERED, triggered=True, dwell_seconds=dwell_seconds)

        rec.state = DwellState.ACCUMULATING
        return DwellStep(state=DwellState.ACCUMULATING, triggered=False, dwell_seconds=dwell_seconds)
