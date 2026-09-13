# AI Tracking & Rule Engine Specification

**Project:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions
**Owner:** Module 2 (Tracking / Behavior / Rule Engine Engineer)
**Parent:** [module-interface-contract.md](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md)

---

## 1. Overview

This document defines the algorithms and state machines that turn single-frame YOLO detections into continuous entity tracks, evaluate spatial associations across object classes, and process stateful campus safety rules over time.

### Zero Single-Frame Violations
> [!IMPORTANT]
> A single-frame detection must **never** directly trigger a violation alert. Detector jitter, transient occlusions, and brief coincidental overlaps are filtered out through spatial containment, multi-frame persistence windows, and association state machines.

---

## 2. Processing Stages

```mermaid
flowchart TD
    DETS["Detections (M1)<br/>(person, helmet, motorcycle, vehicle, smoking_cue)"] --> TRK["Multi-Object Tracker (ByteTrack)<br/>Kalman Filter Motion Predictor"]
    TRK --> THIST["Track History Buffer<br/>Rolling Centroid & Velocity Queue"]
    TRK --> ASSOC["Object Association Engine<br/>IoU & Spatial Proximity Matrix"]
    ASSOC --> SPATIAL["Spatial Analysis Module<br/>Point-in-Polygon & Dwell Logic"]
    SPATIAL --> TEMP["Temporal Analysis Module<br/>Dwell-Time & Persistence Windows"]
    TEMP --> RULES["Configurable Rule Engine<br/>Authoritative Core Rule Evaluators"]
    RULES --> EVT["Potential Violation Event Generator<br/>(Dispatches to M4 Backend)"]
```

### 2.1 Detection Filtering
- Consumes normalized bounding boxes `[x1, y1, x2, y2]` from M1.
- Filters out detections below class-specific confidence thresholds ($C_{\text{thresh}}$) from rule configs.

### 2.2 Multi-Object Tracking (ByteTrack)
Two-stage association strategy:
1. **High-confidence** ($C \ge 0.5$): Matched to existing tracks using Kalman-predicted boxes + Hungarian algorithm via IoU distance.
2. **Low-confidence** ($0.2 \le C < 0.5$): Matched against unmatched existing tracks to recover partially occluded individuals.

Track lifecycle: `NEW` → `TRACKED` → `LOST` (buffered up to $K_{\text{max\_lost}} = 30$ frames) → `REMOVED`.

### 2.3 Track History Buffer
- Rolling queue (`deque`, default $K = 90$ frames ≈ 3.0s at 30 FPS) per active track ID.
- Stores centroid tuples: `(x_norm, y_norm, pts_timestamp_ms)`.
- Calculates smoothed velocity using a 15-frame moving-average filter.

### 2.4 Object Association & Assignment
Links secondary objects/cues to primary actors:

- **Person ↔ Smoking Cue:**
  - Checks if `smoking_cue` centroid falls within the upper 60% of a `person` bounding box across consecutive frames.
  - Disambiguates adjacent people by assigning to the person with highest IoU/proximity.

- **Rider ↔ Motorcycle ↔ Helmet:**
  - Person-motorcycle overlap: IoU ≥ 0.35 across ≥10 frames.
  - If multiple persons overlap, the one whose bottom centroid is closest to the motorcycle saddle becomes the primary rider.
  - Rider's head region (top 25% of person box) checked for associated `helmet` detection.

- **Vehicle ↔ Parking Zone:**
  - Correlates `vehicle`/`motorcycle` tracks with restricted-parking polygons and computes stationary displacement rate.

### 2.5 Spatial Analysis Engine
- **Point-in-Polygon:** Tests if a track's base coordinate $[(x1+x2)/2, y2]$ (feet/ground contact) is inside an $N$-point polygon using ray-casting / OpenCV `pointPolygonTest`.
- **Vehicle Containment:** Evaluates vehicle box overlap and center containment against parking polygons.

### 2.6 Temporal Analysis Engine
Uses deterministic Video Presentation Timestamps (PTS) instead of wall-clock time:
$$\Delta t = \text{pts\_timestamp\_ms}_{\text{current}} - \text{pts\_timestamp\_ms}_{\text{entry}}$$

**Sliding-Window $M$-of-$N$ Filter:** A condition must be satisfied in at least $M$ frames out of the last $N$ contiguous frames before advancing the state machine.

### 2.7 Rule Engine State Machine & Deduplication

```
[ OUTSIDE / NORMAL ]
         │
         ▼ (Condition detected)
[ ACCUMULATING_PERSISTENCE ] ──(Condition lost)──▶ [ RESET TO NORMAL ]
         │
         ▼ (Threshold reached: e.g., dwell > threshold)
[ POTENTIAL_VIOLATION_TRIGGERED ] ──▶ Emits Event to M4
         │
         ▼
[ IN_COOLDOWN_SUPPRESSED ] ──(Entity exits zone / rule condition ceases)──▶ [ OUTSIDE / NORMAL ]
```

---

## 3. Core Violation Rules

> [!NOTE]
> All threshold values below are **baseline defaults**. Every rule reads its runtime thresholds from `RuleConfiguration.parameters` JSON in the database, so campus security can adjust sensitivities per camera.

### Rule 1: Smoking (`SMOKING`) — HIGH Severity

- **Purpose:** Detect prohibited smoking in non-smoking campus areas (corridors, restrooms, outdoor pavilions).
- **Inputs:** `person` tracks, `smoking_cue` / `cigarette` detections, optional zone polygon.
- **Logic:**
  1. Detect `person` tracks and smoking visual cues.
  2. Associate smoking cues with the upper-body region (upper 60% of person box).
  3. Apply temporal persistence: association must last $T_{\text{dwell}} \ge 3.0\text{s}$ (e.g., 60 of 90 frames).
  4. If threshold is met → emit `PotentialViolationEvent` with `rule_type="SMOKING"`, `severity="HIGH"`.
- **Confidence:** `person` ≥ 0.50, `smoking_cue` ≥ 0.35.
- **Cooldown:** 45 seconds per `track_id`.
- **False-Positive Handling:** Eating, drinking, hand gestures, and transient smoke-like artifacts are rejected by the ≥3.0s multi-frame requirement. Single frames never fire.
- **Evidence:** Keyframe with person box + smoking cue overlay, plus 8s MP4 clip.

---

### Rule 2: Helmet Violation (`HELMET_VIOLATION`) — HIGH Severity

- **Purpose:** Identify motorcycle riders without a protective helmet on campus.
- **Inputs:** `person` tracks, `motorcycle` tracks, `helmet` detections.
- **Logic:**
  1. Associate `person` with `motorcycle` via bounding box overlap ($\text{IoU} \ge 0.35$) across ≥10 frames.
  2. Define rider's Head Region of Interest (HROI) — top 25% of person box:
     $$\text{HROI} = [x_1, y_1, x_2, y_1 + 0.25(y_2 - y_1)]$$
  3. Search for `helmet` detection intersecting HROI ($\text{IoU} \ge 0.30$).
  4. If rider is tracked on motorcycle for ≥1.0s (≥30 frames) with **zero helmet** in ≥80% of frames → trigger violation.
- **Confidence:** `person` ≥ 0.50, `motorcycle` ≥ 0.50, `helmet` ≥ 0.40.
- **Cooldown:** 30 seconds per rider track ID.
- **False-Positive Handling:** Turbans, hoodies, or bulky hair causing classifier uncertainty are filtered by multi-frame verification.
- **Evidence:** Keyframe highlighting unhelmeted rider + vehicular context, plus 8s MP4 clip.

---

### Rule 3: Restricted-Area Entry (`RESTRICTED_AREA`) — MEDIUM Severity

- **Purpose:** Detect unauthorized sustained presence in restricted areas (server rooms, closed labs, electrical substations).
- **Inputs:** `person` tracks, configured $N$-point polygon.
- **Logic:**
  1. Compute base centroid: $P_{\text{base}} = \left(\frac{x_1 + x_2}{2}, y_2\right)$.
  2. Test Point-in-Polygon against configured zone.
  3. If inside → increment dwell counter using video PTS.
  4. If $T_{\text{dwell}} \ge T_{\text{threshold}}$ (default: 2.0s) → trigger violation.
- **Confidence:** ≥ 0.50.
- **Cooldown:** 30 seconds per `track_id`.
- **False-Positive Handling:** Uses feet/base centroid (not box center) so a person walking past a glass door doesn't trigger the zone.
- **Evidence:** Keyframe with zone polygon overlay + person track trail, plus 8s MP4 clip.

---

### Rule 4: No-Parking (`NO_PARKING`) — LOW/MEDIUM Severity

- **Purpose:** Detect unauthorized stationary vehicles in restricted zones (fire lanes, entrance driveways, no-parking bays).
- **Inputs:** `vehicle` tracks, `motorcycle` tracks, restricted parking polygon.
- **Logic:**
  1. Test spatial containment of track centroid/base within parking polygon.
  2. If contained → compute continuous displacement:
     $$\Delta \text{pos} = \sqrt{(x_t - x_{t-\Delta t})^2 + (y_t - y_{t-\Delta t})^2}$$
  3. If stationary ($\Delta \text{pos} \le \text{threshold}_{\text{stationary}}$) for $T_{\text{dwell}} \ge 5.0\text{s}$ → trigger violation.
- **Confidence:** `vehicle` ≥ 0.50, `motorcycle` ≥ 0.50.
- **Cooldown:** 60 seconds per vehicle track ID.
- **False-Positive Handling:** Moving vehicles passing through are excluded by the stationary filter. Brief drop-offs under 5s don't trigger.
- **Evidence:** Keyframe with parking polygon overlay + vehicle box, plus 8s MP4 clip.

---

## 4. Extension Rules (Post-Core)

The rule engine is modular and supports optional plug-ins:
- **Line Crossing (`LINE_CROSSING`):** Trajectory intersection with directional 2D virtual tripwires.
- **High-Speed Movement (`HIGH_SPEED_MOVEMENT`):** Smoothed centroid displacement rate for detecting running.
- **Mobile-Phone Usage (`PHONE_USAGE` — Optional):** Handheld phone association in exam hall quiet zones.
- **Crowd Gathering (`CROWD_DENSITY` — Optional):** Headcount threshold in exit foyers.

---

## 5. Rule Engine Configuration Schema

Rules are dynamically configured via JSON from the database:

```json
{
  "rule_id": "RC_PARKING_FIRE_LANE_01",
  "camera_id": "CAM_DRIVEWAY_01",
  "rule_type": "NO_PARKING",
  "is_enabled": true,
  "geometry": {
    "geometry_type": "POLYGON",
    "vertices_normalized": [[0.1, 0.4], [0.4, 0.4], [0.4, 0.8], [0.1, 0.8]]
  },
  "parameters": {
    "dwell_time_seconds": 5.0,
    "cooldown_seconds": 60.0,
    "severity": "LOW"
  }
}
```

---

## 6. Configurable Parameters

1. **Smoking Temporal Dwell:** Default 3.0s, configurable 2.0s–5.0s per camera.
2. **No-Parking Dwell:** Default 5.0s for video demo, configurable up to minutes for operational use.
3. **Restricted Zone Dwell:** Default 2.0s for restricted rooms.
