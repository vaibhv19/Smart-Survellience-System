# AI Tracking & Rule Engine Specification

**Project Title:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Document ID:** `AI_TRACKING_RULES_SPEC.md`  
**Status:** Authoritative Technical Specification  
**Version:** 1.0.0  
**Primary Subsystem Owner:** Module 2 (Tracking / Behavior / Rule Engine Engineer)  
**Parent Context References:** [Project Context (`PROJECT_CONTEXT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/PROJECT_CONTEXT.md), [Product Requirements Document (`PRD.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/01_PROJECT_PLANNING/PRD.md), [System Architecture Specification (`SYSTEM_ARCHITECTURE.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/01_PROJECT_PLANNING/SYSTEM_ARCHITECTURE.md), [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md)  

---

## 1. Overview & Architectural Principles

This document defines the mathematical, algorithmic, and state-machine behavior of the computer vision reasoning layer. The subsystem transforms discrete, single-frame YOLO detections into continuous entity tracks, evaluates multi-class spatial associations, and processes stateful campus safety rules over time.

### Core Algorithmic Tenet: Zero Single-Frame Violations
> [!IMPORTANT]
> A single-frame detection must **never** directly trigger a potential violation alert. Detector jitter, transient occlusions, and brief coincidental overlaps are filtered out via spatial containment, multi-frame persistence windows, and association state machines.

---

## 2. Core Processing Stages

```mermaid
flowchart TD
    DETS["Detections (M1)<br/>(person, phone, helmet, motorcycle)"] --> TRK["Multi-Object Tracker (ByteTrack)<br/>Kalman Filter Motion Predictor"]
    TRK --> THIST["Track History Buffer<br/>Rolling Centroid & Velocity Queue"]
    THIST --> ASSOC["Object Association Engine<br/>IoU & Spatial Proximity Matrix"]
    ASSOC --> SPATIAL["Spatial Analysis Module<br/>Point-in-Polygon & Line Crossing"]
    SPATIAL --> TEMP["Temporal Analysis Module<br/>Dwell-Time & Sliding Window Filters"]
    TEMP --> RULES["Configurable Rule Engine<br/>Stateful Campus Violation Evaluators"]
    RULES --> EVT["Potential Violation Event Generator<br/>(Dispatches to M4 Backend)"]
```

### 2.1 YOLO Detection Filtering
- Consumes normalized bounding boxes `[x1, y1, x2, y2]` from M1.
- Filters out detections below class-specific confidence thresholds ($C_{\text{thresh}}$) defined in rule configurations.

### 2.2 Multi-Object Tracking (ByteTrack / BoT-SORT)
- Maintains identity continuity using a two-stage association strategy:
  1. High-confidence detections ($C \ge 0.5$) are matched to existing tracks using Kalman filter predicted bounding boxes and Hungarian algorithm assignment via IoU distance.
  2. Low-confidence detections ($0.2 \le C < 0.5$) are matched against unmatched existing tracks to recover individuals undergoing partial occlusion.
- Manages track lifecycle states: `NEW` $\rightarrow$ `TRACKED` $\rightarrow$ `LOST` (buffered up to $K_{\text{max\_lost}} = 30$ frames) $\rightarrow$ `REMOVED`.

### 2.3 Track History Buffer
- Maintains a rolling queue (`deque`, default $K = 90$ frames $\approx 3.0\text{s}$ at 30 FPS) for each active track ID.
- Stores historical centroid tuples: `(x_norm, y_norm, pts_timestamp_ms)`.
- Calculates smoothed pixel displacement velocity using a rolling moving-average filter over a 15-frame window.

### 2.4 Multi-Class Object Association & Greedy Assignment
- **Parent-Child Spatial Containment:** Relates secondary objects (`phone`, `helmet`) to primary actors (`person`, `motorcycle`).
- **Greedy Person-Phone Association:** 
  - Evaluates whether a `phone` detection bounding box centroid falls within the upper 60% of an associated `person` bounding box.
  - *Disambiguation Rule:* When multiple persons are adjacent (e.g., adjacent desks in an exam hall), the phone is assigned **strictly to the single person track with the highest IoU overlap**. Secondary overlapping persons are ignored to prevent false bystander associations.
- **Rider-Motorcycle-Helmet Association:** 
  - Evaluates whether a `person` box overlaps a `motorcycle` box (IoU $\ge 0.35$). If multiple persons overlap, the track whose bottom centroid is closest to the motorcycle saddle is designated as the primary rider (`primary_track_id`); other riders are cataloged in `associated_track_ids`.
  - Evaluates the rider's head region (top 25% of the person's bounding box) for the presence of an associated `helmet` detection.

### 2.5 Spatial Analysis Engine
- **Point-in-Polygon Test:** Evaluates whether a track's normalized base coordinate $[(x1+x2)/2, y2]$ (the subject's feet on the ground plane) lies inside an $N$-point polygon using ray-casting / OpenCV `pointPolygonTest`.
- **Tripwire Intersection Test:** Tests if the trajectory line segment from $t - \Delta t$ to $t$ intersects a defined 2D virtual line segment, and confirms directional crossing using 2D vector cross-products.

### 2.6 Temporal Analysis Engine
- Replaces wall-clock time with deterministic Video Presentation Timestamps (PTS):
  $$\Delta t = \text{pts\_timestamp\_ms}_{\text{current}} - \text{pts\_timestamp\_ms}_{\text{entry}}$$
- **Sliding-Window $M$-of-$N$ Filter:** Requires that a spatial or association condition be satisfied in at least $M$ frames out of the last $N$ contiguous frames (e.g., condition met in 15 of the last 20 frames) before advancing the state machine.

### 2.7 Rule Engine State Machine & Deduplication
To prevent continuous alert spam, each active track within a rule context transitions through four explicit states:

```
[ OUTSIDE / NORMAL ]
         │
         ▼ (Condition detected)
[ ACCUMULATING_PERSISTENCE ] ──(Condition lost)──▶ [ RESET TO NORMAL ]
         │
         ▼ (Threshold reached: e.g., dwell > 2.0s)
[ POTENTIAL_VIOLATION_TRIGGERED ] ──▶ Emits Event to M4
         │
         ▼
[ IN_COOLDOWN_SUPPRESSED ] ──(Entity exits zone / rule condition ceases)──▶ [ OUTSIDE / NORMAL ]
```

---

## 3. Detailed Specifications for the 6 Core Rules

> [!NOTE]
> **Dynamic Threshold Rule:** All numerical values stated below (e.g., $2.0\text{s}$ dwell, IoU thresholds, $K=5$ crowd count) are **baseline defaults**. Every rule evaluator must read its runtime thresholds dynamically from the `RuleConfiguration.parameters` JSON dictionary loaded from the database, allowing campus security to adjust sensitivities per camera.
>
> **Rule Implementation Prioritization:**
> - **Primary Core Rules (Mandatory Baseline / Walking Skeleton):** Rule 1 (`RESTRICTED_AREA`) and Rule 3 (`HELMET_VIOLATION`). These two rules represent the primary evaluation deliverables.
> - **Secondary Rules (Follow-On Enhancements):** Rule 2 (`PHONE_USAGE`), Rule 4 (`CROWD_DENSITY`), Rule 5 (`LINE_CROSSING`), and Rule 6 (`HIGH_SPEED_MOVEMENT`).

### Rule 1: Restricted-Area Entry (`RESTRICTED_AREA`) - *Primary Core Rule*
- **Purpose:** Detect unauthorized entry and sustained presence of individuals inside restricted university facilities (server rooms, closed laboratories, hazardous roofs).
- **Required Inputs:** `person` tracks, configured $N$-point polygon coordinates.
- **Algorithm & Logic:**
  1. For every active `person` track, compute the base centroid coordinate: $P_{\text{base}} = \left(\frac{x_1 + x_2}{2}, y_2\right)$.
  2. Perform Point-in-Polygon test against the configured polygon.
  3. If $P_{\text{base}} \in \text{Polygon}$, increment the track's zone dwell counter using video PTS.
  4. If dwell time $T_{\text{dwell}} \ge T_{\text{threshold}}$ (default: $2.0\text{ seconds}$), trigger violation event.
- **Confidence Handling:** Detection confidence $\ge 0.50$.
- **Cooldown:** 30 seconds per `track_id` to prevent redundant alerts while the subject remains inside.
- **False-Positive Mitigation:** Evaluates feet/base centroid rather than bounding box center to prevent a person walking outside a glass door/window from triggering the zone.
- **Test Scenario:** A recorded video showing a student walking past a doorway (no alert), followed by a student stepping inside and standing for 3 seconds (triggers alert at $t=2.0\text{s}$).

---

### Rule 2: Mobile-Phone Usage in Monitored Zone (`PHONE_USAGE`)
- **Purpose:** Identify potential prohibited mobile phone usage in quiet study halls and examination rooms.
- **Required Inputs:** `person` tracks, `phone` detections, optional zone polygon.
- **Algorithm & Logic:**
  1. Filter detections to individuals situated inside the designated monitored zone.
  2. For every `phone` detection, identify candidate `person` tracks whose bounding box overlaps the phone.
  3. Verify spatial containment: The phone box must overlap the upper 60% of the person's bounding box (representing hands, lap, or ear level).
  4. Apply temporal sliding-window filter: The person-phone association must persist in at least $M=15$ frames out of $N=20$ contiguous frames ($\approx 0.5\text{–}0.7\text{ seconds}$).
- **Confidence Handling:** `person` conf $\ge 0.50$, `phone` conf $\ge 0.35$.
- **False-Positive Mitigation:** Single-frame phone detector false alarms (e.g., mistakenly detecting a wallet or calculator) are filtered out by the 15-frame persistence requirement.
- **Test Scenario:** Student pulls out phone, checks screen for 2 seconds (triggers alert); student quickly lifts an allowed pen or eraser (no alert).

---

### Rule 3: Campus Motorcycle Helmet Violation (`HELMET_VIOLATION`)
- **Purpose:** Enforce campus vehicular safety regulations by identifying motorcycle riders operating without a protective helmet.
- **Required Inputs:** `person` tracks, `motorcycle` tracks, `helmet` detections.
- **Algorithm & Logic:**
  1. Associate `person` with `motorcycle`: Evaluate bounding box overlap between a person track and a motorcycle track ($\text{IoU} \ge 0.35$) over $\ge 10$ frames.
  2. Define the rider's Head Region of Interest (HROI): Top 25% of the rider's bounding box:
     $$\text{HROI} = [x_1, y_1, x_2, y_1 + 0.25(y_2 - y_1)]$$
  3. Search for a `helmet` detection intersecting the rider's HROI with $\text{IoU} \ge 0.30$.
  4. If a rider is tracked on a motorcycle for $\ge 20$ contiguous frames with **zero helmet detections** associated with their HROI in $\ge 80\%$ of the frames, trigger a violation.
- **Confidence Handling:** `person` $\ge 0.50$, `motorcycle` $\ge 0.50$, `helmet` $\ge 0.40$.
- **False-Positive Mitigation:** Turbans, hoodies, and bulky hair can cause classifier uncertainty; multi-frame persistence ensures transient head occlusions do not trigger false alerts.
- **Test Scenario:** Motorcyclist entering campus gate wearing a black helmet (no alert); motorcyclist entering without helmet (triggers alert after moving into frame for 1 second).

---

### Rule 4: Campus Crowd Density Gathering (`CROWD_DENSITY`)
- **Purpose:** Identify localized crowd clustering that may block emergency exit doors or indicate public disturbance.
- **Required Inputs:** All active `person` tracks inside a defined spatial perimeter.
- **Algorithm & Logic:**
  1. Query all active `person` tracks whose base centroids lie inside the monitored polygon.
  2. Count concurrent active tracks: $N_{\text{active}}$.
  3. If $N_{\text{active}} \ge K_{\text{crowd\_threshold}}$ (default: $K = 5$ persons), initiate a persistence timer.
  4. If the count remains $\ge K$ continuously for $T \ge 5.0\text{ seconds}$, trigger a crowd gathering alert.
- **Confidence Handling:** `person` conf $\ge 0.50$.
- **False-Positive Mitigation:** Naturally passing pedestrian groups will disperse within 2–3 seconds; the 5-second persistence threshold eliminates transit false alarms.
- **Test Scenario:** Five students briefly walk past each other in a corridor (no alert); five students congregate in front of an emergency fire exit door for 6 seconds (triggers alert).

---

### Rule 5: Virtual Tripwire / Line Crossing (`LINE_CROSSING`)
- **Purpose:** Detect perimeter wall climbing or directional passage breaches through one-way exit gates.
- **Required Inputs:** `person` tracks, configured 2D line segment $L = (A, B)$, restricted direction normal vector $\vec{n}$.
- **Algorithm & Logic:**
  1. For each `person` track, retrieve the current base centroid $P_t$ and historical centroid $P_{t - \Delta t}$ ($K=5$ frames prior).
  2. Test for line segment intersection between trajectory segment $\overline{P_{t - \Delta t} P_t}$ and tripwire segment $\overline{AB}$.
  3. If an intersection is verified, compute the trajectory displacement vector: $\vec{v} = P_t - P_{t - \Delta t}$.
  4. Compute the dot product with the configured restricted normal:
     $$\text{is\_restricted} = (\vec{v} \cdot \vec{n}) > 0$$
  5. If true, trigger an immediate line-crossing violation.
- **Confidence Handling:** `person` conf $\ge 0.55$.
- **False-Positive Mitigation:** Trajectory history of 5 frames confirms intentional crossing direction and eliminates boundary vibration/jitter.
- **Test Scenario:** Student walks parallel to a boundary wall without crossing (no alert); student crosses over the boundary line in the inward direction (triggers alert immediately).

---

### Rule 6: High-Speed Movement / Possible Running (`HIGH_SPEED_MOVEMENT`)
- **Purpose:** Detect unusually rapid physical movement in indoor corridors that may indicate panic, accidents, or reckless behavior.
- **Required Inputs:** `person` tracks and trajectory velocity buffers.
- **Algorithm & Logic:**
  1. Retrieve smoothed centroid displacement velocity over a 15-frame window:
     $$V_{\text{norm}} = \frac{1}{\Delta t} \sum \sqrt{\Delta x_{\text{norm}}^2 + \Delta y_{\text{norm}}^2}$$
  2. Normalize against subject bounding-box height ($H_{\text{bbox}} = y_2 - y_1$) to compensate for camera perspective scale:
     $$V_{\text{scaled}} = \frac{V_{\text{norm}}}{H_{\text{bbox}}}$$
  3. If $V_{\text{scaled}} \ge V_{\text{run\_threshold}}$ (default: $1.8\times$ normal walking displacement) sustained for $\ge 12$ consecutive frames, trigger a potential running violation.
- **Academic Terminology Mandate:** Labeled strictly as **"Possible Running / High-Speed Movement"** rather than claiming true physical velocity in km/h.
- **Test Scenario:** Students walking at normal pace (no alert); a student sprinting down the corridor for 15 frames (triggers alert).

---

## 4. Rule Engine Configuration Schema

The rule engine is dynamically configured via JSON schemas loaded from the database:

```json
{
  "rule_id": "RC_CORRIDOR_RUNNING_01",
  "camera_id": "CAM_CORRIDOR_01",
  "rule_type": "HIGH_SPEED_MOVEMENT",
  "is_enabled": true,
  "parameters": {
    "scaled_velocity_threshold": 1.8,
    "persistence_frames": 12,
    "cooldown_seconds": 15.0,
    "severity": "MEDIUM"
  }
}
```

---

## 5. Open Decisions / To Be Finalized

1. **[Configurable] Phone Spatial Overlap Threshold:** The required IoU overlap between `phone` and the upper body of a `person` is configurable between `0.15` and `0.30`.
2. **[To Be Decided] Pillion Rider Helmet Tracking:** In Phase 1, the helmet rule evaluates the primary driver; detecting multiple riders on one motorcycle without helmets is classified as **[Recommended for Phase 2]**.
3. **[Configurable] Default Zone Dwell Time:** Standardized to `2.0 seconds` for restricted rooms, but configurable per zone in the database.
