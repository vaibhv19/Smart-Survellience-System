# Documentation Inconsistency Audit Report

**Scope:** All 98 Markdown files under `docs/`  
**Purpose:** Identify every contradiction, schema/threshold mismatch, naming drift, phase numbering collision, non-punitive wording issue, and broken/absolute link across the documentation tree before applying canonical reconciliations.  
**Overall Status:** Pending Resolution (Step 1 Baseline)

---

## Summary of Findings

| # | Category | Affected Areas | Canonical Choice | Status |
|---:|---|---|---|---|
| 1 | Dwell & Persistence Thresholds | Smoking, No-Parking, Restricted-Area, Helmet | Smoking `>= 3.0s` (60/90 frames); No-Parking `>= 5.0s`; Restricted-Area `>= 2.0s`; Helmet `>= 1.0s` (`>= 80%` frames) | Pending |
| 2 | `rule_type` Naming & Scope Labels | `RESTRICTED_AREA` vs `RESTRICTED_AREA_ENTRY` / `RESTRICTED_ZONE`; `RULE_*` prose | `RESTRICTED_AREA` | Pending |
| 3 | Evidence Clip Length & Buffer | `8s` (`3s` pre + `5s` post = 240 frames) vs `10s` (`-3s` to `+7s` / 300 frames) | `8s` (`3.0s` pre-roll + `5.0s` post-roll) | Pending |
| 4 | Primary Identifier Naming | `violation_id` vs `event_id` / `id` | `violation_id` | Pending |
| 5 | RBAC Role Names & Count | `ADMIN`/`OPERATOR` vs `ADMINISTRATOR`/`AUDITOR` | `ADMIN`, `OPERATOR` (2 roles) | Pending |
| 6 | Contract 1 (`DetectionBatch`) Shape & Normalization | `detections[].bbox_normalized` vs `boxes/confidences/class_ids`; M1 vs M2 normalization | `module-interface-contract.md` (`detections[].bbox_normalized`, M1 normalizes) | Pending |
| 7 | Contracts 2, 3, 5, 7, 8, 9, 10 & Mock Generators | `STrack` vs Contract 2/3 fields, mock bugs, `PotentialViolationPayload` vs `Event`, contract numbers, REST endpoints | `module-interface-contract.md` + `backend-api-spec.md` | Pending |
| 8 | Severity Enum | `LOW/MEDIUM/HIGH` vs `LOW/MEDIUM/HIGH/CRITICAL` | `LOW`, `MEDIUM`, `HIGH` | Pending |
| 9 | Association Geometry & IoU | Smoking cue `upper 60%` vs `upper 40%`; IoU thresholds | Smoking cue `upper 60%` (`ai-tracking-rules-spec.md`) | Pending |
| 10 | M2 Phase Numbering & `readme.md` Mismatch | Duplicate `07`/`08`/`09` files; `readme.md` table `10–12` pointing to `phase-12–14` | Align `M2_TRACKING_RULES/readme.md` & cross-refs to `12–14`; document alternate/extension files | Pending |
| 11 | Broken / Absolute `file:///` Links | 29 `file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/...` links | Relative Markdown links verified by `scripts/check_links.py` | Pending |
| 12 | Non-Punitive Language | `"unhelmeted violators"`, `"Confirm Violation"` vs `"Confirm as Potential Violation"` | Non-punitive `"Potential Violation"` framing everywhere | Pending |
| 13 | Secondary Technical & Governance Drift | Confidence thresholds, tracker name, storage dir, query params, DB columns, commit format, doc counts | Align to authoritative technical specs | Pending |

---

## 1. Dwell & Persistence Thresholds

1. **Smoking Persistence (`3.0s` / 60-of-90 frames vs `12-of-20 frames` / `~1.5s`)**
   - **Authoritative (`3.0s`):**
     - `docs/01_PROJECT_PLANNING/prd.md`: L95 (`>= 3.0s`), L183 (`>3.0s`), L317 (`>=3.0s smoking`)
     - `docs/02_TECHNICAL_SPECIFICATIONS/ai-tracking-rules-spec.md`: L102 (`T_dwell >= 3.0s (e.g., 60 of 90 frames)`), L106 (`>=3.0s multi-frame requirement`), L196 (`Default 3.0s, configurable 2.0s–5.0s`)
     - `docs/01_PROJECT_PLANNING/system-architecture.md`: L162 (`>=3.0s`), L172 (`>=3.0s`)
   - **Conflicting (`12-of-20` / `~1.5s`):**
     - `docs/03_WORK_SPLIT/m2-tracking-rules.md`: L58 (`>=12/20 frames ≈ 1.5s`), L177 (`>=12/20 frames`)
     - `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/phase-08-smoking-rule.md`: L18 (`>=12 out of 20 frames (~1.5s at 30 FPS)` — also arithmetically inconsistent at 30 FPS), L44 (`>=12/20 frames`)
     - `docs/05_TESTING_EVALUATION/testing-plan.md`: L107, L144, L280, L283, L284 (`>=12/20 frames`)
     - `docs/06_TEAM_MANAGEMENT/core-violation-scope-change-audit.md`: L15 (`M-of-N: >=12/20 frames`)
     - `docs/06_TEAM_MANAGEMENT/decision-closure-register.md`: L83 (`>=12/20 frames`), L91 (`>=12/20 Frames`)
     - `docs/final-project-audit.md`: L156 (`>=12/20 frames for smoking`)

2. **No-Parking Dwell Threshold (`5.0s` vs `10.0s`)**
   - **Authoritative (`5.0s`):**
     - `docs/01_PROJECT_PLANNING/prd.md`: L113 (`>= 5.0s`), L186 (`>5.0s`), L317 (`>=5.0s parking`)
     - `docs/02_TECHNICAL_SPECIFICATIONS/ai-tracking-rules-spec.md`: L152 (`T_dwell >= 5.0s`), L155 (`under 5s`), L185 (`"dwell_time_seconds": 5.0`), L197 (`Default 5.0s for video demo`)
     - `docs/01_PROJECT_PLANNING/system-architecture.md`: L164 (`>=5.0s`), L174 (`>=5.0s`)
   - **Conflicting (`10.0s` / `10s`):**
     - `docs/03_WORK_SPLIT/m2-tracking-rules.md`: L73 (`T_dwell >= 10.0s`), L74 (`dwell >=10s`), L178 (`Dwell threshold >=10s`)
     - `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/readme.md`: L23 (`Vehicle dwell >=10s`)
     - `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/phase-09-no-parking-rule.md`: L19 (`>= 10.0s`), L30 (`10s dwell-time`), L32 (`<10s` / `>=10s`), L39 (`10s dwell threshold`), L47 (`<10s`), L48 (`>=10s`)
     - `docs/05_TESTING_EVALUATION/testing-plan.md`: L111 (`>= 10.0s`), L146 (`10.0s dwell window`), L304 (`>= 10.0s`), L307 (`t = 10.0s`), L308 (`<10.0s`)
     - `docs/06_TEAM_MANAGEMENT/core-violation-scope-change-audit.md`: L18 (`Dwell >=10.0s`)
     - `docs/06_TEAM_MANAGEMENT/decision-closure-register.md`: L83 (`Parking: >= 10.0s`)
     - `docs/06_TEAM_MANAGEMENT/documentation-readability-audit.md`: L79 (`dwell timers (2.0s, 10.0s)`)
     - `docs/final-project-audit.md`: L156 (`>=10.0s for no-parking`)

3. **Restricted-Area Dwell Threshold (`2.0s` vs `2.5s` / `3s`)**
   - **Authoritative (`2.0s`):** `prd.md` L85/L185, `ai-tracking-rules-spec.md` L136/L198, `module-interface-contract.md` L466/L530, `M2/phase-05` L19/L45/L47.
   - **Conflicting:**
     - `docs/01_PROJECT_PLANNING/system-architecture.md`: L267 (`"dwell_time_threshold_seconds": 2.5`)
     - `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/phase-03-track-history-and-association.md`: L11 (`was the person inside the zone for 3 seconds?`)

4. **Smoking Cooldown (`45s` vs `30s`)**
   - `docs/02_TECHNICAL_SPECIFICATIONS/ai-tracking-rules-spec.md`: L105 (`45 seconds per track_id`)
   - `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/phase-08-smoking-rule.md`: L20 (`30s per (track_id, camera_id)`)

5. **Helmet Absence Persistence & Cooldown Key**
   - `docs/02_TECHNICAL_SPECIFICATIONS/ai-tracking-rules-spec.md`: L120 (`>=1.0s (>=30 frames) with zero helmet in >=80% of frames`), L122 (`30 seconds per rider track ID`)
   - `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/phase-07-helmet-rule.md`: L19 (`>=80% of frames over >=1.0s`), L21 (`30s per (track_id, camera_id)`)
   - `docs/03_WORK_SPLIT/m2-tracking-rules.md`: L42 (`across >=10 frames`) vs L63 (`across >=20 frames`)
   - `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/phase-08-helmet-rule.md`: L20/L164–166 (requires 100% continuous absence, resets on single helmet frame), L51/L176/L202 (cooldown keyed by `bike.track_id` while `primary_track_id` is `best_rider.track_id`)

---

## 2. `rule_type` Naming & Scope Labels

1. **`RESTRICTED_AREA` (Canonical) vs `RESTRICTED_AREA_ENTRY` / `RESTRICTED_ZONE`**
   - **Canonical (`RESTRICTED_AREA`):** `module-interface-contract.md` L284/L296/L403/L459, `ai-tracking-rules-spec.md` L128, `database-schema.md` L146, `backend-api-spec.md` L98/L118/L187/L219, `M2/phase-05` L11, `M3/phase-10` L20.
   - **Conflicting:**
     - `docs/01_PROJECT_PLANNING/prd.md`: L341 (`RESTRICTED_AREA_ENTRY`)
     - `docs/01_PROJECT_PLANNING/system-architecture.md`: L260 (`"rule_type": "RESTRICTED_AREA_ENTRY"`)
     - `docs/05_TESTING_EVALUATION/testing-plan.md`: L237 (`rule_id = "RULE_RESTRICTED_ZONE"`), L317 (`rule_type=RESTRICTED_ZONE`), L419 (`--rule RESTRICTED_ZONE`)
     - `docs/06_TEAM_MANAGEMENT/documentation-readability-audit.md`: L73–74 (`Restricted-Zone` vs `Restricted-Area Entry`)
2. **Extension Rule Naming & Scope Labels**
   - `docs/06_TEAM_MANAGEMENT/core-violation-scope-change-audit.md`: L23 (`CROWD_GATHERING`) vs `ai-tracking-rules-spec.md` L166 (`CROWD_DENSITY`)
   - `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/phase-11-movement-rule.md`: L224 (`Completes Core Rule Set: All six institutional surveillance rules are now fully implemented` — contradicts 4 core rules)
   - `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/phase-07-phone-usage-rule.md` L12 (`RULE_PHONE_USAGE`), `phase-08-helmet-rule.md` L12 (`RULE_HELMET_VIOLATION`), `phase-09-crowd-detection-rule.md` L12 (`RULE_CROWD_GATHERING`), `phase-10-line-crossing-rule.md` L9 (`RULE_LINE_CROSSING`), `phase-11-movement-rule.md` L9 (`RULE_RAPID_MOVEMENT`) use `RULE_*` prose labels alongside Contract 5 `rule_type` values.
   - `docs/04_IMPLEMENTATION_PLAN/M3_FRONTEND/phase-05-live-monitoring.md`: L20 (`tripwires` listed in core live-monitoring overlay controls even though `LINE_CROSSING` is post-core).

---

## 3. Clip Length & Frame Buffer Size

- **Canonical (`8s` = `3.0s` pre-roll + `5.0s` post-roll = `240` frames at 30 FPS):**
  - `docs/01_PROJECT_PLANNING/prd.md`: L343 (`8.0s total, 240 frames at 30 FPS`)
  - `docs/01_PROJECT_PLANNING/system-architecture.md`: L196 (`3s pre + 5s post = 8s clip`)
  - `docs/02_TECHNICAL_SPECIFICATIONS/evidence-alerting-spec.md`: L59–61 (`3.0s` + `5.0s` = `8.0 seconds`, 240 frames), L119, L163
  - `docs/02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md`: L377, L421 (`8.0`)
  - `docs/03_WORK_SPLIT/m4-integration-backend.md`: L41 (`3s pre + 5s post (8s total)`)
  - `docs/04_IMPLEMENTATION_PLAN/M4_INTEGRATION_BACKEND/phase-09-evidence-storage-and-retrieval.md`: L13 (`8s clip`)
- **Conflicting (`10s` / `-3s to +7s` / `~300 frames`):**
  - `docs/01_PROJECT_PLANNING/prd.md`: L217 (`~5–10 seconds`)
  - `docs/01_PROJECT_PLANNING/system-architecture.md`: L384 (`maxlen=300` — 10s at 30 FPS)
  - `docs/04_IMPLEMENTATION_PLAN/00-master-timeline.md`: L52 (`10s MP4 clip`), L103 (`10s clip plays`)
  - `docs/04_IMPLEMENTATION_PLAN/cross-track-reconciliation.md`: L42 (`10s H.264 clip`), L147 (`FFmpeg 10s clip`), L169 (`10s MP4 Clip`)
  - `docs/04_IMPLEMENTATION_PLAN/M4_INTEGRATION_BACKEND/phase-07-video-ingestion-and-pipeline-orchestration.md`: L15 (`~300 frames` circular buffer vs 240 frames for 8s at 30 FPS)
  - `docs/05_TESTING_EVALUATION/evaluation-plan.md`: L136 (`10s Clip Transcoding Time`), L267 (`10-second MP4 video clip`)
  - `docs/05_TESTING_EVALUATION/testing-plan.md`: L56 (`10-second`), L240 (`10s MP4 Clip`), L249 (`10s MP4`), L262 (`10-second ... -3s to +7s`), L283 (`10s video clip`), L343 (`10-second MP4`), L384 (`10s Clip Transcoding Time`)
  - `docs/final-project-audit.md`: L39 (`10s Clip Specs`), L86 (`10s MP4`), L201 (`10s MP4 clip`), L216 (`10s MP4 clip provides context (−3s pre to +7s post)`)

---

## 4. Identifier Naming (`violation_id` vs `event_id` / `id`)

- **Canonical:** `violation_id` (`module-interface-contract.md` L258, L283, `database-schema.md` L63/L163).
- **Conflicting:**
  - `docs/02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md`: L324 (`generate_mock_violation()` passes `event_id=str(uuid.uuid4())` instead of `violation_id`)
  - `docs/01_PROJECT_PLANNING/system-architecture.md`: L296 (`PotentialViolationPayload(event_id, ...)`), L298 (`Store Incident Record(event_id, ...)`)
  - `docs/02_TECHNICAL_SPECIFICATIONS/backend-api-spec.md`: L240 (`{"status": "QUEUED", "event_id": "evt_b8c73d9e"}`)
  - `docs/02_TECHNICAL_SPECIFICATIONS/evidence-alerting-spec.md`: L51 (`KEY_<event_id>.jpg`), L66 (`CLIP_<event_id>.mp4`)
  - `docs/05_TESTING_EVALUATION/testing-plan.md`: L240 (`Database Record Created (id = 1)`)

---

## 5. Role Names (`ADMIN`, `OPERATOR` vs `ADMINISTRATOR`, `AUDITOR`)

- **Canonical:** `ADMIN`, `OPERATOR` (2 roles, per `database-schema.md` L114, `backend-api-spec.md` L45/L53/L145/L181, `evidence-alerting-spec.md` L129, `team-responsibility.md` L123).
- **Conflicting:**
  - `docs/02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md`: L516 (`"role": "ADMINISTRATOR"`)
  - `docs/04_IMPLEMENTATION_PLAN/cross-track-reconciliation.md`: L188 (`ADMIN, OPERATOR, AUDITOR`)
  - `docs/04_IMPLEMENTATION_PLAN/M3_FRONTEND/phase-03-authentication-and-role-aware-ui.md`: L11 (`ADMIN`, `OPERATOR`, `AUDITOR`), L22 (`OPERATOR/AUDITOR`)
  - `docs/04_IMPLEMENTATION_PLAN/M4_INTEGRATION_BACKEND/phase-03-database-implementation.md`: L13 (`admin accounts` only — omits operators)
  - `docs/04_IMPLEMENTATION_PLAN/M4_INTEGRATION_BACKEND/phase-05-authentication-and-rbac.md`: L10 (`ADMIN, OPERATOR, AUDITOR`)
  - `docs/05_TESTING_EVALUATION/evaluation-plan.md`: L271 (`Admin`, `Operator`, and `Auditor`)
  - `docs/05_TESTING_EVALUATION/testing-plan.md`: L326–328 (`Admin`, `Operator`, `Auditor`)
  - `docs/final-project-audit.md`: L87 (`ADMIN`, `OPERATOR`, `AUDITOR`), L206 (`ADMIN`/`OPERATOR`/`AUDITOR`), L224–227 (3-role descriptions)
  - *(Note: `prd.md` L47–51 describes 3 user personas — Security Operator, Chief Proctor / Dean, System Administrator — without enumerating RBAC role tokens.)*

---

## 6. Contract 1 (`DetectionBatch`) Shape, Coordinate Format & Normalization Ownership

- **Canonical (`module-interface-contract.md` L66–126):**
  - Top-level fields: `schema_version`, `camera_id`, `frame_index`, `pts_timestamp_ms`, `native_resolution`, `detections` list of `{detection_id, class_name, confidence, bbox_normalized}` in `[x1, y1, x2, y2]` normalized `[0.0, 1.0]`.
  - M1 emits normalized boxes; M2 discards out-of-bounds `[0.0, 1.0]` boxes (`INVALID_COORDINATES`).
- **Conflicting:**
  - `docs/04_IMPLEMENTATION_PLAN/cross-track-reconciliation.md`: L106 (`frame_index (int), pts_ms (float), boxes (float32 [N,4] normalized), confidences (float32 [N]), class_ids (int32 [N]), class_names`)
  - `docs/final-project-audit.md`: L134 (`[y_min, x_min, y_max, x_max]`, `pts_ms`)
  - `docs/05_TESTING_EVALUATION/testing-plan.md`: L209 (`pts_ms` instead of `pts_timestamp_ms`)
  - `docs/04_IMPLEMENTATION_PLAN/M1_AI_DETECTION/phase-04-detection-inference-pipeline.md`: L50–52 (omits `schema_version` and `native_resolution` in `DetectionBatch` docstring)
  - `docs/04_IMPLEMENTATION_PLAN/M1_AI_DETECTION/phase-07-detection-output-and-m2-handoff.md`: L28 (`pts_ms` formula), L48 (`mock_detection_generator` default `camera_id="CAM_TEST_01"` vs `"MOCK_CAM"` in Contract 1 L118)
  - `docs/03_WORK_SPLIT/m1-ai-detection.md`: L115 (`detect_frame(frame, frame_idx, pts_ms)`)
  - `docs/01_PROJECT_PLANNING/system-architecture.md`: L264 (pixel coordinates `[[320, 240], ...]` in Rule config example), L427 (claims M1 outputs raw pixel coordinates and M2 converts to normalized)
  - `docs/06_TEAM_MANAGEMENT/decision-closure-register.md`: L80 (DEC-11: "M2 adapter converts M1 pixel boxes"), L107 (CONTR-03: "M1 outputs pixel boxes; M2 adapter converts to normalized")
  - **Class list count (5 vs 6):** `module-interface-contract.md` L86 permits `"person"`, `"helmet"`, `"motorcycle"`, `"vehicle"`, `"smoking_cue"`, `"cigarette"` (6 strings), whereas `dataset-and-data-plan.md` L19–25/L171–172 and M1 phases train 5 classes (`smoking_cue` covers cigarettes). `M2/phase-07-phone-usage-rule.md` L17/L38/L126 requires `"phone"` and `testing-plan.md` L292/L309 reference `"bicycle"`, `"car"`, `"truck"`, which are not Contract 1 classes.

---

## 7. Contracts 2, 3, 5, 7, 8, 9, 10 & Mock Generator Drift

1. **Contract 2 (`TrackedBatch` / Active Tracks) & Contract 3 (`TrackHistory`)**
   - `docs/01_PROJECT_PLANNING/system-architecture.md`: L130 (`TrackedBatch: [track_id, class_id, [x1, y1, x2, y2], velocity_vector, track_state]` — uses `class_id` and `velocity_vector` instead of Contract 2's `class_name`, `bbox_normalized`, `centroid_normalized`, `velocity_norm_per_sec`), L137 (`TrajectoryHistory(track_id, points=[(x, y, t_ms), ...], smoothed_velocity)` vs Contract 3's `TrackHistory` with `trajectory: List[TrajectoryPoint]`)
   - `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/`: `phase-07-phone` (L127, L133, L136, L172), `phase-08-helmet` (L125–126, L133, L136, L141, L154, L191–192), `phase-09-crowd` (L126–127, L154–155), `phase-10` (L105, L145), `phase-11` (L104, L107, L149) access `t.state`, `t.centroid_norm`, `t.bbox_norm` instead of Contract 2's `track_state`, `centroid_normalized`, `bbox_normalized`.
   - `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/phase-09-no-parking-rule.md`: L18 uses `V_scaled` instead of Contract 2 `velocity_norm_per_sec`; `evaluation-plan.md` L254 refers to "smoothed pixel velocity ($V < 0.05$)".
   - **Track lifecycle states:** `module-interface-contract.md` L156 (`"NEW"`, `"TRACKED"`, `"LOST"`), `ai-tracking-rules-spec.md` L41 (`NEW -> TRACKED -> LOST -> REMOVED`), vs `M2/phase-02` L18 & `knowledge-sharing.md` L42 (`TENTATIVE -> CONFIRMED -> LOST -> DELETED`) and `testing-plan.md` L361 (`Lost`).
   - **Contract 1 & 5 mock generators (`module-interface-contract.md`):**
     - L117–125 (`mock_detection_generator`): omits `schema_version="1.0.0"`.
     - L322–335 (`generate_mock_violation`): uses `event_id=...` instead of `violation_id=...`, omits required `review_status="PENDING_REVIEW"`, omits `associated_track_ids=[]` in `behavior_metadata`, and uses `dwell_time_seconds=3.0` for `RESTRICTED_AREA`.

2. **Contract 5 Model Name (`PotentialViolationEvent` vs `PotentialViolationPayload`)**
   - `module-interface-contract.md` L22, L249, L323, L530 & `ai-tracking-rules-spec.md` L103 use `PotentialViolationEvent`.
   - `PotentialViolationPayload` appears in `system-architecture.md` (L190, L296, L348), `backend-api-spec.md` (L234), `m2-tracking-rules.md` (L22, L98, L137, L164), `m4-integration-backend.md` (L58), `team-responsibility.md` (L70, L82, L185), `00-master-timeline.md` (L28, L152), `cross-track-reconciliation.md` (L77, L110, L185), `M2/readme.md` (L7, L37), `M2/phase-05` (L20, L31, L47), `M2/phase-06` (L11), `M2/phase-12` (L41), `M4/readme.md` (L38), `M4/phase-08` (L10), `testing-plan.md` (L48, L118, L176, L197, L210, L237), `definition-of-done.md` (L45), `knowledge-sharing.md` (L25).

3. **Contract Numbering & Endpoint Paths**
   - `docs/06_TEAM_MANAGEMENT/definition-of-done.md`: L58 (`Contract 6` for WebSocket; WebSocket is Contract 7)
   - `docs/04_IMPLEMENTATION_PLAN/M4_INTEGRATION_BACKEND/phase-04-api-layer-and-data-access.md`: L17 (`PATCH /api/v1/violations/{id}/review (Contract 8)` — review is Contract 7 §7.2)
   - `docs/05_TESTING_EVALUATION/testing-plan.md`: L48, L201–202, L211, L213 (calls REST API Contract 6 and Review Contract 8; REST & Review are Contract 7, Evidence is Contract 6, Rule Config is Contract 8).
   - `docs/06_TEAM_MANAGEMENT/core-violation-scope-change-audit.md`: L39 (`Contracts 1–8`), `docs/final-project-audit.md`: L16, L79, L132 (`Contracts 1–8`) — `module-interface-contract.md` defines **Contracts 1–10**.
   - `docs/01_PROJECT_PLANNING/system-architecture.md`: L97, L230, L302, L304 use `/api/v1/incidents/...` instead of `/api/v1/violations/...`; L310 uses `POST /api/v1/cameras/{id}/zones` instead of `POST /api/v1/rules/zones`.
   - `docs/04_IMPLEMENTATION_PLAN/M3_FRONTEND/phase-05-live-monitoring.md`: L18 (`GET /cameras/{id}/snapshot` missing `/api/v1`), `phase-13` L21 (`GET /violations?status=PENDING_REVIEW` missing `/api/v1` and wrong param `status` vs `review_status`), `M3/readme.md` L37 (`/cameras`, `/statistics` missing `/api/v1` and `/overview`).

4. **Contract 8, 9, 10 & API/DB Field Alignment**
   - `backend-api-spec.md` L126 (`"bounding_box"`) vs `module-interface-contract.md` L271 (`"bounding_box_normalized"`).
   - `backend-api-spec.md` L190 (`"type": "POLYGON"`) & `system-architecture.md` L263 (`"type": "POLYGON"`) vs `module-interface-contract.md` L462 & `ai-tracking-rules-spec.md` L181 (`"geometry_type": "POLYGON"`).
   - `module-interface-contract.md` L487 (`"source_path"`) vs `backend-api-spec.md` L69 & `database-schema.md` L130 (`"source_uri"`).
   - `module-interface-contract.md` L512 (`"user_profile"`) vs `backend-api-spec.md` L41 & `cross-track-reconciliation.md` L118 (`"user"`), while `M4/phase-05` L15 omits `expires_in_seconds`.
   - `backend-api-spec.md` L188 & `database-schema.md` L147 include `target_class` in rule config, omitted in `module-interface-contract.md` L455–470 & `ai-tracking-rules-spec.md` L175–189.
   - `M2` extension rule code (`phase-07` through `phase-11`) reads flat config keys (`"polygon"`, `"min_persistence_seconds"`, etc.) instead of Contract 8's nested `geometry` / `parameters`.
   - `testing-plan.md` L364 uses `video_clip_url = null` instead of `clip_url` / `clip_path`.
   - `evaluation-plan.md` L166–167 queries `violations.status` and composite index `(camera_id, status)` instead of `violations.review_status` (`database-schema.md` L68, L168, L182).

---

## 8. Severity Enum (`LOW/MEDIUM/HIGH` vs `CRITICAL`)

- **Canonical:** `LOW`, `MEDIUM`, `HIGH` (`database-schema.md` L167, `module-interface-contract.md` L285).
- **Conflicting (`CRITICAL` included):**
  - `docs/04_IMPLEMENTATION_PLAN/cross-track-reconciliation.md`: L111 (`LOW/MEDIUM/HIGH/CRITICAL`), L185 (`LOW, MEDIUM, HIGH, CRITICAL`)
  - `docs/final-project-audit.md`: L184 (`"LOW", "MEDIUM", "HIGH", "CRITICAL"`), L203 (`LOW/MEDIUM/HIGH/CRITICAL`)
- *(Note: `prd.md` L185 & `ai-tracking-rules-spec.md` L128 list `RESTRICTED_AREA` default severity as `MEDIUM`, while `module-interface-contract.md` L297/L404/L468 and `backend-api-spec.md` L99/L119/L196 show `"HIGH"` in a Server Room example; both are valid enum members since severity is configurable per rule.)*

---

## 9. Association Geometry & IoU Thresholds

1. **Smoking Cue Upper-Body Region (`upper 60%` vs `upper 40%`)**
   - **Canonical (`upper 60%`):** `docs/02_TECHNICAL_SPECIFICATIONS/ai-tracking-rules-spec.md` L52 (`upper 60% of a person bounding box`), L101 (`upper 60% of person box`).
   - **Conflicting (`upper 40%`):**
     - `docs/03_WORK_SPLIT/m2-tracking-rules.md`: L41, L58 (`upper 40%`)
     - `docs/03_WORK_SPLIT/team-responsibility.md`: L62 (`upper 40%`)
     - `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/phase-03-track-history-and-association.md`: L21 (`upper 40%`)
     - `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/phase-08-smoking-rule.md`: L17, L37 (`upper 40%`)
     - `docs/05_TESTING_EVALUATION/testing-plan.md`: L144 (`y1 + 0.4(y2 - y1)`), L283 (`upper 40%`)
     - `docs/06_TEAM_MANAGEMENT/core-violation-scope-change-audit.md`: L15 (`upper 40%`)
     - `docs/06_TEAM_MANAGEMENT/decision-closure-register.md`: L91 (`Upper 40% Body`)

2. **Association IoU Thresholds & Raw Area Bug**
   - `module-interface-contract.md` L540 (`IoU threshold of 0.25 for entity pairing`) vs `ai-tracking-rules-spec.md` L56/L116 (`person-motorcycle IoU >= 0.35`, `helmet HROI IoU >= 0.30` L119) vs `M2/phase-08-smoking-rule.md` L17 (`IoU >= 0.30`).
   - `M2/phase-08-helmet-rule.md`: L18/L63 (`IoU >= 0.30` vs `0.35`), code L142–149 computes raw intersection area `best_overlap > 0.05` instead of IoU, and L159–160 checks helmet centroid inside head box instead of IoU.

---

## 10. M2 Phase Numbering, Duplicate Files & `readme.md` Mismatch

1. **Duplicate Phase Numbers in `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/`:**
   - **07:** `phase-07-helmet-rule.md` (Core Rule 2) vs `phase-07-phone-usage-rule.md` (Optional extension; line 195 also says `Rule 02`)
   - **08:** `phase-08-smoking-rule.md` (Core Rule 1) vs `phase-08-helmet-rule.md` (Alternative numbering for Helmet; line 215 says `Rule 03`)
   - **09:** `phase-09-no-parking-rule.md` (Core Rule 4) vs `phase-09-crowd-detection-rule.md` (Optional extension; line 176 says `Rule 04`)
   - **10 & 11:** `phase-10-line-crossing-rule.md` (Optional extension, lacks extension scope notice) and `phase-11-movement-rule.md` (Optional extension, lacks notice & claims 6 core rules at L224) occupy `10` and `11` on disk while `M2_TRACKING_RULES/readme.md` omits them.
2. **`M2_TRACKING_RULES/readme.md` Table Numbering vs Filenames & Cross-References:**
   - `readme.md` L24–26 labels rows `10`, `11`, `12` while linking to `phase-12-configurable-rule-engine.md`, `phase-13-rule-testing-and-regression.md`, `phase-14-m2-final-handoff.md`.
   - `phase-12-configurable-rule-engine.md` L1 is titled `# Phase 10: Configurable Rule Engine Orchestrator` and tasks are `10.1`–`10.6` (L27–32).
   - `phase-07-helmet-rule.md` L5, `phase-08-smoking-rule.md` L5, `phase-09-no-parking-rule.md` L5, `phase-13` L4, `phase-14` L4 reference `Phase 10 (configurable engine)` instead of `Phase 12`.
   - `docs/06_TEAM_MANAGEMENT/task-tracking.md` L11 states `M2: 14`, `docs/04_IMPLEMENTATION_PLAN/00-master-timeline.md` L13/L214 states `14` phases (while `readme.md` indexes 12 rows and disk has 17 phase files).
   - `docs/06_TEAM_MANAGEMENT/documentation-file-renames.md` L45–53 preserves colliding phase filenames without disambiguation and omits itself (`documentation-file-renames.md`).

---

## 11. Absolute / Broken `file:///` Links (29 Occurrences)

All 29 absolute links point to `file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/...` (which fails cross-machine AND misspells `Smart-Survellience-System` with spaces):
- `docs/01_PROJECT_PLANNING/prd.md`: L6 (1 link)
- `docs/01_PROJECT_PLANNING/system-architecture.md`: L5 (3 links)
- `docs/01_PROJECT_PLANNING/tech-stack.md`: L5 (1 link)
- `docs/02_TECHNICAL_SPECIFICATIONS/ai-tracking-rules-spec.md`: L5 (1 link)
- `docs/02_TECHNICAL_SPECIFICATIONS/backend-api-spec.md`: L5, L239 (2 links)
- `docs/02_TECHNICAL_SPECIFICATIONS/database-schema.md`: L5 (1 link)
- `docs/02_TECHNICAL_SPECIFICATIONS/dataset-and-data-plan.md`: L5 (1 link)
- `docs/02_TECHNICAL_SPECIFICATIONS/evidence-alerting-spec.md`: L5 (1 link)
- `docs/02_TECHNICAL_SPECIFICATIONS/frontend-spec.md`: L5 (1 link)
- `docs/02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md`: L5 (1 link)
- `docs/03_WORK_SPLIT/m1-ai-detection.md`: L4 (3 links), L130 (1 link)
- `docs/03_WORK_SPLIT/m2-tracking-rules.md`: L4 (3 links), L155 (1 link)
- `docs/03_WORK_SPLIT/m3-frontend.md`: L4 (3 links), L112 (1 link), L131 (1 link)
- `docs/03_WORK_SPLIT/m4-integration-backend.md`: L4 (5 links), L31 (1 link), L137–139 (3 links)
- `docs/03_WORK_SPLIT/team-responsibility.md`: L5 (2 links), L265–268 (10 links)
- `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/phase-07-phone-usage-rule.md`: L28 (1 link)

*(Note: Relative links across `docs/` currently have 0 broken file targets, though `docs/01_PROJECT_PLANNING/synopsis-document-index.md` L22/L26/L30 link to `pdf/*.pdf` files which should be checked by `scripts/check_links.py`.)*

---

## 12. Non-Punitive Language Issues

1. `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/phase-08-helmet-rule.md`: L291 (`between helmeted riders and unhelmeted violators`) — uses `"violators"` instead of `"riders without helmets"` / `"potential violations"`.
2. `docs/04_IMPLEMENTATION_PLAN/M3_FRONTEND/phase-08-human-review-workflow.md`: L17 (`Confirm Violation`) directly contradicts L29 (`Button labels must use: "Confirm as Potential Violation" / "Dismiss as False Alarm"`).
3. `docs/02_TECHNICAL_SPECIFICATIONS/frontend-spec.md`: L97 (`Confirm Violation` button label vs non-punitive `"Confirm as Potential Violation"`).
4. `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/phase-11-movement-rule.md`: L90 uses variable `self.active_speeders` in sample code.

---

## 13. Additional Technical & Governance Inconsistencies Found

1. **M1 Confidence Thresholds & Model Version Regression**
   - `M1/phase-06` L63 & `M1/phase-09` L57 list `person=0.35, helmet=0.50, smoking_cue=0.40`, inverted vs `ai-tracking-rules-spec.md` L104/L121/L137/L153 & `dataset-and-data-plan.md` L204–210 (`person=0.50, helmet=0.40–0.45, smoking_cue=0.35`).
   - `M1/phase-05` L42 uses `yolov8s.pt`, `M1/phase-08` L20/L40 retrains `yolov8n_surveillance_v2.pt` (`v2.0.0`), while `M1/phase-09` L17–18/L42–43/L50 reverts to `model_v1.0.0.pt` / `yolov8s_surveillance_v1`.
   - `M1/phase-01` L82 uses `.total_mem` (invalid PyTorch attribute; should be `.total_memory`), and L118–122 omits COCO class `5` (`bus`) despite `M1/phase-02` L39 including `buses` in `vehicle`.
2. **M2 Internal Module Paths & Sample Code Bugs**
   - `M2/phase-01` L41–48 & `phase-04` L26 define `src/tracker.py`, `src/utils/geometry.py`, `src/utils/temporal.py`, whereas `phase-07`–`phase-11` import `src.tracker.bytetrack`, `src.history.track_buffer`, `src.spatial.geometry`, `src.spatial.temporal`.
   - `M2/phase-05` L27 uses `BaseRule` vs `M2/phase-12` L21 `BaseRuleEvaluator`.
   - `M2/phase-04` L38 defines 3-arg `point_in_polygon(px, py, polygon)` while `phase-07`–`phase-11` call 2-arg `point_in_polygon(centroid_norm, polygon)`.
   - `M2/phase-02` L17 & upstream docs (`project-context.md` L28, `prd.md` L318, `system-architecture.md` L70, `m2-tracking-rules.md` L17) list `ByteTrack / BoT-SORT`, whereas `technical-decision-log.md` L50 (ADR-002) explicitly rejected `BoT-SORT`.
3. **M3 & M4 Spec vs Implementation Plan Drift**
   - **Frontend views & layout:** `M3/phase-02` L21/L30, `phase-16` L21/L39, `m3-frontend.md` L18 claim 8 views with a collapsible sidebar (`M3/phase-02` L17/L22) and 768px tablet support (`M3/phase-14` L16/L27), whereas `frontend-spec.md` L22–27/L30–123/L140 shows 7 views (missing `/cameras`), a top navbar, and desktop-only for Phase 1.
   - **Evidence viewer layout & keyframe overlays:** `M3/phase-07` L11/L19 (`side-by-side` + client bounding box overlay) vs `frontend-spec.md` L78/L94 (`Dual Media Tabs`) & `module-interface-contract.md` L542 (server-side burned-in JPEG keyframe).
   - **Evidence storage directory:** `M4/phase-09` L17 (`evidence/keyframes/`) vs `system-architecture.md` L81/L199 & `evidence-alerting-spec.md` L51/L75 (`storage/keyframes/`).
   - **Undocumented endpoints & query/response mismatches:** `M3/phase-04` L17 (`Active Cameras` KPI missing from `GET /statistics/overview`), `M3/phase-06` L18/L20 (date range & sort params missing from `GET /violations`), `M3/phase-09` L20–21 (date range & hourly trends), `M3/phase-10` L23 & `M4/phase-10` L15 (`DELETE /api/v1/rules/{id}`), `M3/phase-11` L18–20 & `M4/phase-06` L13–16 (`POST /cameras`, `GET /cameras/{id}`, `ONLINE/OFFLINE/ERROR`, `last_seen`), `M4/phase-02` L15 & `M4/phase-16` L14 (`/health`), `M4/phase-04` L18 (cursor pagination vs offset).
   - **Deployment & DB pragmas:** `M4/phase-16` L12 (3-service `docker-compose.yml` with DB + separate frontend container) vs `database-schema.md` L12 (SQLite default) & `M3/phase-16` L18/L38 (FastAPI serving `dist/`). `M4/phase-03` L22 omits `synchronous=NORMAL` and `foreign_keys=ON` (`database-schema.md` L231–232). `M4/phase-14` L12 places `pipeline_runner.py` in `services/pipeline/`, absent from `M4/phase-01` L13.
   - **VideoReader ownership:** `M4/phase-07` L12 assigns `VideoReader` (`cv2.VideoCapture`) to M4 vs `system-architecture.md` L112 (assigned to M1).
4. **Testing, Evaluation & Governance Drift**
   - `evaluation-plan.md` L141 assumes `25 FPS` (`90,000 frames` in 60 min) vs `30 FPS` baseline (`prd.md` L343, `module-interface-contract.md` L120/L488); L200 claims "six critical operational stressors" while L212–226 lists only 5 (`Camera Motion / Minor Jitter` omitted).
   - `testing-plan.md` L14/L219/L258 calls Week 5 slice `Milestone 1` (M8 in `00-master-timeline.md`); L481 uses `admin@college.edu` / `Admin@1234` vs `admin` / `Admin@123` (`database-schema.md` L242) vs `chief_proctor` / `SecurePassword123!` (`module-interface-contract.md` L503).
   - `git-workflow.md` L90–106 uses `Add`/`Fix`/`Update` prefixes vs Conventional Commits (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`) in `tech-stack.md` L141 & `team-responsibility.md` L217.
   - `docs/readme.md` L63–72 omits 3 files in `06_TEAM_MANAGEMENT/` (`core-violation-scope-change-audit.md`, `documentation-file-renames.md`, `documentation-readability-audit.md`); `documentation-syntax-audit.md` L11/L25 claims 89 files and `final-project-audit.md` L57 claims 84 files (actual count before this report: 98 `.md` files).
   - `decision-closure-register.md` L18/L33/L40/L176 calls DEC-01..DEC-03 "Team Decision Required" while L43/L53/L61 mark them `RESOLVED / FROZEN`.
   - `documentation-readability-audit.md` L4 is dated `March 2025` while specs/contracts use `2026-09-10`.
