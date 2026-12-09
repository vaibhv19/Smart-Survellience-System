"""Benchmark average processing FPS across PyTorch CPU and OpenVINO Intel devices.

Do not run until recorded .mp4 test videos are present under data/videos/.
"""

from __future__ import annotations

import argparse
import pathlib
import sys
import time
from dataclasses import dataclass

import cv2

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from vision.detector_tracker import DetectorTracker, InferenceConfig, load_inference_config

BENCHMARK_COMBOS: tuple[tuple[str, str], ...] = (
    ("pytorch", "cpu"),
    ("openvino", "intel:cpu"),
    ("openvino", "intel:gpu"),
    ("openvino", "intel:npu"),
)
IMGSZ_VALUES: tuple[int, ...] = (480, 640)
STRIDE_VALUES: tuple[int, ...] = (1, 2, 3)


@dataclass(frozen=True)
class BenchmarkRow:
    backend: str
    device: str
    imgsz: int
    stride: int
    frames: int
    elapsed_s: float
    fps: float
    status: str


def run_combo(
    video_path: pathlib.Path,
    base_config: InferenceConfig,
    backend: str,
    device: str,
    imgsz: int,
    stride: int,
    max_frames: int | None = None,
) -> BenchmarkRow:
    """Measure average FPS for a single (backend, device, imgsz, stride) configuration."""
    cfg = InferenceConfig(
        backend=backend,  # type: ignore[arg-type]
        device=device,    # type: ignore[arg-type]
        model=base_config.model,
        imgsz=imgsz,
        frame_stride=stride,
        models_dir=base_config.models_dir,
        confidence_threshold=base_config.confidence_threshold,
        tracker=base_config.tracker,
    )
    tracker = DetectorTracker(config=cfg)

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video file: {video_path}")

    native_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    if native_fps <= 0.0:
        native_fps = 30.0

    frames_processed = 0
    try:
        # Warm up on first frame outside loop so initialization overhead is separated.
        ok, first_frame = cap.read()
        if not ok or first_frame is None:
            raise RuntimeError(f"Video contains no readable frames: {video_path}")
        tracker.process_frame(first_frame, camera_id="BENCH_CAM", fps=native_fps)
        frames_processed += 1

        start = time.perf_counter()
        while True:
            if max_frames is not None and frames_processed >= max_frames:
                break
            ok, frame = cap.read()
            if not ok or frame is None:
                break
            tracker.process_frame(frame, camera_id="BENCH_CAM", fps=native_fps)
            frames_processed += 1
        elapsed = max(time.perf_counter() - start, 1e-9)
    finally:
        cap.release()

    # Exclude warm-up frame from timed count if additional frames were processed.
    timed_frames = max(frames_processed - 1, 1)
    avg_fps = timed_frames / elapsed
    return BenchmarkRow(
        backend=backend,
        device=device,
        imgsz=imgsz,
        stride=stride,
        frames=frames_processed,
        elapsed_s=elapsed,
        fps=avg_fps,
        status="OK",
    )


def format_table(rows: list[BenchmarkRow]) -> str:
    """Render benchmark results as a readable ASCII table."""
    header = (
        f"{'Backend':<10} {'Device':<11} {'imgsz':>5} {'Stride':>6} "
        f"{'Frames':>7} {'Elapsed(s)':>10} {'Avg FPS':>8}  Status"
    )
    sep = "-" * len(header)
    lines = [header, sep]
    for row in rows:
        fps_str = f"{row.fps:8.2f}" if row.status == "OK" else f"{'-':>8}"
        el_str = f"{row.elapsed_s:10.2f}" if row.status == "OK" else f"{'-':>10}"
        lines.append(
            f"{row.backend:<10} {row.device:<11} {row.imgsz:>5} {row.stride:>6} "
            f"{row.frames:>7} {el_str} {fps_str}  {row.status}"
        )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Benchmark PyTorch CPU and OpenVINO Intel CPU/GPU/NPU FPS across imgsz & stride."
    )
    parser.add_argument("--video", type=pathlib.Path, required=True, help="Path to recorded .mp4 clip.")
    parser.add_argument("--config", type=pathlib.Path, default=pathlib.Path("config/inference.yaml"))
    parser.add_argument(
        "--max-frames",
        type=int,
        default=None,
        help="Optional maximum frames per benchmark run.",
    )
    args = parser.parse_args()

    if not args.video.exists():
        print(f"ERROR: Video file not found: {args.video}", file=sys.stderr)
        return 2

    base_config = load_inference_config(args.config)
    rows: list[BenchmarkRow] = []

    for backend, device in BENCHMARK_COMBOS:
        for imgsz in IMGSZ_VALUES:
            for stride in STRIDE_VALUES:
                try:
                    row = run_combo(
                        video_path=args.video,
                        base_config=base_config,
                        backend=backend,
                        device=device,
                        imgsz=imgsz,
                        stride=stride,
                        max_frames=args.max_frames,
                    )
                except Exception as exc:  # noqa: BLE001 — intentionally skip unsupported hardware/backends
                    row = BenchmarkRow(
                        backend=backend,
                        device=device,
                        imgsz=imgsz,
                        stride=stride,
                        frames=0,
                        elapsed_s=0.0,
                        fps=0.0,
                        status=f"SKIPPED ({type(exc).__name__}: {exc})",
                    )
                rows.append(row)

    print(format_table(rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
