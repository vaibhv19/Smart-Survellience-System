"""Normalized spatial geometry helpers for zone-based surveillance rules."""

from __future__ import annotations

from typing import Sequence

BBox = tuple[float, float, float, float]
Point2D = tuple[float, float]


def foot_point(bbox: BBox) -> Point2D:
    """Return bottom-center foot/ground contact point ``((x1 + x2) / 2, y2)`` from a normalized bbox."""
    x1, _y1, x2, y2 = bbox
    return ((x1 + x2) / 2.0, y2)


def _point_on_segment(
    px: float,
    py: float,
    ax: float,
    ay: float,
    bx: float,
    by: float,
    eps: float = 1e-9,
) -> bool:
    cross = (px - ax) * (by - ay) - (py - ay) * (bx - ax)
    if abs(cross) > eps:
        return False
    dot = (px - ax) * (bx - ax) + (py - ay) * (by - ay)
    if dot < -eps:
        return False
    sq_len = (bx - ax) ** 2 + (by - ay) ** 2
    return dot <= sq_len + eps


def point_in_polygon(
    px: float,
    py: float,
    polygon: Sequence[Point2D],
    *,
    include_boundary: bool = True,
) -> bool:
    """Return True if ``(px, py)`` lies inside ``polygon`` using ray casting in normalized space."""
    n = len(polygon)
    if n < 3:
        return False

    inside = False
    for i in range(n):
        ax, ay = polygon[i]
        bx, by = polygon[(i + 1) % n]

        if include_boundary and _point_on_segment(px, py, ax, ay, bx, by):
            return True

        intersects_y = (ay > py) != (by > py)
        if intersects_y:
            x_intersect = ax + (py - ay) * (bx - ax) / (by - ay)
            if px < x_intersect:
                inside = not inside

    return inside
