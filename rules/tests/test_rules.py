"""Unit tests for pure-Python rule geometry, dwell state machine, RESTRICTED_AREA, NO_PARKING, and RuleEngine."""

from __future__ import annotations

import pathlib
import uuid

import pytest

from contracts import (
    Resolution,
    ReviewStatus,
    RuleConfiguration,
    RuleGeometry,
    RuleParameters,
    RuleType,
    Severity,
    TrackedFrame,
    TrackedObject,
)
from rules import (
    DwellState,
    DwellTracker,
    NoParkingRule,
    RestrictedAreaRule,
    RuleEngine,
    foot_point,
    point_in_polygon,
)

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
RECT_ZONE = [(0.2, 0.2), (0.6, 0.2), (0.6, 0.8), (0.2, 0.8)]
# Concave U-shaped polygon with an open center pocket x=[0.35..0.65], y=[0.20..0.55]
U_CONCAVE_ZONE = [
    (0.20, 0.20),
    (0.35, 0.20),
    (0.35, 0.55),
    (0.65, 0.55),
    (0.65, 0.20),
    (0.80, 0.20),
    (0.80, 0.80),
    (0.20, 0.80),
]


def _make_obj(
    *,
    track_id: int = 1,
    class_name: str = "person",
    cx: float = 0.4,
    y2: float = 0.5,
    w: float = 0.08,
    h: float = 0.2,
    confidence: float = 0.9,
) -> TrackedObject:
    x1 = max(0.0, cx - w / 2.0)
    x2 = min(1.0, cx + w / 2.0)
    y1 = max(0.0, y2 - h)
    return TrackedObject(
        track_id=track_id,
        class_name=class_name,
        confidence=confidence,
        bbox_normalized=(x1, y1, x2, y2),
        foot_point_normalized=((x1 + x2) / 2.0, y2),
    )


def _make_frame(
    *,
    camera_id: str = "CAM_CORRIDOR_01",
    frame_index: int = 0,
    pts_ms: float = 0.0,
    objects: list[TrackedObject] | None = None,
    inference_ran: bool = True,
) -> TrackedFrame:
    return TrackedFrame(
        camera_id=camera_id,
        frame_index=frame_index,
        pts_timestamp_ms=pts_ms,
        native_resolution=Resolution(width=1280, height=720),
        inference_ran=inference_ran,
        tracked_objects=objects or [],
    )


def _restricted_cfg(
    *,
    vertices=RECT_ZONE,
    dwell_seconds: float = 2.0,
    cooldown_seconds: float = 30.0,
    severity: Severity = Severity.HIGH,
) -> RuleConfiguration:
    return RuleConfiguration(
        rule_id="RC_TEST_RESTRICTED",
        camera_id="CAM_CORRIDOR_01",
        rule_type=RuleType.RESTRICTED_AREA,
        is_enabled=True,
        geometry=RuleGeometry(vertices_normalized=vertices),
        parameters=RuleParameters(
            dwell_time_seconds=dwell_seconds,
            cooldown_seconds=cooldown_seconds,
            severity=severity,
        ),
    )


def _no_parking_cfg(
    *,
    vertices=RECT_ZONE,
    dwell_seconds: float = 5.0,
    cooldown_seconds: float = 60.0,
    stationary_threshold: float = 0.05,
    severity: Severity = Severity.LOW,
) -> RuleConfiguration:
    return RuleConfiguration(
        rule_id="RC_TEST_NO_PARKING",
        camera_id="CAM_DRIVEWAY_01",
        rule_type=RuleType.NO_PARKING,
        is_enabled=True,
        geometry=RuleGeometry(vertices_normalized=vertices),
        parameters=RuleParameters(
            dwell_time_seconds=dwell_seconds,
            cooldown_seconds=cooldown_seconds,
            severity=severity,
            stationary_velocity_threshold=stationary_threshold,
        ),
    )


def test_geometry_foot_point_and_concave_polygon() -> None:
    assert foot_point((0.2, 0.1, 0.6, 0.8)) == pytest.approx((0.4, 0.8))

    # Left and right arms plus bottom bridge of U-shape -> inside
    assert point_in_polygon(0.25, 0.30, U_CONCAVE_ZONE) is True
    assert point_in_polygon(0.72, 0.30, U_CONCAVE_ZONE) is True
    assert point_in_polygon(0.50, 0.70, U_CONCAVE_ZONE) is True

    # Concave notch pocket -> outside!
    assert point_in_polygon(0.50, 0.35, U_CONCAVE_ZONE) is False
    # Fully exterior point -> outside
    assert point_in_polygon(0.95, 0.50, U_CONCAVE_ZONE) is False
    # Boundary vertex -> inside by default
    assert point_in_polygon(0.20, 0.20, U_CONCAVE_ZONE) is True


def test_dwell_state_machine_outside_accumulating_triggered_cooldown_and_reset() -> None:
    tracker = DwellTracker()
    cam, rule, tid = "CAM_1", "RULE_1", 42

    assert tracker.get_state(cam, rule, tid) == DwellState.OUTSIDE

    s0 = tracker.update(
        camera_id=cam,
        rule_id=rule,
        track_id=tid,
        condition_met=True,
        pts_ms=1000.0,
        dwell_threshold_ms=2000.0,
        cooldown_ms=10000.0,
    )
    assert s0.state == DwellState.ACCUMULATING
    assert s0.triggered is False

    # Leaving resets back to OUTSIDE
    s_exit = tracker.update(
        camera_id=cam,
        rule_id=rule,
        track_id=tid,
        condition_met=False,
        pts_ms=2000.0,
        dwell_threshold_ms=2000.0,
        cooldown_ms=10000.0,
    )
    assert s_exit.state == DwellState.OUTSIDE
    assert tracker.get_state(cam, rule, tid) == DwellState.OUTSIDE

    # Re-enter at 3000ms -> triggers at 5000ms -> cooldown through <15000ms
    tracker.update(
        camera_id=cam,
        rule_id=rule,
        track_id=tid,
        condition_met=True,
        pts_ms=3000.0,
        dwell_threshold_ms=2000.0,
        cooldown_ms=10000.0,
    )
    s_trig = tracker.update(
        camera_id=cam,
        rule_id=rule,
        track_id=tid,
        condition_met=True,
        pts_ms=5000.0,
        dwell_threshold_ms=2000.0,
        cooldown_ms=10000.0,
    )
    assert s_trig.state == DwellState.TRIGGERED
    assert s_trig.triggered is True
    assert s_trig.dwell_seconds == pytest.approx(2.0)

    s_cool = tracker.update(
        camera_id=cam,
        rule_id=rule,
        track_id=tid,
        condition_met=True,
        pts_ms=10000.0,
        dwell_threshold_ms=2000.0,
        cooldown_ms=10000.0,
    )
    assert s_cool.state == DwellState.COOLDOWN
    assert s_cool.triggered is False


def test_restricted_area_brief_transit_does_not_trigger() -> None:
    rule = RestrictedAreaRule(_restricted_cfg(dwell_seconds=2.0))
    events = []
    for idx, pts in enumerate([0.0, 500.0, 1000.0, 1500.0, 1900.0]):
        frame = _make_frame(frame_index=idx, pts_ms=pts, objects=[_make_obj(track_id=7, cx=0.4, y2=0.5)])
        events.extend(rule.evaluate(frame, "CAM_CORRIDOR_01"))
    # Track steps outside at 2500ms
    exit_frame = _make_frame(frame_index=5, pts_ms=2500.0, objects=[_make_obj(track_id=7, cx=0.9, y2=0.5)])
    events.extend(rule.evaluate(exit_frame, "CAM_CORRIDOR_01"))

    assert events == []


def test_restricted_area_sustained_stay_triggers_once_with_expected_fields() -> None:
    rule = RestrictedAreaRule(_restricted_cfg(dwell_seconds=2.0, cooldown_seconds=30.0, severity=Severity.HIGH))
    all_events = []
    for idx, pts in enumerate([1000.0, 1500.0, 2000.0, 2500.0, 3000.0, 4000.0, 5000.0]):
        obj = _make_obj(track_id=9, cx=0.4, y2=0.5, confidence=0.87)
        all_events.extend(rule.evaluate(_make_frame(frame_index=idx, pts_ms=pts, objects=[obj]), "CAM_CORRIDOR_01"))

    assert len(all_events) == 1
    ev = all_events[0]
    assert ev.rule_type == RuleType.RESTRICTED_AREA
    assert ev.severity == Severity.HIGH
    assert ev.confidence_score == pytest.approx(0.87)
    assert ev.review_status == ReviewStatus.PENDING_REVIEW
    assert ev.trigger_pts_ms == pytest.approx(3000.0)
    assert ev.primary_track_id == 9
    assert ev.behavior_metadata.dwell_time_seconds == pytest.approx(2.0)
    assert ev.violation_id.startswith("viol_")
    uuid.UUID(ev.violation_id.removeprefix("viol_"))


def test_restricted_area_cooldown_suppresses_repeats() -> None:
    rule = RestrictedAreaRule(_restricted_cfg(dwell_seconds=2.0, cooldown_seconds=10.0))
    triggered_pts: list[float] = []

    for idx in range(18):
        pts = idx * 1000.0
        frame = _make_frame(frame_index=idx, pts_ms=pts, objects=[_make_obj(track_id=3, cx=0.4, y2=0.5)])
        for ev in rule.evaluate(frame, "CAM_CORRIDOR_01"):
            triggered_pts.append(ev.trigger_pts_ms)

    # Triggers at 2000ms, cooldown ends at 12000ms -> re-accumulates 12000..14000 -> second trigger at 14000ms
    assert triggered_pts == [2000.0, 14000.0]


def test_restricted_area_leaving_resets_dwell_accumulator() -> None:
    rule = RestrictedAreaRule(_restricted_cfg(dwell_seconds=2.0, cooldown_seconds=30.0))
    events = []
    # Inside 0..1500ms (1.5s < 2.0s)
    for idx, pts in enumerate([0.0, 1000.0, 1500.0]):
        events.extend(rule.evaluate(_make_frame(frame_index=idx, pts_ms=pts, objects=[_make_obj(cx=0.4, y2=0.5)]), "CAM_CORRIDOR_01"))
    # Leaves at 1600ms
    events.extend(rule.evaluate(_make_frame(frame_index=3, pts_ms=1600.0, objects=[_make_obj(cx=0.05, y2=0.5)]), "CAM_CORRIDOR_01"))
    # Re-enters at 2000ms, still inside at 3500ms (only 1.5s continuous) -> 0 events
    for idx, pts in enumerate([2000.0, 3500.0], start=4):
        events.extend(rule.evaluate(_make_frame(frame_index=idx, pts_ms=pts, objects=[_make_obj(cx=0.4, y2=0.5)]), "CAM_CORRIDOR_01"))
    assert events == []

    # Reaches 2.0s after re-entry at 4000ms -> triggers once
    events.extend(rule.evaluate(_make_frame(frame_index=6, pts_ms=4000.0, objects=[_make_obj(cx=0.4, y2=0.5)]), "CAM_CORRIDOR_01"))
    assert len(events) == 1
    assert events[0].trigger_pts_ms == pytest.approx(4000.0)


def test_restricted_area_concave_polygon_bay_ignored_and_arm_triggers() -> None:
    rule = RestrictedAreaRule(_restricted_cfg(vertices=U_CONCAVE_ZONE, dwell_seconds=2.0))

    # Track 1 stands in the concave pocket (0.50, 0.35) for 4.0s -> 0 events
    bay_events = []
    for idx, pts in enumerate([0.0, 1000.0, 2000.0, 3000.0, 4000.0]):
        bay_events.extend(
            rule.evaluate(
                _make_frame(frame_index=idx, pts_ms=pts, objects=[_make_obj(track_id=1, cx=0.50, y2=0.35)]),
                "CAM_CORRIDOR_01",
            )
        )
    assert bay_events == []

    # Track 2 stands inside left arm (0.28, 0.35) for 2.0s -> 1 event
    arm_events = []
    for idx, pts in enumerate([5000.0, 6000.0, 7000.0]):
        arm_events.extend(
            rule.evaluate(
                _make_frame(frame_index=idx + 5, pts_ms=pts, objects=[_make_obj(track_id=2, cx=0.28, y2=0.35)]),
                "CAM_CORRIDOR_01",
            )
        )
    assert len(arm_events) == 1
    assert arm_events[0].primary_track_id == 2


def test_no_parking_moving_vehicle_does_not_trigger() -> None:
    rule = NoParkingRule(_no_parking_cfg(dwell_seconds=5.0, stationary_threshold=0.05))
    events = []

    # Moving across rectangle at 0.06/sec over 6.5s (13 steps * 500ms) -> displacement >= 0.05 per 1s
    for idx in range(14):
        pts = idx * 500.0
        cx = 0.22 + (idx * 0.028)  # 0.056 per second inside [0.22 .. 0.584]
        obj = _make_obj(track_id=10, class_name="vehicle", cx=min(0.58, cx), y2=0.60)
        events.extend(rule.evaluate(_make_frame(camera_id="CAM_DRIVEWAY_01", frame_index=idx, pts_ms=pts, objects=[obj]), "CAM_DRIVEWAY_01"))

    assert events == []


def test_no_parking_stationary_vehicle_and_motorcycle_trigger() -> None:
    rule = NoParkingRule(_no_parking_cfg(dwell_seconds=5.0, stationary_threshold=0.05))
    events = []

    # Vehicle #11 stays stationary (tiny 0.002 jitter) and motorcycle #12 stays stationary;
    # pedestrian #99 is ignored by NoParkingRule.
    for idx in range(7):
        pts = idx * 1000.0
        jitter = 0.002 if idx % 2 else 0.0
        objs = [
            _make_obj(track_id=11, class_name="vehicle", cx=0.35 + jitter, y2=0.55, confidence=0.84),
            _make_obj(track_id=12, class_name="motorcycle", cx=0.48, y2=0.65, confidence=0.79),
            _make_obj(track_id=99, class_name="person", cx=0.30, y2=0.50, confidence=0.95),
        ]
        events.extend(
            rule.evaluate(
                _make_frame(camera_id="CAM_DRIVEWAY_01", frame_index=idx, pts_ms=pts, objects=objs),
                "CAM_DRIVEWAY_01",
            )
        )

    assert len(events) == 2
    assert {ev.primary_track_id for ev in events} == {11, 12}
    assert all(ev.rule_type == RuleType.NO_PARKING for ev in events)
    assert all(ev.review_status == ReviewStatus.PENDING_REVIEW for ev in events)
    assert {ev.behavior_metadata.associated_class for ev in events} == {"vehicle", "motorcycle"}


def test_rule_engine_loads_config_yaml_and_preserves_dwell_across_skipped_stride_frames() -> None:
    engine = RuleEngine.from_yaml(REPO_ROOT / "config" / "rules.yaml")

    assert [type(r) for r in engine.get_rules_for_camera("CAM_CORRIDOR_01")] == [RestrictedAreaRule]
    assert [type(r) for r in engine.get_rules_for_camera("CAM_DRIVEWAY_01")] == [NoParkingRule]

    # Simulate frame_stride=2: even frames run inference inside corridor zone [0.25..0.45, 0.30..0.75],
    # odd frames have inference_ran=False with empty tracked_objects.
    emitted = []
    for idx in range(9):  # pts: 0, 500, 1000, ..., 4000ms
        pts = idx * 500.0
        if idx % 2 == 0:
            frame = _make_frame(
                camera_id="CAM_CORRIDOR_01",
                frame_index=idx,
                pts_ms=pts,
                inference_ran=True,
                objects=[_make_obj(track_id=5, class_name="person", cx=0.35, y2=0.55)],
            )
        else:
            frame = _make_frame(
                camera_id="CAM_CORRIDOR_01",
                frame_index=idx,
                pts_ms=pts,
                inference_ran=False,
                objects=[],
            )
        emitted.extend(engine.evaluate(frame))

    assert len(emitted) == 1
    assert emitted[0].rule_id == "RC_RESTRICTED_SERVER_01"
    assert emitted[0].trigger_pts_ms == pytest.approx(2000.0)
