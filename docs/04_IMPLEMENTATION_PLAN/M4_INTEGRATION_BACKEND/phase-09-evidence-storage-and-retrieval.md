# Phase 09: Evidence Storage and Retrieval

**Track:** M4 — Integration / Backend (Vaibhav)
**Depends on:** Phase 07 (frame buffer), Phase 08 (violation events)

---

## Purpose
Implement the two-phase evidence lifecycle: instant JPEG keyframe extraction and async H.264 clip transcoding with HTTP 206 byte-range streaming.

## Two-Phase Lifecycle
- **Phase 1 ($t=0$):** Extract trigger frame → render bounding boxes → save `KEY_<id>.jpg` → insert evidence DB record → broadcast `NEW_INCIDENT`.
- **Phase 2 ($t=+5$s):** Buffer 3s pre + 5s post (8s clip) → async FFmpeg transcode → save `CLIP_<id>.mp4` → update `clip_status='READY'` → broadcast `CLIP_READY`.

## Tasks
- [ ] 9.1: Keyframe extraction from frame buffer with OpenCV bounding box overlay.
- [ ] 9.2: Save annotated JPEG to `evidence/keyframes/`.
- [ ] 9.3: Async FFmpeg worker with `-movflags +faststart` and `ultrafast` preset.
- [ ] 9.4: `GET /api/v1/evidence/keyframes/{file}` — JPEG serving.
- [ ] 9.5: `GET /api/v1/evidence/clips/{file}` — H.264 with HTTP 206 Partial Content.
- [ ] 9.6: `CLIP_READY` WebSocket broadcast on transcode completion.

## Acceptance Criteria
- [ ] Keyframe generated within 200ms of violation event.
- [ ] Video clip is valid H.264 with FastStart (moov atom first).
- [ ] HTTP 206 byte-range requests work for video scrubbing.
- [ ] `CLIP_READY` WebSocket fires after transcode.

## Done When
Evidence pipeline: keyframe instant, clip async, both streamable via HTTP.
