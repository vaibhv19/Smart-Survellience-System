# Phase 07 — Violation Details and Evidence Viewer

**Document ID:** `M3-PHASE-07`  
**Track:** M3 — Frontend / Dashboard Engineer  
**Estimated Duration:** Days 22–25 (Stage 5 Master Timeline)  
**Deliverables:** Dedicated incident evidence workspace (`/incidents/:id`), navigation breadcrumbs back to history, dual-media viewer (annotated JPEG keyframe and custom HTML5 video player with scrubbing/frame-stepping), incident telemetry panel, dynamic transcoding buffer banner, and audit log history display.

---

## 1. Phase Objective
Construct the central human-in-the-loop evidence inspection workspace (`/incidents/:id`). The view pairs an annotated high-resolution static keyframe with an interactive HTML5 video player equipped with timeline scrubbing and precise frame-stepping controls. It renders full incident telemetry (spatial bounding box coordinates, dwell time, temporary track ID, confidence score), provides clean breadcrumb navigation back to the violation history log, and handles missing or transcoding video media gracefully.

---

## 2. Why This Phase Exists
In an AI surveillance system deployed in educational institutions, automated detections must never be treated as final determinations of guilt. Authorized human proctors must inspect unambiguous physical evidence before confirming a violation. Phase 07 provides:
- The exact visual media (keyframe and video clip) needed to audit the incident.
- Precise playback tools (frame-by-frame inspection) so proctors can examine rapid movements or ambiguous object interactions.
- A dynamic transcoding buffer state ensuring proctors have immediate access to high-res keyframes even while the backend video transcode pipeline completes.
- Privacy safeguards: internal filesystem paths are never exposed, and track IDs are treated strictly as temporary session tokens.

---

## 3. Prerequisites
- Completion of Phase 02 (Design System) and Phase 06 (Violation History).
- Evidence media delivery specifications from [Evidence & Alerting Specification (`EVIDENCE_ALERTING_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/EVIDENCE_ALERTING_SPEC.md) and [Backend API Specification (`BACKEND_API_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md) Section 4.2 & 5.

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** Bounding box coordinates and object class names embedded in incident JSON.
- **M2 Dependency (Tracking & Rule Engine):** Primary track ID and dwell time duration.
- **M4 Dependency (Backend & Integration):** 
  - `GET /api/v1/violations/{id}`
  - `GET /api/v1/evidence/keyframes/{filename}` (JPEG binary)
  - `GET /api/v1/evidence/clips/{filename}` (MP4 with HTTP 206 Partial Content byte ranges)
  - WebSocket event `CLIP_READY` notification.

---

## 5. Inputs
- Full violation detail payload from `GET /api/v1/violations/{id}`:
  ```json
  {
    "violation_id": "viol_b8c73d9e-5e32-4d2b-98cf-3c22b10934ef",
    "camera_id": "CAM_CORRIDOR_01",
    "rule_id": "RC_RESTRICTED_SERVER_01",
    "rule_type": "RESTRICTED_AREA",
    "severity": "HIGH",
    "review_status": "PENDING_REVIEW",
    "primary_track_id": 104,
    "confidence_score": 0.912,
    "trigger_pts_ms": 7000.0,
    "spatial_context": {
      "zone_id": "ZONE_SERVER_ROOM",
      "bounding_box": [0.38, 0.31, 0.44, 0.67]
    },
    "behavior_metadata": {
      "dwell_time_seconds": 2.5,
      "notes": "Entity remained in zone exceeding 2.0s."
    },
    "evidence": {
      "evidence_id": "evid_01",
      "keyframe_url": "/api/v1/evidence/keyframes/KEY_b8c73d9e.jpg",
      "clip_url": "/api/v1/evidence/clips/CLIP_b8c73d9e.mp4",
      "clip_status": "READY",
      "duration_seconds": 8.0
    },
    "audit_history": []
  }
  ```

---

## 6. Detailed Implementation Tasks

### 6.1 Header & Breadcrumb Navigation Construction
- Top header with prominent navigation link:
  - `"← Back to Potential Violations"` button routing back to `/incidents` while preserving previous filter/pagination state.
  - Page title displaying: *"Potential Rule Violation Inspection — Incident #{violation_id.slice(0, 8)}"*.
  - Prominent review status badge (`StatusBadge.tsx`) indicating current state (*"Requires Human Review"*, *"Confirmed Incident"*, *"False Alarm"*).

### 6.2 Dual-Media Evidence Viewer Construction
Create `src/components/evidence/EvidenceMediaViewer.tsx`:
- **Media Tabs:** Toggle between `[Keyframe Snapshot]` and `[Video Clip]`.
- **Keyframe Viewer Tab:**
  - Displays high-resolution annotated JPEG image fetched from `keyframe_url`.
  - Zoom & Pan controls: Buttons to zoom in ($1.5\times$, $2\times$), reset zoom, and full-screen view.
  - Overlay bounding box: Draws primary entity bounding box with track ID badge.
- **Video Clip Player Tab:**
  - Custom HTML5 `<video>` player component (`CustomVideoPlayer.tsx`).
  - Native video controls replaced with customized high-contrast control bar:
    - Play / Pause button (toggled via spacebar or click).
    - Scrubbing Seek Bar: Draggable timeline showing playback position and buffered ranges.
    - Timestamp Display: Current time vs. duration (e.g. `00:03.200 / 00:08.000`).
    - Frame-Stepping Buttons: $\pm 1$ frame buttons ($\pm 33\text{ms}$ at 30 FPS) for frame-accurate inspection.
    - Playback Speed Selector: $0.25\times$, $0.5\times$, $1.0\times$, $1.5\times$.
    - Fullscreen toggle button.
  - Video stream requests configured to support HTTP 206 Partial Content byte ranges.
- **Missing / Invalid Evidence Handling:**
  - If `keyframe_url` returns 404 or image fails to decode: displays fallback placeholder with message: *"Keyframe snapshot could not be loaded."*
  - If `clip_url` is missing or clip generation failed: displays warning card with message: *"Video clip unavailable for this incident."*

### 6.3 Transcoding Buffer Banner & WebSocket Re-render
Create `src/components/evidence/TranscodingBanner.tsx`:
- If `evidence.clip_status === 'PENDING'`:
  - Renders informational callout banner: *"Video clip is currently transcoding on the server... High-resolution keyframe is available for immediate inspection."*
  - Automatically listens for WebSocket `CLIP_READY` event matching current `violation_id`.
  - Upon receiving `CLIP_READY`, seamlessly unmounts banner, sets `clip_status = 'READY'`, and mounts the video player without requiring full page refresh.

### 6.4 Incident Telemetry Panel Construction
Create `src/components/evidence/TelemetryPanel.tsx`:
- Card container displaying complete incident diagnostics:
  - Incident ID (with copy button).
  - Rule Category (e.g., Restricted-Area Entry, Helmet Violation).
  - Camera Location and ID.
  - Exact Trigger Timestamp & Video Presentation Timestamp (PTS).
  - AI Detection Confidence Score (e.g., `91.2%`).
  - Primary Track ID (e.g., `Track #104` — explicitly labeled as temporary session identifier).
  - Dwell Time / Speed Metric (e.g., `2.5s in zone (Threshold: 2.0s)`).
  - Spatial Bounding Box coordinates normalized `[ymin, xmin, ymax, xmax]`.

### 6.5 Audit History Log Display
Create `src/components/evidence/AuditHistoryList.tsx`:
- Displays chronological list of previous review actions on this record:
  - Timestamp, reviewer name, action taken, previous status $\rightarrow$ new status, and review justification notes.
  - If no reviews have occurred yet, displays: *"Awaiting initial administrative review."*

---

## 7. Expected Technical Outputs
1. Completed `IncidentDetail.tsx` view accessible at `/incidents/:id`.
2. Functional breadcrumb link returning to `/incidents`.
3. Reusable `EvidenceMediaViewer`, `CustomVideoPlayer`, and `TelemetryPanel` components.
4. Functional frame-stepping buttons adjusting video playback by precise $\pm 33\text{ms}$ increments.
5. Resilient transcoding state management auto-updating upon WebSocket `CLIP_READY`.
6. Graceful fallbacks for missing media or broken evidence paths.

---

## 8. Frontend Files, Components, and Modules Created/Modified
- `frontend/src/pages/IncidentDetail.tsx`
- `frontend/src/components/evidence/EvidenceMediaViewer.tsx`
- `frontend/src/components/evidence/CustomVideoPlayer.tsx`
- `frontend/src/components/evidence/TranscodingBanner.tsx`
- `frontend/src/components/evidence/TelemetryPanel.tsx`
- `frontend/src/components/evidence/AuditHistoryList.tsx`
- `frontend/src/services/evidenceService.ts`
- `frontend/src/utils/mediaUtils.ts`

---

## 9. Data and API Requirements
- `GET /api/v1/violations/{id}`
- `GET /api/v1/evidence/keyframes/{filename}`
- `GET /api/v1/evidence/clips/{filename}`
- WebSocket `CLIP_READY` subscription

---

## 10. UI States and Visual Feedback
- **Loading State:** Split-screen skeleton placeholders (left media viewport skeleton, right telemetry card skeleton).
- **Video Ready State:** Interactive HTML5 video player with green ready badge.
- **Transcoding State:** Amber warning banner over video tab; keyframe view active by default.
- **Media Missing / Error State:** Dark slate graphic with alert caption (*"Evidence clip unavailable. Verify backend media storage directory."*).

---

## 11. Acceptance Criteria
- [ ] Navigating to `/incidents/{id}` loads telemetry and displays the keyframe image within 500ms.
- [ ] Clicking "← Back to Potential Violations" returns to `/incidents` preserving active filters.
- [ ] Video player scrubbing seek bar smoothly seeks through the MP4 video clip without crashing.
- [ ] Clicking the $+1$ Frame button advances the video precisely by $\approx 0.033$ seconds.
- [ ] When `clip_status === 'PENDING'`, the transcoding callout displays and switches to playable state when mock `CLIP_READY` event fires.
- [ ] If media URLs are invalid or return 404, the UI displays clear fallback placeholders rather than broken DOM elements.
- [ ] Internal filesystem paths (e.g. `/var/data/surveillance/...`) are never rendered in the UI; only public REST asset URLs are consumed.

---

## 12. Tests and Verification
- **Video Player Tests:** Test frame-stepping logic in `CustomVideoPlayer.test.tsx` verifying `video.currentTime` calculation.
- **Navigation Tests:** Test that clicking the back link transitions to `/incidents`.
- **Transcoding Banner Tests:** Verify that receiving `CLIP_READY` updates the component state.
- **Missing Media Tests:** Simulate broken media URL (404) and verify error fallback element renders.

---

## 13. Integration Points
- Upstream: Consumes violation ID from URL route param (`/incidents/:id`).
- Downstream: Houses the Phase 08 Human Review Action Bar at the bottom of the telemetry panel.

---

## 14. Parallel Work Possible with Other Members
- M3 tests video playback with sample MP4 files in `public/mock_evidence/clip_sample.mp4`.
- M4 configures FFmpeg clip clipping and FastAPI byte-range streaming in parallel.

---

## 15. What This Phase Unblocks
- Unblocks Phase 08 (Human Review Workflow) by providing the evidential workspace required for proctor decisions.

---

## 16. Potential Blockers and Failure Modes
- Browser CORS or range request rejection if backend fails to return `Accept-Ranges: bytes` or `206 Partial Content` (Mitigation: Phase 12 integration contract explicitly enforces byte-range support in M4).

---

## 17. Fallback Approach If Dependencies Are Unavailable
If video clips are unavailable, the workspace defaults cleanly to the static keyframe viewer with a caption: *"Static keyframe available; video clip pending generation."*

---

## 18. Documentation and Update Requirements
- Document custom video player controls and keyboard shortcuts (Space, Arrow keys) in `frontend/README.md`.
