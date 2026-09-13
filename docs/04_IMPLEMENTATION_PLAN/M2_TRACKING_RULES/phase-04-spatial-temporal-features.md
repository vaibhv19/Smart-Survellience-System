# Phase 04: Spatial & Temporal Feature Engine

**Track:** M2 — Tracking / Rules
**Depends on:** Phase 02 (ByteTrack), Phase 03 (track history)
**Unblocks:** Phase 05–09 (all rule implementations)

---

## Purpose

Build the spatial geometry and temporal analysis primitives that all rules depend on: point-in-polygon containment, directional line crossing, and dwell-time accumulation.

---

## Objectives

1. Implement vectorized ray-casting Point-in-Polygon (PIP) in normalized [0.0, 1.0] space.
2. Implement directional tripwire line crossing detection.
3. Implement PTS-based dwell-time accumulators ($\Delta t = \text{pts}_{\text{current}} - \text{pts}_{\text{entry}}$).
4. Implement cooldown manager preventing duplicate alerts per `(track_id, zone_id)`.

---

## Tasks

- [ ] 4.1: Implement `point_in_polygon()` in `utils/geometry.py` using ray-casting.
- [ ] 4.2: Implement `check_line_crossing()` for directional tripwire.
- [ ] 4.3: Implement `DwellTimeTracker` with PTS-only timing (no wall-clock).
- [ ] 4.4: Implement `CooldownManager` with configurable window (default 30s).
- [ ] 4.5: Unit tests with complex concave/convex polygons, edge cases.

---

## Key Implementation

### Point-in-Polygon (Ray Casting)
```python
def point_in_polygon(px: float, py: float, polygon: list[tuple[float, float]]) -> bool:
    """Ray-casting algorithm. All coordinates in [0.0, 1.0]."""
    n = len(polygon)
    inside = False
    j = n - 1
    for i in range(n):
        xi, yi = polygon[i]
        xj, yj = polygon[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside
```

### Dwell State Machine
```
OUTSIDE ──[enters polygon]──▶ ACCUMULATING ──[dwell ≥ threshold]──▶ TRIGGERED ──▶ COOLDOWN
   ▲                              │                                                  │
   └──────────[exits polygon]─────┘                    [cooldown expires]─────────────┘
```

---

## Acceptance Criteria

- [ ] PIP correctly classifies points inside/outside complex polygons.
- [ ] Dwell timer triggers only after PTS threshold (e.g., 2.0s) regardless of processing speed.
- [ ] Cooldown prevents duplicate alerts within window.
- [ ] Line crossing detects direction correctly.

---

## Done When

All geometry and temporal primitives pass unit tests with edge cases; ready for rule implementations.
