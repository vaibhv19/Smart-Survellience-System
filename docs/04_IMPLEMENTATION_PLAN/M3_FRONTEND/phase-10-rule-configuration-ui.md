# Phase 10 — Rule Configuration UI

**Document ID:** `M3-PHASE-10`  
**Track:** M3 — Frontend / Dashboard Engineer  
**Estimated Duration:** Days 33–36 (Stage 6 Master Timeline)  
**Deliverables:** Rule configuration view (`/rules`), global and per-camera rule enable/disable toggles (Helmet, Phone, Movement), interactive HTML5 canvas zone editor for `RESTRICTED_AREA`, coordinate normalization engine (`[0.0, 1.0]`), rule parameter tuning form, and zone persistence API integration.

---

## 1. Phase Objective
Construct the rule configuration interface (`/rules`). This view empowers administrators to inspect and toggle active surveillance rules (`RESTRICTED_AREA`, `HELMET_VIOLATION`, `PHONE_USAGE`, `HIGH_SPEED_MOVEMENT`) and define virtual restricted polygon boundaries directly over frozen camera snapshots using an interactive HTML5 canvas drawing tool. Visual pixel clicks are automatically normalized to scale-invariant `[0.0, 1.0]` coordinates, paired with behavioral parameter thresholds (dwell time, cooldown interval, severity), and saved to the backend rule engine.

---

## 2. Why This Phase Exists
Surveillance environments differ across campus: a corridor may have a restricted server room entrance requiring a polygon boundary, while an open courtyard only checks helmet compliance or high-speed running. Hand-coding pixel coordinates in configuration files is error-prone. Phase 10 guarantees:
- An intuitive visual editor where administrators click directly on camera scenes to delineate restricted areas.
- Direct toggle switches allowing proctors to activate or deactivate individual rules per camera.
- Automatic mathematical coordinate normalization so camera resolution changes do not invalidate configured zones.
- Strict role protection: only authenticated `ADMIN` users can access and modify safety rule configurations.
- Clear computational boundaries: the frontend captures and dispatches configuration parameters; the backend rule engine is solely responsible for spatial analysis and rule execution.

---

## 3. Prerequisites
- Completion of Phase 02 (Design System) and Phase 03 (Authentication - Admin Role Guard).
- Zone configuration schemas from [Backend API Specification (`BACKEND_API_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md) Section 6.

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** Target class labels (`person`, `motorcycle`, etc.).
- **M2 Dependency (Tracking & Rule Engine):** Polygon geometry format (`vertices_normalized`) consumed by M2's `RestrictedZoneRule`.
- **M4 Dependency (Backend & Integration):** `GET /api/v1/rules`, `POST /api/v1/rules/zones`, and `GET /api/v1/cameras/{id}/snapshot`.

---

## 5. Inputs
- Camera reference snapshot endpoint: `GET /api/v1/cameras/{id}/snapshot`.
- Rule configuration payload for `POST /api/v1/rules/zones`:
  ```json
  {
    "rule_id": "RC_SERVER_ROOM_01",
    "camera_id": "CAM_CORRIDOR_01",
    "rule_type": "RESTRICTED_AREA",
    "target_class": "person",
    "geometry": {
      "type": "POLYGON",
      "vertices_normalized": [
        [0.30, 0.20],
        [0.55, 0.20],
        [0.55, 0.80],
        [0.30, 0.80]
      ]
    },
    "parameters": {
      "dwell_time_seconds": 2.0,
      "cooldown_seconds": 30.0,
      "severity": "HIGH"
    },
    "is_enabled": true
  }
  ```

---

## 6. Detailed Implementation Tasks

### 6.1 General Rule Toggles Section
Create `src/components/rules/GeneralRuleToggles.tsx`:
- Lists standard non-spatial campus rules:
  1. **Helmet Compliance Detection (`HELMET_VIOLATION`):** Target: Campus entrance gates; enabled toggle switch.
  2. **Mobile Phone Usage Rule (`PHONE_USAGE`):** Target: Examination halls and study zones; enabled toggle switch.
  3. **High-Speed Movement / Running Rule (`HIGH_SPEED_MOVEMENT`):** Target: Crowded corridors; enabled toggle switch, speed threshold slider.
- Toggling a rule switch sends an immediate update request to the backend with optimistic UI state update.

### 6.2 Camera Snapshot Fetching & Canvas Setup
Create `src/components/rules/ZoneCanvasEditor.tsx`:
- Camera Selector dropdown: Loads active cameras; selecting a camera fetches its frozen reference frame via `cameraService.getSnapshot(camera_id)`.
- Viewport setup: An HTML5 `<canvas>` element dynamically sized to match the aspect ratio of the underlying reference image.
- Image rendering: The JPEG reference frame is drawn onto the background canvas layer.

### 6.3 Interactive Drawing & Coordinate Normalization
- **Polygon Drawing Mode:**
  - Administrator clicks on the canvas to place sequential polygon vertices.
  - Live rubber-band line drawn from last placed vertex to current mouse position.
  - Clicking near the initial vertex (within 10px snap radius) closes and finalizes the polygon.
  - Vertices can be clicked and dragged to fine-tune boundary positions.
- **Mathematical Coordinate Normalization:**
  - When the administrator clicks at pixel position $(X_{\text{px}}, Y_{\text{px}})$ on a canvas of width $W_{\text{canvas}}$ and height $H_{\text{canvas}}$:
    $$x_{\text{norm}} = \frac{X_{\text{px}}}{W_{\text{canvas}}}, \quad y_{\text{norm}} = \frac{Y_{\text{px}}}{H_{\text{canvas}}}$$
  - Clamped strictly within $[0.0, 1.0]$ rounded to 4 decimal places.
- Canvas Controls toolbar: "Clear Polygon", "Undo Vertex", "Snap to Grid", "Preview Shading".

### 6.4 Rule Parameter Configuration Form
Create `src/components/rules/RuleParamForm.tsx`:
- **Rule ID:** Text input (e.g. `RC_SERVER_ROOM_01`).
- **Rule Category:** Dropdown (`RESTRICTED_AREA`).
- **Target Class:** Select (`person`, `vehicle`).
- **Dwell Time Threshold Slider:** Range 0.5s to 10.0s (default: 2.0s) with live numerical value badge.
- **Cooldown Interval Slider:** Range 5s to 120s (default: 30s).
- **Severity Selector:** Radio toggle (`LOW`, `MEDIUM`, `HIGH`).
- **Enabled Switch:** Toggle switch activating or deactivating rule.
- "Save Rule Configuration" button with inline loading spinner.

### 6.5 Existing Rules List Table
Create `src/components/rules/ConfiguredRulesTable.tsx`:
- Displays all currently saved rules across campus cameras fetched from `GET /api/v1/rules`.
- Displays Camera ID, Rule Name, Geometry Type (`POLYGON` / `TRIPWIRE`), Vertex Count, Dwell Time, Status (`ENABLED` / `DISABLED`).
- "Edit" button loads the rule's vertices onto the canvas editor; "Delete" button removes the rule with confirmation dialog.

---

## 7. Expected Technical Outputs
1. Completed `RuleConfig.tsx` view accessible at `/rules`.
2. General rule toggle cards for non-spatial rules (Helmet, Phone, High-Speed).
3. Interactive `ZoneCanvasEditor` supporting point-and-click polygon drawing and vertex dragging.
4. Coordinate normalization utility converting pixel clicks into scale-invariant `[0.0, 1.0]` points.
5. Working `POST /api/v1/rules/zones` dispatch with success toast notification.

---

## 8. Frontend Files, Components, and Modules Created/Modified
- `frontend/src/pages/RuleConfig.tsx`
- `frontend/src/components/rules/GeneralRuleToggles.tsx`
- `frontend/src/components/rules/ZoneCanvasEditor.tsx`
- `frontend/src/components/rules/RuleParamForm.tsx`
- `frontend/src/components/rules/ConfiguredRulesTable.tsx`
- `frontend/src/services/ruleService.ts`
- `frontend/src/utils/coordinateMath.ts`

---

## 9. Data and API Requirements
- `GET /api/v1/rules`
- `POST /api/v1/rules/zones`
- `GET /api/v1/cameras`
- `GET /api/v1/cameras/{id}/snapshot`

---

## 10. UI States and Visual Feedback
- **Awaiting Snapshot:** Shimmering canvas placeholder while reference frame loads.
- **Drawing Active:** Crosshair cursor; vertices rendered as bright blue circles with connecting lines.
- **Polygon Closed:** Translucent red fill with solid outline indicating active restricted boundary.
- **Saving State:** Submit button displays spinner; canvas inputs disabled.
- **Save Success:** Green toast: *"Restricted zone configuration successfully deployed to rule engine."*

---

## 11. Acceptance Criteria
- [ ] Only users with `ADMIN` role can navigate to `/rules` (enforced by Phase 03 `ProtectedRoute`).
- [ ] Toggling a general rule switch (e.g. Helmet Detection) updates state and sends update request.
- [ ] Selecting a camera successfully renders its reference snapshot on the canvas.
- [ ] Clicking on 4 distinct points and closing the polygon draws a closed polygon with translucent fill.
- [ ] Vertex coordinates dispatched in `POST /api/v1/rules/zones` are strictly normalized between $0.0$ and $1.0$.
- [ ] Clicking "Clear Polygon" removes all vertices and resets the canvas.
- [ ] Form submission validates that at least 3 vertices exist before allowing a polygon zone to be saved.

---

## 12. Tests and Verification
- **Coordinate Math Tests:** Unit test in `src/utils/__tests__/coordinateMath.test.ts` verifying that clicking at $(480, 270)$ on a $960 \times 540$ canvas produces normalized coordinates `[0.5, 0.5]`.
- **Form Validation Tests:** Verify submit button is disabled when polygon is open or has fewer than 3 vertices.
- **Canvas Interaction Tests:** Test mouse down, move, and up events for vertex dragging.
- **Toggle Tests:** Test rule toggle switch dispatches update call.

---

## 13. Integration Points
- Upstream: Consumes snapshots from `cameraService.ts`.
- Downstream: Dispatches zone geometries directly consumed by M2's `RestrictedZoneRule` via M4's API.

---

## 14. Parallel Work Possible with Other Members
- M3 tests canvas drawing using local sample snapshot (`public/mock_evidence/keyframe_sample.jpg`).
- M2 and M4 test polygon point-in-polygon matching in parallel.

---

## 15. What This Phase Unblocks
- Delivers the administrative rule management interface required for Milestone 2 zone boundary customization.

---

## 16. Potential Blockers and Failure Modes
- High-DPI (Retina) display canvas blurriness (Mitigation: Scale canvas backing store by `window.devicePixelRatio`).

---

## 17. Fallback Approach If Dependencies Are Unavailable
If camera snapshot endpoint is unavailable, `ZoneCanvasEditor` renders a synthetic test corridor grid allowing complete visual drawing verification.

---

## 18. Documentation and Update Requirements
- Document canvas drawing shortcuts and normalization algorithms in `frontend/README.md`.
