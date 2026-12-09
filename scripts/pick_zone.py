"""Interactive OpenCV polygon zone picker printing normalized YAML vertices for config/rules.yaml."""

from __future__ import annotations

import argparse
import pathlib
import sys
from typing import Optional, Sequence

import cv2
import numpy as np

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from vision.video_source import VideoSource


def normalize_pixel_point(
    x: int,
    y: int,
    width: int,
    height: int,
    precision: int = 4,
) -> tuple[float, float]:
    """Normalize integer pixel coordinates ``(x, y)`` into clamped ``[0.0, 1.0]`` bounds."""
    if width <= 0 or height <= 0:
        raise ValueError(f"Frame width and height must be > 0, got {width}x{height}")
    nx = max(0.0, min(1.0, x / float(width)))
    ny = max(0.0, min(1.0, y / float(height)))
    return (round(nx, precision), round(ny, precision))


def format_vertices_yaml(vertices: Sequence[tuple[float, float]], indent: int = 6) -> str:
    """Format normalized vertices as YAML ready to paste under geometry: in config/rules.yaml."""
    if len(vertices) < 3:
        raise ValueError(f"At least 3 polygon vertices are required, got {len(vertices)}")
    pad = " " * indent
    item_pad = " " * (indent + 2)
    lines = [f"{pad}vertices_normalized:"]
    for vx, vy in vertices:
        lines.append(f"{item_pad}- [{vx:.4f}, {vy:.4f}]")
    return "\n".join(lines)


def _render_picker_frame(base_frame: np.ndarray, points_px: Sequence[tuple[int, int]]) -> np.ndarray:
    canvas = base_frame.copy()
    height, width = canvas.shape[:2]

    if len(points_px) >= 2:
        pts_arr = np.array(points_px, dtype=np.int32).reshape((-1, 1, 2))
        cv2.polylines(
            canvas,
            [pts_arr],
            isClosed=len(points_px) >= 3,
            color=(0, 220, 255),
            thickness=2,
            lineType=cv2.LINE_AA,
        )

    for idx, (px, py) in enumerate(points_px):
        nx, ny = normalize_pixel_point(px, py, width, height)
        cv2.circle(canvas, (px, py), 5, (0, 255, 120), -1, lineType=cv2.LINE_AA)
        cv2.putText(
            canvas,
            f"P{idx + 1} ({nx:.2f}, {ny:.2f})",
            (min(width - 140, px + 8), max(22, py - 8)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (255, 255, 255),
            1,
            cv2.LINE_AA,
        )

    help_text = (
        f"Points: {len(points_px)} | Left-click: add | Right-click/z: undo | "
        "c: clear | Enter: print YAML | q/Esc: quit"
    )
    cv2.rectangle(canvas, (0, 0), (width, 30), (20, 20, 20), -1)
    cv2.putText(canvas, help_text, (10, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (235, 235, 235), 1, cv2.LINE_AA)
    return canvas


def pick_polygon_interactive(video_path: pathlib.Path, frame_index: int = 0) -> Optional[list[tuple[float, float]]]:
    """Show the target frame in an OpenCV window and return normalized vertices on Enter."""
    frame = VideoSource(video_path).read_frame(frame_index=frame_index)
    height, width = frame.shape[:2]
    points_px: list[tuple[int, int]] = []
    window_name = f"Zone Picker - {video_path.name}"

    def _on_mouse(event: int, x: int, y: int, _flags: int, _userdata: object) -> None:
        if event == cv2.EVENT_LBUTTONDOWN:
            points_px.append((x, y))
        elif event == cv2.EVENT_RBUTTONDOWN and points_px:
            points_px.pop()

    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
    cv2.setMouseCallback(window_name, _on_mouse)

    try:
        while True:
            cv2.imshow(window_name, _render_picker_frame(frame, points_px))
            key = cv2.waitKey(20) & 0xFF
            if key in (13, 10):  # Enter
                if len(points_px) < 3:
                    print("Need at least 3 vertices before pressing Enter.", file=sys.stderr)
                    continue
                return [normalize_pixel_point(px, py, width, height) for px, py in points_px]
            if key in (ord("z"), ord("u"), 8):  # z / u / Backspace
                if points_px:
                    points_px.pop()
            elif key == ord("c"):
                points_px.clear()
            elif key in (ord("q"), 27):  # q / Esc
                return None
    finally:
        cv2.destroyAllWindows()


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Interactive OpenCV polygon picker for config/rules.yaml")
    parser.add_argument("video_pos", nargs="?", help="Optional positional path to .mp4 video")
    parser.add_argument("--video", dest="video_opt", help="Path to .mp4 video")
    parser.add_argument("--frame-index", type=int, default=0, help="Frame index to display (default: 0)")
    parser.add_argument(
        "--indent",
        type=int,
        default=6,
        help="Leading spaces for printed YAML snippet (default: 6 to match config/rules.yaml)",
    )
    args = parser.parse_args()
    video_arg = args.video_opt or args.video_pos
    if not video_arg:
        parser.error("Provide a video path via --video <path> or positional argument.")
    args.video = pathlib.Path(video_arg)
    return args


def main() -> int:
    args = _parse_args()
    vertices = pick_polygon_interactive(args.video, frame_index=args.frame_index)
    if vertices is None:
        print("Cancelled without saving polygon.", file=sys.stderr)
        return 1
    print("\n# Paste into config/rules.yaml under geometry:")
    print(format_vertices_yaml(vertices, indent=args.indent))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
