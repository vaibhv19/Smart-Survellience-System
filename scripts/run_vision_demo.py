"""Run YOLOv8 + Ultralytics ByteTrack on a recorded .mp4 video and write an annotated video to outputs/."""

from __future__ import annotations

import argparse
import pathlib
import sys
import time
from typing import Optional

import cv2
import yaml

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from contracts import CameraConfiguration, RuleConfiguration, TrackedObject
from vision.debug_draw import annotate_frame
from vision.detector_tracker import DetectorTracker, load_inference_config
from vision.video_source import VideoSource


def _load_camera_rules(
    rules_path: pathlib.Path,
    camera_id: str,
) -> list[RuleConfiguration]:
    if not rules_path.exists():
        return []
    raw = yaml.safe_load(rules_path.read_text(encoding="utf-8")) or {}
    parsed = [RuleConfiguration(**item) for item in raw.get("rules", [])]
    return [rule for rule in parsed if rule.camera_id == camera_id]


def _infer_camera_id(video_path: pathlib.Path, cameras_path: pathlib.Path) -> str:
    if cameras_path.exists():
        raw = yaml.safe_load(cameras_path.read_text(encoding="utf-8")) or {}
        for item in raw.get("cameras", []):
            cam = CameraConfiguration(**item)
            if pathlib.Path(cam.source_uri).name == video_path.name:
                return cam.camera_id
    return f"CAM_{video_path.stem.upper()}"


def run_demo(
    video_path: pathlib.Path,
    *,
    camera_id: Optional[str] = None,
    config_path: pathlib.Path = pathlib.Path("config/inference.yaml"),
    rules_path: pathlib.Path = pathlib.Path("config/rules.yaml"),
    cameras_path: pathlib.Path = pathlib.Path("config/cameras.yaml"),
    output_path: Optional[pathlib.Path] = None,
    max_frames: Optional[int] = None,
) -> dict[str, object]:
    """Process ``video_path`` through DetectorTracker and save an annotated .mp4."""
    resolved_camera = camera_id or _infer_camera_id(video_path, cameras_path)
    inference_cfg = load_inference_config(config_path)
    rules = _load_camera_rules(rules_path, resolved_camera)

    target_output = output_path or pathlib.Path("outputs") / f"{video_path.stem}_annotated.mp4"
    target_output.parent.mkdir(parents=True, exist_ok=True)

    tracker = DetectorTracker(config=inference_cfg)
    seen_tracks: dict[int, dict[str, object]] = {}
    frames_processed = 0
    inference_frames = 0
    last_tracks: list[TrackedObject] = []

    with VideoSource(video_path) as source:
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(
            str(target_output),
            fourcc,
            source.native_fps,
            (source.width, source.height),
        )
        if not writer.isOpened():
            raise RuntimeError(f"Failed to open VideoWriter for {target_output}")

        started = time.perf_counter()
        try:
            for frame_index, pts_ms, frame in source:
                if max_frames is not None and frames_processed >= max_frames:
                    break

                result = tracker.process_frame(
                    frame,
                    camera_id=resolved_camera,
                    fps=source.native_fps,
                    frame_index=frame_index,
                    pts_timestamp_ms=pts_ms,
                )
                frames_processed += 1
                if result.inference_ran:
                    inference_frames += 1
                    last_tracks = list(result.tracked_frame.tracked_objects)
                    for obj in last_tracks:
                        entry = seen_tracks.get(obj.track_id)
                        if entry is None:
                            seen_tracks[obj.track_id] = {
                                "class_name": obj.class_name,
                                "first_frame": frame_index,
                                "last_frame": frame_index,
                                "observations": 1,
                            }
                        else:
                            entry["last_frame"] = frame_index
                            entry["observations"] = int(entry["observations"]) + 1

                annotated = annotate_frame(
                    frame,
                    last_tracks,
                    rules,
                    frame_index=frame_index,
                    pts_ms=pts_ms,
                    stride_reused=not result.inference_ran,
                )
                writer.write(annotated)
        finally:
            writer.release()

    elapsed_s = max(1e-9, time.perf_counter() - started)
    measured_fps = frames_processed / elapsed_s

    summary = {
        "video": str(video_path),
        "camera_id": resolved_camera,
        "output": str(target_output),
        "backend": inference_cfg.backend,
        "device": inference_cfg.device,
        "model": inference_cfg.model,
        "imgsz": inference_cfg.imgsz,
        "frame_stride": inference_cfg.frame_stride,
        "frames_processed": frames_processed,
        "inference_frames": inference_frames,
        "native_fps": round(source.native_fps, 2),
        "elapsed_seconds": round(elapsed_s, 2),
        "processing_fps": round(measured_fps, 2),
        "unique_track_ids": sorted(seen_tracks.keys()),
        "track_summary": seen_tracks,
    }
    return summary


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run D1 vision pipeline demo on a recorded .mp4 video")
    parser.add_argument("video_pos", nargs="?", help="Optional positional path to .mp4 video")
    parser.add_argument("--video", dest="video_opt", help="Path to .mp4 video")
    parser.add_argument("--camera-id", default=None, help="Camera ID override (default: match config/cameras.yaml)")
    parser.add_argument("--config", default="config/inference.yaml", help="Path to inference YAML config")
    parser.add_argument("--rules", default="config/rules.yaml", help="Path to rules YAML config")
    parser.add_argument("--cameras", default="config/cameras.yaml", help="Path to cameras YAML config")
    parser.add_argument("--output", default=None, help="Output annotated .mp4 path (default: outputs/<name>_annotated.mp4)")
    parser.add_argument("--max-frames", type=int, default=None, help="Optional max frames limit")
    args = parser.parse_args()
    video_arg = args.video_opt or args.video_pos
    if not video_arg:
        parser.error("Provide a video path via --video <path> or positional argument.")
    args.video = pathlib.Path(video_arg)
    return args


def main() -> int:
    args = _parse_args()
    summary = run_demo(
        args.video,
        camera_id=args.camera_id,
        config_path=pathlib.Path(args.config),
        rules_path=pathlib.Path(args.rules),
        cameras_path=pathlib.Path(args.cameras),
        output_path=pathlib.Path(args.output) if args.output else None,
        max_frames=args.max_frames,
    )
    print("=== Vision Demo Summary ===")
    print(f"Video:            {summary['video']} ({summary['camera_id']})")
    print(
        f"Config:           backend={summary['backend']} device={summary['device']} "
        f"model={summary['model']} imgsz={summary['imgsz']} stride={summary['frame_stride']}"
    )
    print(
        f"Frames:           {summary['frames_processed']} total / {summary['inference_frames']} inferred "
        f"(native {summary['native_fps']} FPS)"
    )
    print(f"Elapsed:          {summary['elapsed_seconds']}s")
    print(f"Processing FPS:   {summary['processing_fps']} FPS")
    print(f"Output saved:     {summary['output']}")
    print(f"Unique track IDs: {summary['unique_track_ids']}")
    for tid, info in summary["track_summary"].items():
        print(
            f"  - track #{tid} ({info['class_name']}): frames {info['first_frame']}..{info['last_frame']} "
            f"({info['observations']} tracked hits)"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
