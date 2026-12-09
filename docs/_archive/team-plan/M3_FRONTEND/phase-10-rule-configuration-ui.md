# Phase 10: Rule Configuration UI (Zone Editor)

**Track:** M3 — Frontend / Dashboard
**Depends on:** Phase 02, Phase 05 (camera snapshots)

---

## Purpose

Build an interactive HTML5 Canvas polygon editor overlaid on camera snapshots, allowing admins to draw restricted zones and no-parking areas with auto-normalized coordinates.

---

## Tasks

- [ ] 10.1: Canvas/SVG overlay on camera snapshot JPEG.
- [ ] 10.2: Click-to-place polygon vertex tool.
- [ ] 10.3: Visual vertex handles for dragging/editing.
- [ ] 10.4: Auto-normalize coordinates: $x_{\text{norm}} = x_{\text{canvas}} / \text{width}_{\text{canvas}}$.
- [ ] 10.5: Zone type selector (RESTRICTED_AREA, NO_PARKING).
- [ ] 10.6: Save via `POST /api/v1/rules/zones` with normalized vertices.
- [ ] 10.7: Load and display existing zones from `GET /api/v1/rules`.
- [ ] 10.8: Delete zone functionality.

---

## Acceptance Criteria

- [ ] Admin draws polygon on camera snapshot → saves successfully.
- [ ] Coordinates are strictly in [0.0, 1.0] regardless of display size.
- [ ] Existing zones load and display correctly on revisit.
- [ ] Zone type (restricted area / no-parking) is selectable.

---

## Done When

Zone editor draws, saves, loads, and deletes polygon zones with normalized coordinates.
