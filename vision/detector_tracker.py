"""Ultralytics YOLOv8 + ByteTrack detector/tracker configured via config/inference.yaml (CPU/OpenVINO)."""

from __future__ import annotations

import math
import pathlib
from dataclasses import dataclass
from typing import Any, Callable, Literal, Optional

import numpy as np
import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

from contracts import (
    ALLOWED_CLASS_NAMES,
    ActiveTrack,
    Detection,
    DetectionBatch,
    Resolution,
    TrackedBatch,
    TrackedFrame,
    TrackedObject,
    TrackState,
)

COCO_TO_DEMO_CLASS: dict[int, str] = {
    0: "person",
    2: "vehicle",      # car
    3: "motorcycle",
    5: "vehicle",      # bus
    7: "vehicle",      # truck
}

PYTORCH_DEVICES = ("cpu",)
OPENVINO_DEVICES = ("intel:cpu", "intel:gpu", "intel:npu")


class InferenceConfig(BaseModel):
    """Configuration schema for config/inference.yaml (no CUDA support)."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    backend: Literal["pytorch", "openvino"] = "pytorch"
    device: Literal["cpu", "intel:cpu", "intel:gpu", "intel:npu"] = "cpu"
    model: str = Field(default="yolov8n.pt", min_length=1)
    imgsz: int = Field(default=640, gt=0)
    frame_stride: int = Field(default=2, ge=1)
    models_dir: str = Field(default="models", min_length=1)
    confidence_threshold: float = Field(default=0.25, ge=0.0, le=1.0)
    tracker: str = Field(default="bytetrack.yaml", min_length=1)
    classes: Optional[list[int]] = Field(default_factory=lambda: sorted(COCO_TO_DEMO_CLASS.keys()))

    @model_validator(mode="after")
    def validate_backend_device_pair(self) -> "InferenceConfig":
        if self.backend == "pytorch" and self.device not in PYTORCH_DEVICES:
            raise ValueError(
                f"PyTorch backend only supports {PYTORCH_DEVICES} in this build, got {self.device!r}"
            )
        if self.backend == "openvino" and self.device not in OPENVINO_DEVICES:
            raise ValueError(
                f"OpenVINO backend requires one of {OPENVINO_DEVICES}, got {self.device!r}"
            )
        return self


def load_inference_config(path: str | pathlib.Path = "config/inference.yaml") -> InferenceConfig:
    """Load and validate inference configuration from YAML."""
    cfg_path = pathlib.Path(path)
    if not cfg_path.exists():
        raise FileNotFoundError(f"Inference config not found: {cfg_path}")
    raw = yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}
    return InferenceConfig(**raw)


def resolve_openvino_model_dir(model_name: str, models_dir: str | pathlib.Path = "models") -> pathlib.Path:
    """Return expected exported OpenVINO model directory under models/."""
    stem = pathlib.Path(model_name).stem
    return pathlib.Path(models_dir) / f"{stem}_openvino_model"


def resolve_model_source(config: InferenceConfig) -> str:
    """Resolve the model path/identifier to pass to Ultralytics YOLO()."""
    if config.backend == "openvino":
        ov_dir = resolve_openvino_model_dir(config.model, config.models_dir)
        if not ov_dir.exists():
            raise FileNotFoundError(
                f"OpenVINO exported model not found at {ov_dir}. "
                "Run `python scripts/export_openvino.py` first."
            )
        return str(ov_dir)

    local_candidate = pathlib.Path(config.model)
    if local_candidate.exists():
        return str(local_candidate)
    in_models = pathlib.Path(config.models_dir) / local_candidate.name
    if in_models.exists():
        return str(in_models)
    return config.model


def map_class_name(cls_id: int, names_map: Optional[dict[int, str]] = None) -> Optional[str]:
    """Map model class ID/label to an approved demo class name, or None to ignore."""
    if names_map and cls_id in names_map:
        raw_name = str(names_map[cls_id]).strip().lower()
        if raw_name in ("car", "bus", "truck", "vehicle"):
            return "vehicle"
        if raw_name in ALLOWED_CLASS_NAMES:
            return raw_name
    return COCO_TO_DEMO_CLASS.get(cls_id)


def _clamp_bbox_norm(
    x1: float, y1: float, x2: float, y2: float, width: int, height: int
) -> Optional[tuple[float, float, float, float]]:
    nx1 = max(0.0, min(1.0, x1 / width))
    ny1 = max(0.0, min(1.0, y1 / height))
    nx2 = max(0.0, min(1.0, x2 / width))
    ny2 = max(0.0, min(1.0, y2 / height))
    if not (nx1 < nx2 and ny1 < ny2):
        return None
    return (round(nx1, 6), round(ny1, 6), round(nx2, 6), round(ny2, 6))


def _default_yolo_loader(model_source: str, task: Optional[str] = None) -> Any:
    from ultralytics import YOLO

    return YOLO(model_source, task=task) if task else YOLO(model_source)


@dataclass(frozen=True)
class FrameResult:
    """Combined Contract 1, Contract 2, and TrackedFrame outputs for a processed video frame."""

    detection_batch: DetectionBatch
    tracked_batch: TrackedBatch
    tracked_frame: TrackedFrame
    inference_ran: bool


class DetectorTracker:
    """Runs pretrained YOLOv8 + Ultralytics ByteTrack with stride and PTS tracking."""

    def __init__(
        self,
        config: Optional[InferenceConfig] = None,
        config_path: str | pathlib.Path = "config/inference.yaml",
        model: Any = None,
        model_loader: Callable[..., Any] = _default_yolo_loader,
    ) -> None:
        self.config = config or load_inference_config(config_path)
        self._model = model
        self._model_loader = model_loader
        self._frame_counter = 0
        self._prev_centroids: dict[int, tuple[float, float, float]] = {}

    def _ensure_model(self) -> Any:
        if self._model is None:
            source = resolve_model_source(self.config)
            task = "detect" if self.config.backend == "openvino" else None
            self._model = self._model_loader(source, task=task)
        return self._model

    def reset_frame_state(self) -> None:
        """Reset frame counter and velocity history between independent videos."""
        self._frame_counter = 0
        self._prev_centroids.clear()

    def process_frame(
        self,
        frame: np.ndarray,
        camera_id: str,
        fps: float = 30.0,
        frame_index: Optional[int] = None,
        pts_timestamp_ms: Optional[float] = None,
    ) -> FrameResult:
        """Process one BGR frame, honoring frame_stride while advancing frame_index and PTS."""
        if fps <= 0.0:
            raise ValueError(f"fps must be > 0, got {fps}")
        height, width = frame.shape[:2]
        idx = self._frame_counter if frame_index is None else frame_index
        self._frame_counter = idx + 1
        pts_ms = ((idx / fps) * 1000.0) if pts_timestamp_ms is None else float(pts_timestamp_ms)

        resolution = Resolution(width=int(width), height=int(height))

        if idx % self.config.frame_stride != 0:
            return FrameResult(
                detection_batch=DetectionBatch(
                    camera_id=camera_id,
                    frame_index=idx,
                    pts_timestamp_ms=pts_ms,
                    native_resolution=resolution,
                    detections=[],
                ),
                tracked_batch=TrackedBatch(
                    camera_id=camera_id,
                    frame_index=idx,
                    pts_timestamp_ms=pts_ms,
                    active_tracks=[],
                ),
                tracked_frame=TrackedFrame(
                    camera_id=camera_id,
                    frame_index=idx,
                    pts_timestamp_ms=pts_ms,
                    native_resolution=resolution,
                    inference_ran=False,
                    tracked_objects=[],
                ),
                inference_ran=False,
            )

        model = self._ensure_model()
        track_kwargs: dict[str, Any] = {
            "persist": True,
            "tracker": self.config.tracker,
            "imgsz": self.config.imgsz,
            "conf": self.config.confidence_threshold,
            "device": self.config.device,
            "verbose": False,
        }
        if self.config.classes is not None:
            track_kwargs["classes"] = self.config.classes
        results = model.track(frame, **track_kwargs)

        detections: list[Detection] = []
        active_tracks: list[ActiveTrack] = []
        tracked_objects: list[TrackedObject] = []
        result = results[0] if results else None
        boxes = getattr(result, "boxes", None) if result is not None else None
        names_map = getattr(result, "names", None) if result is not None else None

        if boxes is not None and len(boxes) > 0:
            xyxy_list = boxes.xyxy.tolist()
            cls_list = boxes.cls.tolist()
            conf_list = boxes.conf.tolist()
            id_list = boxes.id.tolist() if getattr(boxes, "id", None) is not None else [None] * len(xyxy_list)

            for det_i, (xyxy, cls_raw, conf_raw, tid_raw) in enumerate(
                zip(xyxy_list, cls_list, conf_list, id_list)
            ):
                class_name = map_class_name(int(cls_raw), names_map)
                if class_name is None:
                    continue
                bbox = _clamp_bbox_norm(
                    float(xyxy[0]), float(xyxy[1]), float(xyxy[2]), float(xyxy[3]), width, height
                )
                if bbox is None:
                    continue
                conf = max(0.0, min(1.0, float(conf_raw)))
                detections.append(
                    Detection(
                        detection_id=f"det_{idx}_{det_i:02d}",
                        class_name=class_name,
                        confidence=conf,
                        bbox_normalized=bbox,
                    )
                )
                if tid_raw is not None and int(tid_raw) >= 1:
                    track_id = int(tid_raw)
                    cx = round((bbox[0] + bbox[2]) / 2.0, 6)
                    cy = round(bbox[3], 6)
                    vel = self._compute_velocity(track_id, cx, cy, pts_ms)
                    active_tracks.append(
                        ActiveTrack(
                            track_id=track_id,
                            class_name=class_name,
                            track_state=TrackState.TRACKED,
                            confidence=conf,
                            bbox_normalized=bbox,
                            centroid_normalized=(cx, cy),
                            velocity_norm_per_sec=vel,
                        )
                    )
                    tracked_objects.append(
                        TrackedObject(
                            track_id=track_id,
                            class_name=class_name,
                            confidence=conf,
                            bbox_normalized=bbox,
                            foot_point_normalized=(cx, cy),
                            track_state=TrackState.TRACKED,
                            velocity_norm_per_sec=vel,
                        )
                    )

        return FrameResult(
            detection_batch=DetectionBatch(
                camera_id=camera_id,
                frame_index=idx,
                pts_timestamp_ms=pts_ms,
                native_resolution=resolution,
                detections=detections,
            ),
            tracked_batch=TrackedBatch(
                camera_id=camera_id,
                frame_index=idx,
                pts_timestamp_ms=pts_ms,
                active_tracks=active_tracks,
            ),
            tracked_frame=TrackedFrame(
                camera_id=camera_id,
                frame_index=idx,
                pts_timestamp_ms=pts_ms,
                native_resolution=resolution,
                inference_ran=True,
                tracked_objects=tracked_objects,
            ),
            inference_ran=True,
        )

    def _compute_velocity(self, track_id: int, cx: float, cy: float, pts_ms: float) -> float:
        prev = self._prev_centroids.get(track_id)
        self._prev_centroids[track_id] = (cx, cy, pts_ms)
        if prev is None:
            return 0.0
        px, py, p_pts = prev
        dt_sec = (pts_ms - p_pts) / 1000.0
        if dt_sec <= 0.0:
            return 0.0
        return round(math.hypot(cx - px, cy - py) / dt_sec, 6)
