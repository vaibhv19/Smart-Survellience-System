# M2 — Tracking / Behavior / Rule Engine Engineer: Responsibility & Scope Specification

**Project Title:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Document ID:** `M2_TRACKING_RULES.md`  
**Status:** Authoritative Work Specification  
**Version:** 1.0.0  
**Designated Role:** Module 2 Engineer (Tracking / Behavior / Rule Engine)  
**Parent Context References:** [Project Context (`PROJECT_CONTEXT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/PROJECT_CONTEXT.md), [Product Requirements Document (`PRD.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/01_PROJECT_PLANNING/PRD.md), [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md), [AI Tracking Rules Specification (`AI_TRACKING_RULES_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/AI_TRACKING_RULES_SPEC.md), [Team Responsibilities (`TEAM_RESPONSIBILITY.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/03_WORK_SPLIT/TEAM_RESPONSIBILITY.md)  

---

## 1. Role Objective

The primary objective of the **Tracking / Behavior / Rule Engine Engineer (M2)** is to transform single-frame object detections into continuous spatial-temporal entity tracks, analyze multi-object geometric relationships, and execute stateful campus safety rules to emit verifiable, structured **potential violation events**.

---

## 2. Primary Ownership

M2 holds complete, end-to-end technical ownership over:
- Multi-object tracking integration (ByteTrack / BoT-SORT) and persistent numeric `track_id` lifecycle management.
- Rolling track trajectory buffers, centroid history queues, and smoothed velocity calculations.
- Multi-class entity association algorithms (greedy person-to-phone and rider-to-motorcycle-to-helmet correlation).
- Spatial analysis modules: Point-in-Polygon containment tests and vector cross-product tripwire line crossing.
- Temporal persistence state machines ($T_{\text{dwell}}$ timers, sliding-window $M$-of-$N$ filters) using Video Presentation Timestamps (`pts_timestamp_ms`).
- The centralized campus Rule Engine and event formulation logic emitting validated `PotentialViolationPayload` events.
- The mock violation generator (`generate_mock_violation()`) allowing M4 (Vaibhav) to build backend persistence and alert streaming independently.

---

## 3. Core Technical Responsibilities

### 3.1 Multi-Object Tracking & Identity Continuity
- Integrate ByteTrack (or BoT-SORT) using Kalman filtering to predict bounding box trajectories and associate detections across consecutive frames.
- Manage tracking lifecycle states: `NEW` $\rightarrow$ `TRACKED` $\rightarrow$ `LOST` (buffered up to 30 frames for occlusion recovery) $\rightarrow$ `REMOVED`.
- Ensure all tracked entities retain consistent, anonymous numeric `track_id` integers across their presence in the camera view.

### 3.2 Track History Buffer & Kinematics
- Implement a circular buffer (`collections.deque`, maxlen $\approx 90$ frames) for each active track ID.
- Store historical trajectory coordinates: `(x_norm, y_norm, pts_timestamp_ms)`.
- Compute normalized displacement velocity smoothed over a 15-frame rolling window.

### 3.3 Multi-Class Object Association
- Implement greedy, deterministic association logic between composite classes:
  - *Person-Phone:* Correlate a `phone` bounding box with the single `person` track exhibiting highest IoU overlap within the upper 60% of the body.
  - *Rider-Motorcycle-Helmet:* Identify a rider sitting on a motorcycle (IoU $\ge 0.35$), designate `primary_track_id`, and test for head-region `helmet` absence.

### 3.4 Spatial & Temporal Analysis
- **Spatial:** Implement ray-casting / OpenCV `pointPolygonTest` using the subject's base centroid $[(x_1 + x_2)/2, y_2]$ (ground contact point) against arbitrary $N$-point normalized polygons.
- **Temporal:** Strictly calculate durations using Video Presentation Timestamps ($\Delta t = \text{pts}_{\text{current}} - \text{pts}_{\text{entry}}$), completely prohibiting system wall-clock calls.
- **Deduplication State Machine:** Maintain track state transitions (`OUTSIDE` $\rightarrow$ `ACCUMULATING` $\rightarrow$ `TRIGGERED` $\rightarrow$ `COOLDOWN`) to eliminate redundant alert spamming while a subject remains in a zone.

---

## 4. Rule Specifications & Algorithmic Logic

M2 implements the 6 campus rule evaluators partitioned into prioritized tiers:

### Primary Core Rules (Mandatory Baseline / Walking Skeleton)

#### Rule 1: Restricted-Area Entry (`RESTRICTED_AREA`)
- **Required Inputs:** `person` tracks, active polygon coordinates from `RuleConfiguration`.
- **Basic Logic:** Tests if a person's base centroid lies inside the restricted polygon; tracks dwell time; triggers an alert when $T_{\text{dwell}} \ge T_{\text{threshold}}$ (default: $2.0\text{ seconds}$).
- **Output:** `PotentialViolationPayload` with zone ID and dwell duration.
- **Major Limitations:** Glass partitions or reflective doors require precise polygon drawing along the floor boundary to avoid false triggers.

#### Rule 3: Campus Motorcycle Helmet Violation (`HELMET_VIOLATION`)
- **Required Inputs:** `person` tracks, `motorcycle` tracks, `helmet` detections.
- **Basic Logic:** Associates rider with motorcycle ($\text{IoU} \ge 0.35$); tracks rider for $\ge 20$ frames; triggers an alert if the head region lacks an associated `helmet` detection in $\ge 80\%$ of the frames.
- **Output:** `PotentialViolationPayload` with rider track ID and motorcycle bounding box context.
- **Major Limitations:** Bulky hairstyles, turbans, or deep hoods can occlude the head profile; filtered via multi-frame temporal persistence.

---

### Secondary Rules (Follow-On Enhancements)

#### Rule 2: Mobile-Phone Usage in Monitored Zone (`PHONE_USAGE`)
- **Required Inputs:** `person` tracks, `phone` detections, optional zone polygon.
- **Basic Logic:** Greedy association of phone box with person's upper body persisting in $\ge 15$ of 20 contiguous frames ($\approx 0.5\text{–}0.7\text{s}$).
- **Output:** `PotentialViolationPayload` with associated phone coordinates.
- **Major Limitations:** Small device size ($<25\text{px}$) in high-angle cameras requires close-to-medium camera proximity.

#### Rule 4: Campus Crowd Density Gathering (`CROWD_DENSITY`)
- **Required Inputs:** All active `person` tracks inside a defined spatial perimeter.
- **Basic Logic:** Counts concurrent active person centroids inside a polygon; triggers an alert if count $N \ge K$ (default: 5 persons) for $\ge 5.0\text{ seconds}$.
- **Output:** `PotentialViolationPayload` with active crowd count and centroid cluster coordinates.
- **Major Limitations:** Transitory passing groups may temporarily cluster; filtered via 5-second persistence threshold.

#### Rule 5: Virtual Tripwire / Line Crossing (`LINE_CROSSING`)
- **Required Inputs:** `person` tracks, virtual 2D line segment $\overline{AB}$, restricted normal vector $\vec{n}$.
- **Basic Logic:** Detects intersection between trajectory vector $\overline{P_{t-\Delta t} P_t}$ and tripwire $\overline{AB}$; confirms restricted direction via dot product $(\vec{v} \cdot \vec{n}) > 0$.
- **Output:** `PotentialViolationPayload` with crossing coordinates and trajectory vector.
- **Major Limitations:** Stationary loitering directly on the line could trigger multiple crossings; prevented by trajectory state latching.

#### Rule 6: High-Speed Movement / Possible Running (`HIGH_SPEED_MOVEMENT`)
- **Required Inputs:** `person` tracks and trajectory velocity buffers.
- **Basic Logic:** Computes smoothed displacement velocity normalized by bounding box height ($V_{\text{scaled}} = V_{\text{norm}} / H_{\text{bbox}}$); triggers if $V_{\text{scaled}} \ge 1.8$ over 12 consecutive frames.
- **Output:** `PotentialViolationPayload` labeled strictly as *"Possible Running / High-Speed Movement"*.
- **Major Limitations:** 2D perspective foreshortening makes distant running appear slower than foreground walking; partially compensated by box-height scaling.

---

## 5. Inputs & Outputs

```
┌─────────────────────────────────────────────────────────────┐
│                       INPUTS TO M2                          │
├─────────────────────────────────────────────────────────────┤
│ 1. DetectionBatch stream (Contract 1) from M1               │
│ 2. Active RuleConfiguration JSON from M4 database           │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
            [ Module 2: Tracking & Rule Engine ]
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                      OUTPUTS FROM M2                        │
├─────────────────────────────────────────────────────────────┤
│ 1. PotentialViolationPayload events (Contract 5) to M4      │
│ 2. Active track telemetry & visualization coordinates       │
│ 3. Mock violation generator (generate_mock_violation)       │
└─────────────────────────────────────────────────────────────┘
```

---

## 6. Module Boundaries & Non-Responsibilities

### 6.1 The Non-Punitive Output Mandate
> [!IMPORTANT]
> **Potential Violations Only:** M2 outputs **"Potential Rule Violations"**. M2 does **NOT** declare definitive student guilt, impose penalties, or calculate disciplinary scores. Every event emitted by M2 is an evidentiary hypothesis submitted to M4 and M3 for mandatory human administrative adjudication.

### 6.2 Explicit Non-Responsibilities
- M2 does **NOT** collect datasets or train/fine-tune YOLO neural network weights (owned by M1).
- M2 does **NOT** build web UI dashboards, video players, or canvas drawing tools (owned by M3).
- M2 does **NOT** manage database tables, write SQL migrations, or manage database connections (owned by M4).
- M2 does **NOT** manage user authentication, JWT tokens, or RBAC security guards (owned by M4).
- M2 does **NOT** transcode H.264 video clips or manage physical storage directories (owned by M4).

---

## 7. Technologies & Tools

- **Core Frameworks:** Python 3.10+, NumPy, SciPy.
- **Tracking Engines:** ByteTrack / BoT-SORT (via `ultralytics.track` or `supervision`).
- **Spatial Geometry:** OpenCV (`cv2.pointPolygonTest`), Shapely planar geometry.
- **Data Validation:** Pydantic v2 schemas.

---

## 8. Interfaces With Other Team Members

### 8.1 Interface with M1 (AI / Detection)
- **Consumes:** **Contract 1 (Detection Output Contract)**.
- **Expectations:** Receives normalized coordinates `[x1, y1, x2, y2]` within `[0.0, 1.0]` and class strings. Handles temporary detector drops gracefully via Kalman filter prediction.

### 8.2 Interface with M4 (Integration / Backend / System Engineer — Vaibhav)
- **Produces:** **Contract 5 (Potential Violation Event Contract)**.
- **Handoff Format:** Validated `PotentialViolationPayload` Pydantic models.
- **Integration Expectations:** M4 (Vaibhav) must not alter the rule logic, severity, or tracking confidence emitted by M2. M4 provides the asynchronous queue/callback ingestion layer, enforces the 30-second cooldown deduplication window, commits the record to the database, and orchestrates video evidence compilation.
- **Decoupled Handoff:** M2 provides the mock violation generator (`generate_mock_violation()`) allowing M4 (Vaibhav) to build backend persistence and alert streaming without waiting for full rule engine implementation.

---

## 9. Testing & Validation Responsibility

- **Spatial Unit Tests:** Test point-in-polygon containment across complex concave and convex polygons using synthetic coordinate fixtures.
- **Temporal Unit Tests:** Assert that dwell-time counters trigger alerts only after the specified PTS threshold ($> 2.0\text{s}$) has elapsed, regardless of execution speed.
- **Occlusion Tracking Tests:** Verify that ByteTrack maintains persistent track IDs across a 10-frame simulated occlusion.
- **Cooldown Tests:** Assert that a subject remaining inside a restricted zone does not generate duplicate alerts within the cooldown window.

---

## 10. Documentation Responsibility

M2 is solely responsible for authoring and maintaining:
- [AI Tracking Rules Specification (`AI_TRACKING_RULES_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/AI_TRACKING_RULES_SPEC.md).
- Algorithmic flowcharts, kinematic formulas, and state-machine transition diagrams for the academic project report.
- Tracker parameter tuning guides (matching thresholds, track buffer lengths).

---

## 11. Success Criteria (Definition of Done for M2)

The M2 module is considered successful when:
1. ByteTrack maintains consistent track IDs across continuous video sequences with minimal identity switching.
2. The Primary Core Rules (Restricted Area & Helmet Violation) evaluate accurately and emit validated `PotentialViolationPayload` events.
3. Multi-frame temporal persistence demonstrably eliminates $>80\%$ of single-frame detector false alarms.
4. Output events strictly adhere to Contract 5 schema with zero validation errors.
5. `generate_mock_violation()` is delivered to M4 on Day 1 for parallel backend integration.

---

## 12. Risks & Failure Modes

| Potential Failure Mode | Root Cause | Mitigation Strategy |
|---|---|---|
| **Identity Switching on Occlusion** | Two students cross paths closely in a crowded corridor. | Tune ByteTrack high/low confidence thresholds; leverage Kalman filter velocity matching; fall back to zone-based spatial tracking. |
| **Alert Flooding / Duplicate Spams** | Track lingering inside a restricted room generates continuous events. | Strict cooldown state machine latching the track ID in `IN_COOLDOWN` until it completely exits the zone polygon. |
| **Bystander Phone Misattribution** | Two students sitting side-by-side; phone belongs to one, but overlaps both. | Greedy highest-IoU assignment rule strictly associating the phone with the single closest person track. |
