# Phase 05: Live Monitoring

**Track:** M3 — Frontend / Dashboard
**Depends on:** Phase 02 (design system)

---

## Purpose

Build the live camera monitoring grid with snapshot refreshing, camera status indicators, and toggleable overlays.

---

## Tasks

- [ ] 5.1: Camera grid layout (2×2, 3×3 configurable).
- [ ] 5.2: Fetch camera list from `GET /api/v1/cameras`.
- [ ] 5.3: Periodic snapshot refresh (~1 FPS) from `GET /api/v1/cameras/{id}/snapshot`.
- [ ] 5.4: Camera status badges (ONLINE/OFFLINE).
- [ ] 5.5: Toggleable overlay controls (bounding boxes, zones, tripwires).
- [ ] 5.6: Camera offline placeholder state.

---

## Acceptance Criteria

- [ ] Grid displays all registered cameras with status.
- [ ] Snapshots refresh periodically without memory leaks.
- [ ] Offline cameras show placeholder with status badge.

---

## Done When

Camera grid renders with live snapshots and status indicators.
