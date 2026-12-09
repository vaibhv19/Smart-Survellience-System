"""Unit tests for vision/detector_tracker.py config loading, stride, PTS, and OpenVINO paths."""

from __future__ import annotations

import pathlib

import numpy as np
import pytest
from pydantic import ValidationError

from vision.detector_tracker import (
    DetectorTracker,
    InferenceConfig,
    load_inference_config,
    map_class_name,
    resolve_model_source,
    resolve_openvino_model_dir,
)

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]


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


class _FakeYOLO:
    def __init__(self) -> None:
        self.calls: list[dict] = []

    def track(self, frame, **kwargs):
        self.calls.append(kwargs)
        boxes = _FakeBoxes(
            xyxy=[[100.0, 200.0, 300.0, 800.0], [400.0, 500.0, 700.0, 900.0], [10.0, 10.0, 50.0, 50.0]],
            cls=[0, 2, 16],  # person, car->vehicle, dog->ignored
            conf=[0.91, 0.84, 0.77],
            track_ids=[7, 12, 99],
        )
        names = {0: "person", 2: "car", 16: "dog"}
        return [_FakeResult(boxes, names)]


def test_load_default_inference_yaml() -> None:
    cfg = load_inference_config(REPO_ROOT / "config" / "inference.yaml")
    assert cfg.backend == "pytorch"
    assert cfg.device == "cpu"
    assert cfg.model == "yolov8n.pt"
    assert cfg.imgsz == 640
    assert cfg.frame_stride == 2


def test_inference_config_rejects_cuda_and_mismatched_backend_device() -> None:
    with pytest.raises(ValidationError):
        InferenceConfig(backend="pytorch", device="cuda")  # type: ignore[arg-type]

    with pytest.raises(ValidationError):
        InferenceConfig(backend="pytorch", device="intel:gpu")

    with pytest.raises(ValidationError):
        InferenceConfig(backend="openvino", device="cpu")


def test_stride_skips_intermediate_frames_while_advancing_index_and_pts() -> None:
    fake_model = _FakeYOLO()
    cfg = InferenceConfig(backend="pytorch", device="cpu", imgsz=640, frame_stride=2)
    tracker = DetectorTracker(config=cfg, model=fake_model)
    frame = np.zeros((1000, 1000, 3), dtype=np.uint8)

    r0 = tracker.process_frame(frame, camera_id="CAM_01", fps=25.0)
    r1 = tracker.process_frame(frame, camera_id="CAM_01", fps=25.0)
    r2 = tracker.process_frame(frame, camera_id="CAM_01", fps=25.0)

    assert r0.inference_ran is True
    assert r1.inference_ran is False
    assert r2.inference_ran is True
    assert len(fake_model.calls) == 2

    # frame_index and pts_timestamp_ms advance on every frame, including skipped frame 1
    assert [r0.detection_batch.frame_index, r1.detection_batch.frame_index, r2.detection_batch.frame_index] == [0, 1, 2]
    assert [r0.detection_batch.pts_timestamp_ms, r1.detection_batch.pts_timestamp_ms, r2.detection_batch.pts_timestamp_ms] == [0.0, 40.0, 80.0]

    # COCO mapping: person + car->vehicle, dog ignored
    assert [d.class_name for d in r0.detection_batch.detections] == ["person", "vehicle"]
    assert [t.track_id for t in r0.tracked_batch.active_tracks] == [7, 12]
    assert r1.detection_batch.detections == []
    assert r1.tracked_batch.active_tracks == []


def test_openvino_model_resolution_and_device_forwarding(tmp_path: pathlib.Path) -> None:
    ov_dir = resolve_openvino_model_dir("yolov8n.pt", tmp_path)
    cfg = InferenceConfig(backend="openvino", device="intel:gpu", models_dir=str(tmp_path), frame_stride=1)

    with pytest.raises(FileNotFoundError):
        resolve_model_source(cfg)

    ov_dir.mkdir(parents=True)
    assert resolve_model_source(cfg) == str(ov_dir)

    loaded_args: list[tuple[str, str | None]] = []
    fake_model = _FakeYOLO()

    def fake_loader(source: str, task: str | None = None):
        loaded_args.append((source, task))
        return fake_model

    tracker = DetectorTracker(config=cfg, model_loader=fake_loader)
    frame = np.zeros((100, 100, 3), dtype=np.uint8)
    tracker.process_frame(frame, camera_id="CAM_01")

    assert loaded_args == [(str(ov_dir), "detect")]
    assert fake_model.calls[0]["device"] == "intel:gpu"
    assert fake_model.calls[0]["imgsz"] == 640


def test_coco_class_mapping() -> None:
    assert map_class_name(0) == "person"
    assert map_class_name(2) == "vehicle"
    assert map_class_name(3) == "motorcycle"
    assert map_class_name(5) == "vehicle"
    assert map_class_name(7) == "vehicle"
    assert map_class_name(16) is None
