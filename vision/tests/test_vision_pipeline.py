"""Unit tests for D1 vision pipeline: VideoSource, DetectorTracker normalization/empty frames, debug_draw, and pick_zone."""

from __future__ import annotations

import pathlib

import cv2
import numpy as np
import pytest
import yaml

from contracts import RuleConfiguration, RuleGeometry, TrackedFrame, TrackedObject
from scripts.pick_zone import format_vertices_yaml, normalize_pixel_point
from vision.debug_draw import annotate_frame, draw_tracked_objects, draw_zone_polygons
from vision.detector_tracker import DetectorTracker, InferenceConfig
from vision.video_source import VideoSource, compute_pts_ms


class _FakeTensor:
    def __init__(self, data: list) -> None:
        self._data = data

    def tolist(self) -> list:
        return self._data


class _FakeBoxes:
    def __init__(self, xyxy, cls, conf, track_ids) -> None:
        self.xyxy = _FakeTensor(xyxy)
        self.cls = _FakeTensor(cls)
        self.conf = _FakeTensor(conf)
        self.id = _FakeTensor(track_ids) if track_ids is not None else None

    def __len__(self) -> int:
        return len(self.xyxy._data)


class _FakeResult:
    def __init__(self, boxes, names) -> None:
        self.boxes = boxes
        self.names = names


class _FakeEmptyYOLO:
    def __init__(self) -> None:
        self.calls: list[dict] = []

    def track(self, frame, **kwargs):
        self.calls.append(kwargs)
        return [_FakeResult(boxes=None, names={0: "person"})]


class _FakeRichYOLO:
    def __init__(self) -> None:
        self.calls: list[dict] = []

    def track(self, frame, **kwargs):
        self.calls.append(kwargs)
        boxes = _FakeBoxes(
            xyxy=[
                [-10.0, 100.0, 200.0, 400.0],   # person clipped at x1=0
                [250.0, 150.0, 450.0, 350.0],   # bus -> vehicle
                [500.0, 200.0, 620.0, 480.0],   # truck -> vehicle
                [100.0, 50.0, 180.0, 160.0],    # motorcycle -> motorcycle
                [300.0, 20.0, 340.0, 60.0],     # bird -> ignored
            ],
            cls=[0, 5, 7, 3, 14],
            conf=[0.92, 0.85, 0.78, 0.88, 0.61],
            track_ids=[1, 2, 3, 4, 5],
        )
        names = {0: "person", 3: "motorcycle", 5: "bus", 7: "truck", 14: "bird"}
        return [_FakeResult(boxes, names)]


def test_detector_tracker_emits_tracked_frame_with_normalized_boxes_and_classes() -> None:
    fake_model = _FakeRichYOLO()
    cfg = InferenceConfig(backend="pytorch", device="cpu", imgsz=640, frame_stride=1)
    tracker = DetectorTracker(config=cfg, model=fake_model)

    frame = np.zeros((500, 1000, 3), dtype=np.uint8)
    result = tracker.process_frame(frame, camera_id="CAM_CORRIDOR_01", fps=20.0)

    assert isinstance(result.tracked_frame, TrackedFrame)
    assert result.inference_ran is True
    assert result.tracked_frame.frame_index == 0
    assert result.tracked_frame.pts_timestamp_ms == 0.0
    assert fake_model.calls[0]["classes"] == [0, 2, 3, 5, 7]

    objs = result.tracked_frame.tracked_objects
    assert [o.class_name for o in objs] == ["person", "vehicle", "vehicle", "motorcycle"]
    assert [o.track_id for o in objs] == [1, 2, 3, 4]

    # Box 0 clipped x1=-10 -> 0.0, x2=200/1000=0.2, y1=100/500=0.2, y2=400/500=0.8
    assert objs[0].bbox_normalized == (0.0, 0.2, 0.2, 0.8)
    assert objs[0].foot_point_normalized == (0.1, 0.8)


def test_detector_tracker_zero_detections_returns_empty_lists_never_none() -> None:
    fake_model = _FakeEmptyYOLO()
    cfg = InferenceConfig(backend="pytorch", device="cpu", imgsz=640, frame_stride=1)
    tracker = DetectorTracker(config=cfg, model=fake_model)

    frame = np.zeros((240, 320, 3), dtype=np.uint8)
    result = tracker.process_frame(frame, camera_id="CAM_CORRIDOR_01", fps=25.0)

    assert result.detection_batch.detections == []
    assert result.tracked_batch.active_tracks == []
    assert result.tracked_frame.tracked_objects == []


def test_video_source_yields_deterministic_pts_from_temp_mp4(tmp_path: pathlib.Path) -> None:
    video_path = tmp_path / "synthetic.mp4"
    writer = cv2.VideoWriter(
        str(video_path),
        cv2.VideoWriter_fourcc(*"mp4v"),
        20.0,
        (160, 120),
    )
    assert writer.isOpened()
    for i in range(5):
        img = np.full((120, 160, 3), i * 30, dtype=np.uint8)
        writer.write(img)
    writer.release()

    with VideoSource(video_path) as src:
        yielded = list(src)
        native_fps = src.native_fps

    assert len(yielded) == 5
    assert [idx for idx, _, _ in yielded] == [0, 1, 2, 3, 4]
    expected_pts = [compute_pts_ms(i, native_fps) for i in range(5)]
    assert [pts for _, pts, _ in yielded] == pytest.approx(expected_pts)
    assert yielded[0][2].shape == (120, 160, 3)

    with pytest.raises(FileNotFoundError):
        VideoSource(tmp_path / "missing.mp4")


def test_debug_draw_renders_boxes_and_polygons_without_mutating_source() -> None:
    frame = np.zeros((200, 400, 3), dtype=np.uint8)
    rule = RuleConfiguration(
        rule_id="RC_TEST_ZONE",
        camera_id="CAM_CORRIDOR_01",
        rule_type="RESTRICTED_AREA",
        is_enabled=True,
        geometry=RuleGeometry(
            vertices_normalized=[(0.1, 0.2), (0.5, 0.2), (0.5, 0.8), (0.1, 0.8)]
        ),
        parameters={"dwell_time_seconds": 2.0, "cooldown_seconds": 30.0, "severity": "MEDIUM"},
    )
    obj = TrackedObject(
        track_id=3,
        class_name="person",
        confidence=0.9,
        bbox_normalized=(0.2, 0.3, 0.4, 0.7),
        foot_point_normalized=(0.3, 0.7),
    )

    drawn_zones = draw_zone_polygons(frame, [rule], copy=True)
    drawn_boxes = draw_tracked_objects(frame, [obj], copy=True)
    annotated = annotate_frame(frame, [obj], [rule], frame_index=4, pts_ms=160.0, stride_reused=True)

    assert np.all(frame == 0)
    assert drawn_zones.sum() > 0
    assert drawn_boxes.sum() > 0
    assert annotated.sum() > 0


def test_pick_zone_normalization_and_yaml_formatting() -> None:
    pts = [
        normalize_pixel_point(-5, 100, 1000, 500),
        normalize_pixel_point(500, 250, 1000, 500),
        normalize_pixel_point(1200, 600, 1000, 500),
    ]
    assert pts == [(0.0, 0.2), (0.5, 0.5), (1.0, 1.0)]

    yaml_text = format_vertices_yaml(pts)
    parsed = yaml.safe_load(yaml_text)
    geom = RuleGeometry(**parsed)
    assert geom.vertices_normalized == pts
