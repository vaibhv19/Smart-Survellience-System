# Phase 11 — Camera Management UI

**Document ID:** `M3-PHASE-11`  
**Track:** M3 — Frontend / Dashboard Engineer  
**Estimated Duration:** Days 37–40 (Stage 7 Master Timeline)  
**Deliverables:** Camera management view (`/cameras`), camera inventory card/table, stream configuration diagnostics, reference snapshot preview, operational status indicators, and security credentials masking.

---

## 1. Phase Objective
Construct the camera management interface (`/cameras`). This view provides security administrators with a consolidated operational overview of all registered campus surveillance cameras. Administrators can inspect active camera locations, monitor streaming telemetry (resolution, native frame rate, active/inactive state, stream source type), inspect instant reference snapshots, and verify camera operational health without exposing sensitive network passwords.

---

## 2. Why This Phase Exists
A surveillance system relies on continuous video ingestion. If a physical camera loses power, suffers network disruption, or is misconfigured, operators must identify the affected hardware immediately. Phase 11 provides:
- A clear hardware inventory mapping camera IDs to physical campus locations (e.g. "Academic Block A - Floor 2").
- Visual confirmation via live snapshots verifying that camera lenses are unobstructed and oriented correctly.
- Privacy & security safeguards: camera network credentials (RTSP authentication strings) are never exposed in plaintext in client-side code or UI markup.

---

## 3. Prerequisites
- Completion of Phase 02 (Design System & AppShell) and Phase 03 (Authentication).
- Camera endpoints and data schemas from [Backend API Specification (`BACKEND_API_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md) Section 3.

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** None directly.
- **M2 Dependency (Tracking & Rule Engine):** None directly.
- **M4 Dependency (Backend & Integration):** `GET /api/v1/cameras` and `GET /api/v1/cameras/{id}/snapshot`.

---

## 5. Inputs
- Camera list response from `GET /api/v1/cameras`:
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
    },
    {
      "camera_id": "CAM_GATE_01",
      "display_name": "Main Campus Gate Entrance",
      "source_type": "RECORDED_FILE",
      "source_uri": "data/videos/gate_test_01.mp4",
      "native_fps": 25.0,
      "resolution": {"width": 1920, "height": 1080},
      "is_active": true
    }
  ]
  ```

---

## 6. Detailed Implementation Tasks

### 6.1 Camera Inventory Card Component Construction
Create `src/components/cameras/CameraInventoryCard.tsx`:
- **Snapshot Thumbnail Viewport:**
  - Embeds reference snapshot fetched from `GET /api/v1/cameras/{id}/snapshot` with cache-busting timestamp query (`?t=...`).
  - Overlay status pill: Green ("OPERATIONAL") or Red ("OFFLINE / UNREACHABLE").
- **Camera Identity & Location:**
  - Prominent display name (e.g. *"Academic Block A - Floor 2"*).
  - System Camera ID badge (`CAM_CORRIDOR_01`).
- **Telemetry HUD:**
  - Source Type Badge: `RECORDED_FILE` (prototype test file) or `RTSP_STREAM` (live hardware).
  - Stream Resolution: `1920 x 1080` (Full HD).
  - Frame Rate: `30.0 FPS`.
- **Security & Privacy Protection:**
  - The internal `source_uri` is sanitized or masked (e.g. displays `rtsp://camera-corridor-01/***` rather than full credentials) to prevent credential leakage during demonstrations.
- **Action Buttons:**
  - "View Live Feed $\rightarrow$" button navigating directly to `/live?camera_id=CAM_CORRIDOR_01`.
  - "Configure Zones $\rightarrow$" button navigating directly to `/rules?camera_id=CAM_CORRIDOR_01`.

### 6.2 Camera Grid / List Toggle View
Create `src/pages/Cameras.tsx`:
- Top toolbar:
  - Total registered cameras counter (e.g. "3 Cameras Configured — All Systems Operational").
  - Search filter input (filters cameras by name or ID).
  - View layout toggle (Card Grid vs. Compact Data Table).
  - "Refresh Status" button.
- Clean responsive grid layout displaying camera inventory cards.

### 6.3 Camera Diagnostic Modal
Create `src/components/cameras/CameraDetailModal.tsx`:
- Opens upon clicking an inventory card.
- Displays enlarged snapshot preview.
- Shows historical uptime, last frame decoded timestamp, active rule count on this camera, and network latency status.

---

## 7. Expected Technical Outputs
1. Completed `Cameras.tsx` view accessible at `/cameras`.
2. Reusable `CameraInventoryCard` and `CameraDetailModal` components.
3. Secure stream sanitization preventing exposure of raw network passwords.
4. Seamless navigation links connecting camera inventory to `/live` feeds and `/rules` zone configuration.

---

## 8. Frontend Files, Components, and Modules Created/Modified
- `frontend/src/pages/Cameras.tsx`
- `frontend/src/components/cameras/CameraInventoryCard.tsx`
- `frontend/src/components/cameras/CameraDetailModal.tsx`
- `frontend/src/services/cameraService.ts`
- `frontend/src/utils/securityMasking.ts`

---

## 9. Data and API Requirements
- `GET /api/v1/cameras`
- `GET /api/v1/cameras/{id}/snapshot`

---

## 10. UI States and Visual Feedback
- **Loading State:** Shimmering camera card skeletons with placeholder image boxes.
- **All Operational State:** Green header banner: *"All 3 campus cameras are active and streaming."*
- **Offline Camera State:** Red border on affected camera card with alert pill: *"Stream Inactive — Last frame received 5m ago"*.
- **Empty Inventory State:** Graphic with message: *"No cameras currently registered in the surveillance system."*

---

## 11. Acceptance Criteria
- [ ] Navigating to `/cameras` displays all registered campus cameras.
- [ ] Each camera card shows accurate display name, resolution, FPS, and operational status pill.
- [ ] Clicking "View Live Feed" navigates to `/live` with that camera focused.
- [ ] Clicking "Configure Zones" navigates to `/rules` with that camera pre-selected on the canvas.
- [ ] Raw passwords or credentials inside `source_uri` are never displayed in the DOM.

---

## 12. Tests and Verification
- **Sanitization Tests:** Unit test in `src/utils/__tests__/securityMasking.test.ts` verifying that `rtsp://admin:pass123@192.168.1.100/stream` is sanitized to `rtsp://192.168.1.100/stream`.
- **Card Render Tests:** Test that active cameras render green badge and inactive cameras render red badge.

---

## 13. Integration Points
- Upstream: Consumes camera list from `cameraService.ts`.
- Downstream: Bridges into Phase 05 (`/live`) and Phase 10 (`/rules`).

---

## 14. Parallel Work Possible with Other Members
- M3 develops camera inventory cards using mock fixtures in `mockApi.ts`.
- M4 registers video sources and snapshot generation in parallel.

---

## 15. What This Phase Unblocks
- Provides hardware visibility for system evaluators and administrators.

---

## 16. Potential Blockers and Failure Modes
- Slow snapshot generation if backend decodes frames on the main thread (Mitigation: M4 caches snapshots or returns latest decoded video frame).

---

## 17. Fallback Approach If Dependencies Are Unavailable
If M4 `/cameras` endpoint is unavailable, `cameraService.ts` uses static fixtures returning 3 predefined campus cameras (`CAM_CORRIDOR_01`, `CAM_GATE_01`, `CAM_EXAM_01`).

---

## 18. Documentation and Update Requirements
- Document camera status fields and URI masking behavior in `frontend/README.md`.
