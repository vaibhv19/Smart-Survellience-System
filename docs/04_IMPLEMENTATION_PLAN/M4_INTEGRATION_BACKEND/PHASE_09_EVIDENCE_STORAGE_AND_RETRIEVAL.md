# Phase 09 — Evidence Storage and Retrieval

**Document ID:** `M4-PHASE-09`  
**Track:** M4 — Integration / Backend / System Engineer (Vaibhav)
**Estimated Duration:** Days 29–32 (Stage 6 Master Timeline)  
**Deliverables:** FFmpeg video clip clipping pipeline, annotated JPEG keyframe storage, static media streaming endpoints with HTTP 206 Partial Content byte ranges, WebSocket `CLIP_READY` dispatch, and storage retention policy.

---

## 1. Phase Objective
Implement the multimedia evidence generation, persistence, and streaming subsystem adhering to `EVIDENCE_ALERTING_SPEC.md` and `BACKEND_API_SPEC.md` Section 5. This phase creates background tasks to extract annotated JPEG still keyframes and short H.264 video clips ($\approx 8\text{--}12$ seconds: $5\text{s}$ pre-event $+ \text{duration} + 5\text{s}$ post-event), provides static media endpoints supporting HTTP 206 Partial Content byte ranges to enable browser scrubbing, dispatches `CLIP_READY` notifications over WebSockets, and enforces evidence retention rules.

---

## 2. Why This Phase Exists
Under institutional surveillance standards, an AI detection is only a flagged candidate event; authorized proctors must inspect unambiguous physical evidence before confirming a violation. If evidence generation fails, or if video clips cannot be scrubbed frame-by-frame in web browsers, human verification becomes impossible. Phase 09 guarantees:
- Synchronized dual-media artifacts: Still keyframe for immediate triage; H.264 MP4 clip for motion audit.
- HTTP 206 Partial Content support: Enables the HTML5 video player in M3 to perform smooth timeline scrubbing and frame stepping.
- Non-blocking asynchronous transcoding: FFmpeg runs in background worker threads so the main API event loop is never blocked.
- Privacy protection: Video files are served via controlled REST endpoints, preventing direct exposure of internal host paths.

---

## 3. Prerequisites
- Completion of Phase 03 (Database Implementation) and Phase 08 (Violation Event Integration).
- System FFmpeg installed and accessible in system `PATH`.
- Authoritative evidence specifications in [Evidence & Alerting Specification (`EVIDENCE_ALERTING_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/EVIDENCE_ALERTING_SPEC.md).

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** Bounding box coordinates for still keyframe annotation.
- **M2 Dependency (Tracking & Rule Engine):** Trigger frame index and video presentation timestamp (PTS).
- **M3 Dependency (Frontend / Dashboard):** Consumes `/evidence/keyframes/*` and `/evidence/clips/*`.
- **External & System Dependencies:** `ffmpeg`, OpenCV (`cv2`), `aiofiles`.

---

## 5. Inputs
- Trigger event parameters: `violation_id`, `camera_id`, `trigger_frame_index`, `trigger_pts_ms`, `bounding_box`.
- Frame buffer: In-memory circular buffer from Phase 07 (`CameraWorker`).

---

## 6. Detailed Implementation Tasks

### 6.1 Keyframe Generation & Annotation
Create `app/services/evidence_service.py`:
- Extracts the exact trigger frame from the camera's circular frame buffer.
- Annotates the frame with a high-contrast bounding box (green box with track ID and confidence badge) and timestamp watermark.
- Saves high-resolution JPEG: `data/evidence/keyframes/KEY_{violation_id}.jpg`.
- Relative URL exposed to API: `/api/v1/evidence/keyframes/KEY_{violation_id}.jpg`.

### 6.2 Video Clip Clipping via FFmpeg
In `app/services/evidence_service.py`:
- Computes start and end timestamps:
  $$t_{\text{start}} = \max(0.0, \frac{\text{trigger\_pts\_ms}}{1000.0} - 5.0), \quad t_{\text{end}} = \frac{\text{trigger\_pts\_ms}}{1000.0} + 5.0$$
- Dispatches asynchronous FFmpeg subprocess to extract and encode an H.264/AAC MP4 clip:
  ```bash
  ffmpeg -y -ss {t_start} -to {t_end} -i {source_video} \
         -c:v libx264 -preset fast -crf 23 -pix_fmt yuv420p \
         -movflags +faststart \
         data/evidence/clips/CLIP_{violation_id}.mp4
  ```
- Flags `-movflags +faststart` place the MP4 index (`moov` atom) at the beginning of the file, allowing immediate playback in web browsers before the entire file downloads.
- Updates `evidence` database record: `clip_status="READY"`, `clip_path=...`, `clip_duration_seconds=10.0`.
- Emits WebSocket event: `CLIP_READY` with payload `{"violation_id": violation_id, "clip_url": clip_url}`.

### 6.3 HTTP 206 Partial Content Streaming Handler
Implement `app/api/v1/endpoints/evidence.py`:
- `GET /api/v1/evidence/keyframes/{filename}`: Returns JPEG image (`Content-Type: image/jpeg`).
- `GET /api/v1/evidence/clips/{filename}`:
  - Inspects client `Range` request header (e.g. `bytes=1048576-`).
  - If `Range` header is present:
    - Calculates byte start, byte end, and total content length.
    - Reads exact byte chunk via asynchronous file stream.
    - Returns HTTP `206 Partial Content` with headers:
      - `Content-Range: bytes {start}-{end}/{total_bytes}`
      - `Accept-Ranges: bytes`
      - `Content-Length: {chunk_size}`
      - `Content-Type: video/mp4`
  - If no `Range` header: Returns HTTP `200 OK` with full file stream.

### 6.4 Storage Retention & Cleanup Policy
Implement background maintenance task:
- Deletes unconfirmed evidence media older than 30 days to reclaim disk space.
- Confirmed incident evidence is preserved permanently in the institutional audit archive.

---

## 7. Expected Technical Outputs
1. Asynchronous keyframe generator writing annotated JPEG snapshots.
2. Background FFmpeg worker producing web-optimized H.264 MP4 clips with faststart atoms.
3. Media streaming endpoint supporting HTTP 206 Partial Content byte ranges.
4. WebSocket `CLIP_READY` notification dispatch.

---

## 8. Files, Modules, and Components Created or Modified
- `backend/app/services/evidence_service.py`
- `backend/app/api/v1/endpoints/evidence.py`
- `backend/tests/api/test_evidence.py`

---

## 9. Data and API Requirements
- `GET /api/v1/evidence/keyframes/{filename}`
- `GET /api/v1/evidence/clips/{filename}`
- WebSocket broadcast: `CLIP_READY`

---

## 10. Integration Points
- Upstream: Triggered by `ViolationService` in Phase 08.
- Downstream: Consumed by M3 Evidence Inspection Workspace (Phase 07).

---

## 11. Acceptance Criteria
- [ ] Detecting a violation generates an annotated JPEG keyframe within 200ms.
- [ ] Background FFmpeg process produces playable MP4 clip within 3 seconds.
- [ ] Querying `GET /evidence/clips/{filename}` with a `Range: bytes=0-1023` header returns HTTP 206 with correct `Content-Range` header.
- [ ] Completing video transcoding triggers WebSocket `CLIP_READY` message received by frontend.
- [ ] Requesting a non-existent media file returns HTTP 404 with standard error JSON.

---

## 12. Tests and Verification
- Execute `pytest tests/api/test_evidence.py` testing byte-range headers and full-file downloads.
- Verify that generated MP4 files are valid H.264 streams playable in standard browsers.

---

## 13. Parallel Work Possible with Other Members
- M3 tests video player timeline scrubbing against generated test clips.
- M4 continues with rule configuration in Phase 10.

---

## 14. What This Phase Unblocks
- Unblocks Phase 13 (M3 Frontend Integration) and Phase 14 (End-to-End Vertical Slice).

---

## 15. Potential Blockers and Failure Modes
- FFmpeg process hanging on corrupted video frames (Mitigation: Add 10-second timeout to `subprocess.run`).

---

## 16. Fallback Approach If Dependencies Are Unavailable
If FFmpeg is missing or fails on a video source, `evidence_service` marks `clip_status="FAILED"`, while the high-resolution still keyframe remains available for proctor review.

---

## 17. Documentation Requirements
- Document FFmpeg flags, byte-range header handling, and storage cleanup configuration in `backend/README.md`.
