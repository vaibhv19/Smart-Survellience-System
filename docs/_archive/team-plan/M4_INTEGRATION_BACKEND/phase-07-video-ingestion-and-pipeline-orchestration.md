# Phase 07: Video Ingestion and Pipeline Orchestration

**Track:** M4 — Integration / Backend (Vaibhav)
**Depends on:** Phase 02 (FastAPI), M1 Phase 04 (detector)

---

## Purpose
Build the video file reader thread, frame generator, and FPS throttling for the processing pipeline.

## Tasks
- [ ] 7.1: Implement `VideoReader` class using OpenCV `cv2.VideoCapture`.
- [ ] 7.2: Frame generator yielding `(frame, frame_index, pts_timestamp_ms)` tuples.
- [ ] 7.3: FPS throttling to match target processing rate.
- [ ] 7.4: Rolling frame buffer (circular buffer, ~240 frames for 8s clip at 30 FPS) for evidence extraction.
- [ ] 7.5: Graceful handling of video end, corrupt frames, resolution changes.

## Acceptance Criteria
- [ ] Video reader processes MP4 files frame-by-frame.
- [ ] PTS timestamps calculated correctly from frame index and FPS.
- [ ] Frame buffer retains configurable number of recent frames.
- [ ] Graceful shutdown on video end.

## Done When
Video reader processes benchmark MP4 with correct PTS and buffer management.
