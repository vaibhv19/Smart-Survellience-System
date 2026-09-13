# Phase 07: Evidence Viewer

**Track:** M3 — Frontend / Dashboard
**Depends on:** Phase 06 (violation history)
**Unblocks:** Phase 08 (review workflow)

---

## Purpose

Build the detailed incident evidence viewer with side-by-side keyframe and HTML5 video player supporting scrubbing, seeking, and frame-stepping.

---

## Tasks

- [ ] 7.1: Incident detail page at `/incidents/:id`.
- [ ] 7.2: Fetch from `GET /api/v1/violations/{id}`.
- [ ] 7.3: Display annotated keyframe image with bounding box overlay.
- [ ] 7.4: HTML5 `<video>` player for H.264 clip with scrub bar.
- [ ] 7.5: Frame-stepping controls (±1 frame).
- [ ] 7.6: Buffer banner when `clip_status === "PENDING"` → auto-mount on `CLIP_READY`.
- [ ] 7.7: Telemetry panel: Rule Type, Camera, Confidence, Track ID, Dwell Time.

---

## Acceptance Criteria

- [ ] Keyframe displays with bounding box overlay.
- [ ] Video plays with smooth scrubbing (requires HTTP 206 from M4).
- [ ] Frame-step buttons advance/rewind single frames.
- [ ] Pending clip shows spinner; auto-loads when ready.
- [ ] Telemetry panel shows all metadata fields.

---

## Done When

Evidence viewer displays keyframe + video with scrubbing and all metadata.
