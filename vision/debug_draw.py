"""OpenCV drawing utilities for bounding boxes, track IDs, foot-points, and zone polygons."""

from __future__ import annotations

from typing import Optional, Sequence, Union

import cv2
import numpy as np

from contracts import ActiveTrack, RuleConfiguration, RuleType, TrackedObject

TrackLike = Union[TrackedObject, ActiveTrack]

# BGR color palettes for classes and rule zone types
CLASS_COLORS_BGR: dict[str, tuple[int, int, int]] = {
    "person": (60, 210, 80),
    "vehicle": (235, 165, 45),
    "motorcycle": (0, 200, 255),
    "helmet": (220, 120, 255),
}

RULE_COLORS_BGR: dict[RuleType, tuple[int, int, int]] = {
    RuleType.RESTRICTED_AREA: (60, 70, 235),
    RuleType.NO_PARKING: (0, 175, 255),
    RuleType.HELMET_VIOLATION: (200, 90, 235),
}


def norm_point_to_pixel(point: tuple[float, float], width: int, height: int) -> tuple[int, int]:
    """Convert a normalized ``(x, y)`` point in ``[0, 1]`` to clamped integer pixel coordinates."""
    px = max(0, min(width - 1, int(round(point[0] * width))))
    py = max(0, min(height - 1, int(round(point[1] * height))))
    return (px, py)


def norm_bbox_to_pixels(
    bbox: tuple[float, float, float, float], width: int, height: int
) -> tuple[int, int, int, int]:
    """Convert normalized ``[x1, y1, x2, y2]`` box to pixel coordinates."""
    x1, y1 = norm_point_to_pixel((bbox[0], bbox[1]), width, height)
    x2, y2 = norm_point_to_pixel((bbox[2], bbox[3]), width, height)
    return (x1, y1, max(x1 + 1, x2), max(y1 + 1, y2))


def draw_zone_polygons(
    frame: np.ndarray,
    rules: Sequence[RuleConfiguration],
    *,
    copy: bool = True,
    fill_alpha: float = 0.14,
) -> np.ndarray:
    """Draw configured rule polygons and non-punitive zone labels onto a BGR frame."""
    canvas = frame.copy() if copy else frame
    if not rules:
        return canvas

    height, width = canvas.shape[:2]
    overlay = canvas.copy()

    for rule in rules:
        if not rule.is_enabled:
            continue
        pts_px = [norm_point_to_pixel(pt, width, height) for pt in rule.geometry.vertices_normalized]
        polygon = np.array(pts_px, dtype=np.int32).reshape((-1, 1, 2))
        color = RULE_COLORS_BGR.get(rule.rule_type, (0, 200, 255))

        cv2.fillPoly(overlay, [polygon], color)
        cv2.polylines(canvas, [polygon], isClosed=True, color=color, thickness=2, lineType=cv2.LINE_AA)

        anchor_x, anchor_y = pts_px[0]
        label = f"{rule.rule_id} [{rule.rule_type.value}]"
        label_y = max(18, anchor_y - 6)
        cv2.putText(
            canvas,
            label,
            (anchor_x, label_y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            color,
            1,
            cv2.LINE_AA,
        )

    if 0.0 < fill_alpha < 1.0:
        cv2.addWeighted(overlay, fill_alpha, canvas, 1.0 - fill_alpha, 0.0, dst=canvas)
    return canvas


def draw_tracked_objects(
    frame: np.ndarray,
    tracked_objects: Sequence[TrackLike],
    *,
    copy: bool = True,
) -> np.ndarray:
    """Draw bounding boxes, track IDs, confidence scores, and foot-points onto a BGR frame."""
    canvas = frame.copy() if copy else frame
    height, width = canvas.shape[:2]

    for obj in tracked_objects:
        x1, y1, x2, y2 = norm_bbox_to_pixels(obj.bbox_normalized, width, height)
        color = CLASS_COLORS_BGR.get(obj.class_name, (200, 200, 200))
        cv2.rectangle(canvas, (x1, y1), (x2, y2), color, 2)

        foot_norm = (
            obj.foot_point_normalized
            if isinstance(obj, TrackedObject)
            else obj.centroid_normalized
        )
        fx, fy = norm_point_to_pixel(foot_norm, width, height)
        cv2.circle(canvas, (fx, fy), 4, color, -1, lineType=cv2.LINE_AA)

        label = f"#{obj.track_id} {obj.class_name} {obj.confidence:.2f}"
        (tw, th), baseline = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
        box_top = max(th + 6, y1)
        cv2.rectangle(
            canvas,
            (x1, box_top - th - 6),
            (min(width - 1, x1 + tw + 6), box_top + baseline - 2),
            color,
            -1,
        )
        cv2.putText(
            canvas,
            label,
            (x1 + 3, box_top - 4),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (15, 15, 15),
            1,
            cv2.LINE_AA,
        )

    return canvas


def annotate_frame(
    frame: np.ndarray,
    tracked_objects: Sequence[TrackLike] = (),
    rules: Sequence[RuleConfiguration] = (),
    *,
    frame_index: Optional[int] = None,
    pts_ms: Optional[float] = None,
    stride_reused: bool = False,
) -> np.ndarray:
    """Render zones, tracked boxes, and optional PTS HUD onto a copied BGR frame."""
    canvas = draw_zone_polygons(frame, rules, copy=True)
    draw_tracked_objects(canvas, tracked_objects, copy=False)

    if frame_index is not None or pts_ms is not None:
        parts: list[str] = []
        if frame_index is not None:
            parts.append(f"frame={frame_index}")
        if pts_ms is not None:
            parts.append(f"pts={pts_ms:.1f}ms")
        parts.append(f"tracks={len(tracked_objects)}")
        if stride_reused:
            parts.append("stride-held")
        hud = " | ".join(parts)
        cv2.putText(
            canvas,
            hud,
            (12, 24),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (255, 255, 255),
            2,
            cv2.LINE_AA,
        )
    return canvas
