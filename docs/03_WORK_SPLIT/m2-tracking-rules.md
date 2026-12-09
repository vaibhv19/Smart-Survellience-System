# M2 — Tracking / Behavior / Rule Engine Engineer: Scope

> [!NOTE]
> Solo demo build, see [DEMO_SCOPE.md](../DEMO_SCOPE.md). Sections below describe the full-scope design; deferred items are marked [DEFERRED].

**Role:** Module 2 Engineer (Tracking / Behavior / Rule Engine)
**Parent:** [module-interface-contract.md](../02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md), [ai-tracking-rules-spec.md](../02_TECHNICAL_SPECIFICATIONS/ai-tracking-rules-spec.md), [team-responsibility.md](team-responsibility.md)

---

## 1. Objective

Transform single-frame YOLO detections into continuous spatial-temporal entity tracks, analyze multi-object relationships, and execute stateful campus safety rules to emit verifiable, structured **potential violation events**.

---

## 2. Ownership

M2 owns end-to-end:
- Multi-object tracking (ByteTrack/BoT-SORT) and track ID lifecycle management.
- Rolling trajectory buffers, centroid history, and smoothed velocity calculations.
- Multi-class entity association (person↔smoking_cue, rider↔motorcycle↔helmet, vehicle↔parking zone).
- Spatial analysis: Point-in-Polygon and tripwire line crossing.
- Temporal persistence state machines ($T_{\text{dwell}}$ timers, $M$-of-$N$ filters) using Video PTS.
- Campus Rule Engine and event formulation emitting validated `PotentialViolationEvent` events.
- Mock violation generator for M4 parallel development.

---

## 3. Core Responsibilities

### 3.1 Multi-Object Tracking
- Demo uses Ultralytics built-in ByteTrack (`model.track(..., tracker="bytetrack.yaml")`); custom ByteTrack/Kalman/BoT-SORT implementation from scratch is `[DEFERRED]`.
- Lifecycle: `NEW` → `TRACKED` → `LOST` (up to 30 frames for occlusion recovery) → `REMOVED`.
- Maintain consistent anonymous numeric `track_id` integers.

### 3.2 Track History & Kinematics
- Circular buffer (`deque`, maxlen ≈ 90 frames) per track.
- Store `(x_norm, y_norm, pts_timestamp_ms)` tuples.
- Smoothed velocity over 15-frame rolling window.

### 3.3 Object Association
Greedy, deterministic association logic:
- **Person↔Smoking Cue:** `smoking_cue` centroid in upper 60% of person box, highest IoU wins.
- **Rider↔Motorcycle↔Helmet:** Person-motorcycle IoU ≥ 0.35 across ≥10 frames; check top 25% of rider box for helmet absence.
- **Vehicle↔Parking Zone:** Ground footprint centroids correlated with no-parking polygons.

### 3.4 Spatial & Temporal Analysis
- **Spatial:** Ray-casting / OpenCV `pointPolygonTest` on base centroid $[(x_1+x_2)/2, y_2]$ against normalized polygons.
- **Temporal:** Strictly PTS-based ($\Delta t = \text{pts}_{\text{current}} - \text{pts}_{\text{entry}}$). No wall-clock calls.
- **Deduplication:** `OUTSIDE` → `ACCUMULATING` → `TRIGGERED` → `COOLDOWN` state machine.

---

## 4. Rule Specifications

### 4 Core Rules

#### Rule 1: Smoking — HIGH `[DEFERRED]`
- **Inputs:** `person` tracks, `smoking_cue` detections.
- **Logic:** Associate smoking cue with upper 60% of person (IoU ≥ 0.30); verify temporal persistence (≥3.0s, e.g., 60/90 frames); trigger HIGH severity event.
- **FP Mitigation:** Multi-frame persistence rejects eating, drinking, hand gestures.

#### Rule 2: Helmet Violation — HIGH `[DEFERRED / OPTIONAL — manual weights]`
- **Inputs:** `person`, `motorcycle`, `helmet` tracks.
- **Logic:** Person-motorcycle IoU ≥ 0.35 across ≥10 frames; check head region (top 25%); trigger if no helmet in ≥80% of frames over ≥1.0s.
- **FP Mitigation:** Multi-frame verification handles turbans, hoodies.

#### Rule 3: Restricted-Area Entry — MEDIUM
- **Inputs:** `person` tracks, polygon coordinates.
- **Logic:** Base centroid in polygon → dwell timer → trigger when $T_{\text{dwell}} \ge 2.0$s.
- **FP Mitigation:** Uses feet/base centroid to avoid false triggers from glass doors.

#### Rule 4: No-Parking — LOW/MEDIUM
- **Inputs:** `vehicle`/`motorcycle` tracks, parking polygon.
- **Logic:** Centroid in polygon + stationary ($V_{\text{scaled}} < 0.05$) → trigger when $T_{\text{dwell}} \ge 5.0$s.
- **FP Mitigation:** Motion velocity gating excludes passing traffic; dwell ≥5.0s filters drop-offs.

### Extension Framework `[DEFERRED]`
The rule engine supports extensible plug-ins (line crossing, crowd density, loitering) via the `BaseRuleEvaluator` interface.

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
│ 1. PotentialViolationEvent events (Contract 5) to M4          │
│ 2. Active track telemetry & visualization coordinates       │
│ 3. Mock violation generator (generate_mock_violation)       │
└─────────────────────────────────────────────────────────────┘
```

---

## 6. Boundaries

### Non-Punitive Output Mandate
> [!IMPORTANT]
> M2 outputs **"Potential Rule Violations"**. M2 does NOT declare student guilt, impose penalties, or calculate disciplinary scores. Every event is an evidentiary hypothesis for mandatory human review.

### Does NOT Own
- Dataset collection, YOLO training (M1)
- Web UI, video players, canvas tools (M3)
- Database, SQL, ORM (M4)
- Auth, JWT, RBAC (M4)
- H.264 clip transcoding, storage (M4)

---

## 7. Technologies

- **Core:** Python 3.10+, NumPy, SciPy
- **Tracking:** ByteTrack / BoT-SORT (`ultralytics.track` or `supervision`)
- **Spatial:** OpenCV (`pointPolygonTest`), Shapely
- **Validation:** Pydantic v2

---

## 8. Interfaces

### With M1 (Detection)
- **Consumes:** Contract 1 (normalized coordinates, class strings).
- Handles detector drops via Kalman prediction.

### With M4 (Backend — Vaibhav)
- **Produces:** Contract 5 (`PotentialViolationEvent` via Pydantic).
- M4 must not alter rule logic, severity, or confidence. M4 provides the ingestion queue, cooldown deduplication, DB persistence, and evidence compilation.
- **Mock:** `generate_mock_violation()` for M4 parallel development.

---

## 9. Testing

- **Spatial:** Point-in-polygon with complex concave/convex polygons.
- **Temporal:** Dwell timers trigger only after PTS threshold (>2.0s), regardless of execution speed.
- **Occlusion:** ByteTrack maintains track IDs across 10-frame simulated occlusion.
- **Cooldown:** No duplicate alerts within cooldown window for same track in same zone.

---

## 10. Documentation Ownership

M2 authors and maintains:
- [ai-tracking-rules-spec.md](../02_TECHNICAL_SPECIFICATIONS/ai-tracking-rules-spec.md)
- Algorithmic flowcharts, kinematic formulas, state-machine diagrams for the project report.
- Tracker parameter tuning guides.

---

## 11. Success Criteria

1. Ultralytics ByteTrack maintains consistent track IDs across demo `.mp4` sequences.
2. Demo rules (`RESTRICTED_AREA`, `NO_PARKING`, and optional `HELMET_VIOLATION` if weights supplied) evaluate accurately and emit validated `PotentialViolationEvent` payloads (`SMOKING` `[DEFERRED]`).
3. Multi-frame dwell persistence (`>= 2.0s` restricted area, `>= 5.0s` no-parking) prevents single-frame false alarms in end-to-end demo.
4. Output conforms to Contract 5 with zero validation errors and reaches backend alert queue within `<= 3.0s` alert latency.
5. `generate_mock_violation()` available for isolated backend testing.

---

## 12. Risks

| Risk | Cause | Mitigation |
|---|---|---|
| Identity switching | Students crossing paths in crowded corridor | Tune ByteTrack thresholds; Kalman velocity matching; zone-based fallback |
| Alert flooding | Track lingering inside restricted room | Cooldown state machine latching track in `IN_COOLDOWN` until zone exit |
| Smoking false positive | Eating or resting chin on hand | Multi-frame persistence (≥3.0s) + mandatory human review |
| No-Parking false positive | Brief passenger drop-off | Dwell threshold ≥5.0s + motion velocity gating |
