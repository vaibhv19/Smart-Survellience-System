# Phase 05 — Live Monitoring

**Document ID:** `M3-PHASE-05`  
**Track:** M3 — Frontend / Dashboard Engineer  
**Estimated Duration:** Days 14–17 (Stage 3 & 4 Master Timeline)  
**Deliverables:** Live camera surveillance interface (`/live`), multi-camera grid layout (1x1, 2x2, 3x3), camera stream/snapshot viewer, interactive detection overlay toggles (bounding boxes, polygon zones, tripwires), and stream health telemetry.

---

## 1. Phase Objective
Construct the real-time visual monitoring interface (`/live`) allowing proctors to observe registered campus cameras. The interface supports flexible grid configurations, camera switching, live snapshot/stream display, operational health telemetry (FPS, resolution, online status), and client-side overlay toggles that superimpose detection bounding boxes, configured polygon zones, and tripwires directly over the video frames.

---

## 2. Why This Phase Exists
Physical surveillance control rooms require operators to view multiple camera feeds simultaneously while maintaining situational awareness of where virtual restricted boundaries are active. Phase 05 provides:
- A responsive multi-camera layout adapted for standard control room monitors ($1920 	imes 1080$ and $1366 	imes 768$).
- Client-side overlay controls so operators can verify that AI detection models and zone geometries align with physical corridors.
- Clear technical separation: the frontend renders stream URLs and overlays provided by M4/backend, without performing any client-side video decoding or AI inference.

---

## 3. Prerequisites
- Completion of Phase 02 (AppShell & Layout).
- Camera management endpoints and data structures from `BACKEND_API_SPEC.md` Section 3.

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** Bounding box coordinate schemas (`[ymin, xmin, ymax, xmax]` normalized).
- **M2 Dependency (Tracking & Rule Engine):** Virtual zone polygon vertex coordinates from rule engine.
- **M4 Dependency (Backend & Integration):** `GET /api/v1/cameras`, `GET /api/v1/cameras/{id}/snapshot`, and RTSP/HLS stream URL or MJPEG snapshot feed.

---

## 5. Inputs
- Camera list payload from `GET /api/v1/cameras`:
  ```json
  [
    {
      "camera_id": "CAM_CORRIDOR_01",
      "display_name": "Academic Block A - Floor 2",
      "source_type": "RECORDED_FILE",
      "source_uri": "data/videos/corridor_test_01.mp4",
      "native_fps": 30.0,
      "resolution": {"width": 1920, "height": 1080},
      "is_active": true
    }
  ]
  ```
- Reference snapshot endpoint: `GET /api/v1/cameras/{id}/snapshot`.
- Configured zone geometries from `GET /api/v1/rules`.

---

## 6. Detailed Implementation Tasks

### 6.1 Multi-Camera Grid Architecture
Create `src/components/live/CameraGrid.tsx`:
- Grid selector control: Toggle between Single Feed (1x1), Quad View (2x2), and Multi View (3x3).
- Responsive CSS Grid container adapting to available screen dimensions without clipping or aspect-ratio distortion.
- Drag-or-click camera assignment allowing operators to place specific camera feeds into selected grid tiles.

### 6.2 Camera Feed Card Component
Create `src/components/live/CameraCard.tsx`:
- **Video / Snapshot Viewport:**
  - Prototype mode: Serves high-frequency JPEG snapshots from `GET /api/v1/cameras/{id}/snapshot` or looping prototype HTML5 video.
  - Production mode: Embeds HLS/MJPEG video stream URL provided by M4 backend.
  - Maintains strict $16:9$ aspect ratio container with dark background.
- **Camera Header Telemetry Bar:**
  - Status indicator: Green dot ("ONLINE") or Red dot ("Stream Offline").
  - Camera display name and physical location label.
  - Source type badge: `"RECORDED_PROTOTYPE"` or `"LIVE_STREAM"`.
  - Stream diagnostics: FPS counter (e.g., "29.8 FPS") and native resolution ("1920x1080").
- **Overlay Canvas Layer:**
  - Positioned absolute HTML5 `<canvas>` positioned exactly over video viewport.
  - Draws normalized coordinates scaled to container width/height:
    - Bounding Boxes: Green boxes for detected persons with track ID and confidence badge.
    - Polygon Zones: Semi-transparent red shaded area with bright border representing restricted zones.
    - Tripwires: Bright yellow line indicating crossing boundary.

### 6.3 Overlay Toggle Controls
Create `src/components/live/OverlayControls.tsx`:
- Floating or header toolbar containing toggle checkboxes:
  - `[x] Show Detection Bounding Boxes`
  - `[x] Show Restricted Polygon Zones`
  - `[x] Show Virtual Tripwires`
  - `[x] Show Telemetry Overlay (FPS / Track IDs)`
- Changes apply instantly across all active camera tiles via React Context or local state.

### 6.4 Stream Failure & Reconnection Handling
Create `src/components/live/StreamFallback.tsx`:
- Automatically triggers when image loading errors or video stalls for $>5$ seconds.
- Displays stylized warning overlay: *"Camera Stream Unavailable. Attempting auto-reconnect..."*
- Implements exponential backoff retry counter with manual "Reconnect Now" button.

### 6.5 Fullscreen & Single Camera Focus View
- Double-clicking any camera card expands it into full-viewport inspection mode.
- Pressing `Escape` or clicking "Exit Focus" returns to the multi-camera grid layout.

---

## 7. Expected Technical Outputs
1. Completed `LiveMonitoring.tsx` view accessible at `/live`.
2. Interactive `CameraGrid` supporting 1x1, 2x2, and 3x3 layouts.
3. Canvas overlay rendering normalized polygon zones and bounding boxes accurately over video viewports.
4. Stream reconnection and offline fallback UI.

---

## 8. Frontend Files, Components, and Modules Created/Modified
- `frontend/src/pages/LiveMonitoring.tsx`
- `frontend/src/components/live/CameraGrid.tsx`
- `frontend/src/components/live/CameraCard.tsx`
- `frontend/src/components/live/OverlayCanvas.tsx`
- `frontend/src/components/live/OverlayControls.tsx`
- `frontend/src/components/live/StreamFallback.tsx`
- `frontend/src/services/cameraService.ts`
- `frontend/src/utils/canvasDrawing.ts`

---

## 9. Data and API Requirements
- `GET /api/v1/cameras`
- `GET /api/v1/cameras/{id}/snapshot`
- `GET /api/v1/rules` (to fetch zone geometries for overlay rendering)

---

## 10. UI States and Visual Feedback
- **Active Streaming:** Fluid video or snapshot update with green status badge and telemetry HUD.
- **Buffering / Loading:** Centered spinner over dimmed camera frame.
- **Camera Inactive / Offline:** Dark slate card with slashed camera icon and error caption (*"Camera offline. Check power and network connection."*).
- **Fullscreen Focus Mode:** Dimmed backdrop with maximized single feed and floating control bar.

---

## 11. Acceptance Criteria
- [ ] Navigating to `/live` fetches and renders all registered cameras in grid format.
- [ ] Grid layout switches smoothly between 1x1, 2x2, and 3x3 without page reload.
- [ ] Toggling "Show Restricted Polygon Zones" instantly renders or clears polygon geometries on the canvas overlay.
- [ ] Double-clicking a camera tile expands the feed to full viewport and `Escape` key closes it.
- [ ] If a camera snapshot URL returns 404/500, the tile gracefully displays the offline fallback without breaking other feeds.

---

## 12. Tests and Verification
- **Canvas Rendering Tests:** Unit test coordinate scaling utility in `src/utils/__tests__/canvasDrawing.test.ts` verifying that normalized coordinates `[0.5, 0.5]` accurately map to pixel coordinates $(960, 540)$ on a $1920 	imes 1080$ viewport.
- **Grid Layout Tests:** Verify correct CSS grid class application when switching layout state.
- **Stream Fallback Tests:** Simulate image `onError` event and verify that fallback card is displayed.

---

## 13. Integration Points
- Upstream: Uses camera list from `cameraService.ts` and zone geometry from `ruleService.ts`.
- Downstream: Unblocks live verification during M1/M2/M4 pipeline testing.

---

## 14. Parallel Work Possible with Other Members
- M3 develops grid and canvas overlay using static test snapshots and mock zone coordinates.
- M4 configures video stream pipelines in parallel.

---

## 15. What This Phase Unblocks
- Enables visual validation of live feeds and polygon zone alignments for Milestone 1 and Milestone 2 demonstrations.

---

## 16. Potential Blockers and Failure Modes
- High CPU utilization if drawing complex canvas animations at 60 FPS across 9 cameras (Mitigation: Throttle canvas overlay redraws to match stream frame rate $\le 15	ext{ FPS}$).

---

## 17. Fallback Approach If Dependencies Are Unavailable
If live RTSP streaming is not ready from M4, the UI loads static sample snapshots (`public/mock_evidence/keyframe_sample.jpg`) or a looping MP4 video file, clearly labeling the feed as *"Prototype Video Mode"*.

---

## 18. Documentation and Update Requirements
- Document canvas coordinate scaling logic and overlay toggle controls in `frontend/README.md`.
