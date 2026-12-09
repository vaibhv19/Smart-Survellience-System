# Documentation Inconsistency Audit Report

**Scope:** All 98 Markdown files audited under `docs/` (99 total including this report)  
**Purpose:** Track every contradiction, schema/threshold mismatch, naming drift, phase numbering collision, non-punitive wording issue, and broken/absolute link across the documentation tree, along with resolution status after canonical reconciliation.  
**Overall Status:** Reconciled for All Canonical Choices; Non-Scope Architectural Decisions Documented as Open/Deferred

---

## Summary of Findings

| # | Category | Affected Areas | Canonical Choice | Status |
|---:|---|---|---|---|
| 1 | Dwell & Persistence Thresholds | Smoking, No-Parking, Restricted-Area, Helmet | Smoking `>= 3.0s` (60/90 frames); No-Parking `>= 5.0s`; Restricted-Area `>= 2.0s`; Helmet `>= 1.0s` (`>= 80%` frames) | **Resolved** (1 legacy snippet item partial — see §1.5) |
| 2 | `rule_type` Naming & Scope Labels | `RESTRICTED_AREA` vs `RESTRICTED_AREA_ENTRY` / `RESTRICTED_ZONE`; `RULE_*` prose | `RESTRICTED_AREA` (`CROWD_DENSITY` for extension) | **Resolved** |
| 3 | Evidence Clip Length & Buffer | `8s` (`3s` pre + `5s` post = 240 frames) vs `10s` (`-3s` to `+7s` / 300 frames) | `8s` (`3.0s` pre-roll + `5.0s` post-roll) | **Resolved** |
| 4 | Primary Identifier Naming | `violation_id` vs `event_id` / `id` | `violation_id` | **Resolved** |
| 5 | RBAC Role Names & Count | `ADMIN`/`OPERATOR` vs `ADMINISTRATOR`/`AUDITOR` | `ADMIN`, `OPERATOR` (2 roles) | **Resolved** |
| 6 | Contract 1 (`DetectionBatch`) Shape & Normalization | `detections[].bbox_normalized` vs `boxes/confidences/class_ids`; M1 vs M2 normalization | `module-interface-contract.md` (`detections[].bbox_normalized`, M1 normalizes) | **Resolved** |
| 7 | Contracts 2, 3, 5, 7, 8, 9, 10 & Mock Generators | `STrack` vs Contract 2/3 fields, mock bugs, `PotentialViolationEvent` vs `Payload`, contract numbers, REST endpoints | `module-interface-contract.md` + `backend-api-spec.md` | **Resolved** (flat config keys in legacy extension snippets noted) |
| 8 | Severity Enum | `LOW/MEDIUM/HIGH` vs `LOW/MEDIUM/HIGH/CRITICAL` | `LOW`, `MEDIUM`, `HIGH` | **Resolved** |
| 9 | Association Geometry & IoU | Smoking cue `upper 60%` vs `upper 40%`; IoU thresholds | Smoking cue `upper 60%` (`ai-tracking-rules-spec.md`) | **Resolved** (legacy `phase-08-helmet-rule.md` code sample noted) |
| 10 | M2 Phase Numbering & `readme.md` Mismatch | Duplicate `07`/`08`/`09` files; `readme.md` table `10–12` pointing to `phase-12–14` | Align `M2_TRACKING_RULES/readme.md` & cross-refs to `12–14`; index alternate/extension files | **Resolved** (files kept on disk pending scope/archive step) |
| 11 | Broken / Absolute `file:///` Links | 48 `file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/...` links | Relative Markdown links verified by `scripts/check_links.py` | **Resolved** (99 files, 228 links, 0 errors) |
| 12 | Non-Punitive Language | `"unhelmeted violators"`, `"Confirm Violation"` vs `"Confirm as Potential Violation"` | Non-punitive `"Potential Violation"` framing everywhere | **Resolved** |
| 13 | Secondary Technical & Governance Drift | Confidence thresholds, tracker name, storage dir, query params, DB columns, endpoints, deployment, doc counts | Spec/contract fixes applied; out-of-scope endpoint/UI/deployment deltas deferred | **Partially Resolved** (see §13) |

---

## 1. Dwell & Persistence Thresholds

1. **Smoking Persistence (`3.0s` / 60-of-90 frames vs `12-of-20 frames` / `~1.5s`) — Status: `Resolved`**
   - **Authoritative (`3.0s`):** `prd.md` (L95, L183, L317), `ai-tracking-rules-spec.md` (L102, L106, L196), `system-architecture.md` (L162, L172).
   - **Updated to `>= 3.0s` (60/90 frames):**
     - `docs/03_WORK_SPLIT/m2-tracking-rules.md` (L58, L177)
     - `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/phase-08-smoking-rule.md` (L18, L44)
     - `docs/05_TESTING_EVALUATION/testing-plan.md` (L107, L144, L280, L283, L284)
     - `docs/06_TEAM_MANAGEMENT/core-violation-scope-change-audit.md` (L15)
     - `docs/06_TEAM_MANAGEMENT/decision-closure-register.md` (L83, L91)
     - `docs/final-project-audit.md` (L156)

2. **No-Parking Dwell Threshold (`5.0s` vs `10.0s`) — Status: `Resolved`**
   - **Authoritative (`5.0s`):** `prd.md` (L113, L186, L317), `ai-tracking-rules-spec.md` (L152, L155, L185, L197), `system-architecture.md` (L164, L174).
   - **Updated to `>= 5.0s`:**
     - `docs/03_WORK_SPLIT/m2-tracking-rules.md` (L73, L74, L178)
     - `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/readme.md` (L23)
     - `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/phase-09-no-parking-rule.md` (L19, L30, L32, L39, L47, L48)
     - `docs/05_TESTING_EVALUATION/testing-plan.md` (L111, L146, L304, L307, L308)
     - `docs/06_TEAM_MANAGEMENT/core-violation-scope-change-audit.md` (L18)
     - `docs/06_TEAM_MANAGEMENT/decision-closure-register.md` (L83)
     - `docs/06_TEAM_MANAGEMENT/documentation-readability-audit.md` (L79)
     - `docs/final-project-audit.md` (L156)

3. **Restricted-Area Dwell Threshold (`2.0s` vs `2.5s` / `3s`) — Status: `Resolved`**
   - Updated `docs/01_PROJECT_PLANNING/system-architecture.md` (L267: `"dwell_time_seconds": 2.0`) and `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/phase-03-track-history-and-association.md` (L11: `2.0 seconds`).

4. **Smoking Cooldown (`45s` vs `30s`) — Status: `Resolved`**
   - Updated `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/phase-08-smoking-rule.md` (L20: `45s per (track_id, camera_id)`).

5. **Helmet Absence Persistence & Cooldown Key — Status: `Resolved (Prose) / Deferred (Legacy Sample Code)`**
   - **Resolved:** `docs/03_WORK_SPLIT/m2-tracking-rules.md` (L63: `>=10 frames`, `over >=1.0s`) and `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/phase-08-helmet-rule.md` (L18–20: `IoU >= 0.35`, `>= 80% of frames`).
   - **Deferred:** The illustrative Python snippet in superseded `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/phase-08-helmet-rule.md` (L142–176, L202) still uses a simplified continuous reset and `bike.track_id` cooldown; `phase-07-helmet-rule.md` is authoritative.

---

## 2. `rule_type` Naming & Scope Labels

1. **`RESTRICTED_AREA` (Canonical) vs `RESTRICTED_AREA_ENTRY` / `RESTRICTED_ZONE` — Status: `Resolved`**
   - Updated `docs/01_PROJECT_PLANNING/prd.md` (L341), `docs/01_PROJECT_PLANNING/system-architecture.md` (L260), `docs/05_TESTING_EVALUATION/testing-plan.md` (L237, L317, L419), and `docs/06_TEAM_MANAGEMENT/documentation-readability-audit.md` (L73–74).
2. **Extension Rule Naming & Scope Labels — Status: `Resolved`**
   - Updated `docs/06_TEAM_MANAGEMENT/core-violation-scope-change-audit.md` (L23: `CROWD_DENSITY`).
   - Added extension scope notices to `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/phase-10-line-crossing-rule.md` and `phase-11-movement-rule.md`, and updated `phase-11` L224 (`Completes Optional Extension Rules`).
   - **Open (Non-blocking):** `docs/04_IMPLEMENTATION_PLAN/M3_FRONTEND/phase-05-live-monitoring.md` L20 still lists `tripwires` as a toggleable overlay control alongside boxes and zones.

---

## 3. Clip Length & Frame Buffer Size — Status: `Resolved`

- Updated all `10s` / `10-second` / `-3s to +7s` / `~300 frames` evidence clip references to **`8s` (`3.0s` pre-roll + `5.0s` post-roll = `240` frames at 30 FPS)**:
  - `docs/01_PROJECT_PLANNING/prd.md` (L217)
  - `docs/01_PROJECT_PLANNING/system-architecture.md` (L384)
  - `docs/04_IMPLEMENTATION_PLAN/00-master-timeline.md` (L52, L103)
  - `docs/04_IMPLEMENTATION_PLAN/cross-track-reconciliation.md` (L42, L147, L169)
  - `docs/04_IMPLEMENTATION_PLAN/M4_INTEGRATION_BACKEND/phase-07-video-ingestion-and-pipeline-orchestration.md` (L15)
  - `docs/05_TESTING_EVALUATION/evaluation-plan.md` (L136, L267)
  - `docs/05_TESTING_EVALUATION/testing-plan.md` (L56, L240, L249, L262, L283, L343, L384)
  - `docs/final-project-audit.md` (L39, L86, L201, L216)

---

## 4. Identifier Naming (`violation_id` vs `event_id` / `id`) — Status: `Resolved`

- Updated `event_id` / `id = 1` to **`violation_id`** across:
  - `docs/02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md` (L324 in `generate_mock_violation()`)
  - `docs/01_PROJECT_PLANNING/system-architecture.md` (L296, L298)
  - `docs/02_TECHNICAL_SPECIFICATIONS/backend-api-spec.md` (L240)
  - `docs/02_TECHNICAL_SPECIFICATIONS/evidence-alerting-spec.md` (L51, L66)
  - `docs/05_TESTING_EVALUATION/testing-plan.md` (L240)

---

## 5. Role Names (`ADMIN`, `OPERATOR` vs `ADMINISTRATOR`, `AUDITOR`) — Status: `Resolved`

- Standardized to **`ADMIN`, `OPERATOR`** (2 roles) across:
  - `docs/02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md` (L516: `"ADMIN"`)
  - `docs/04_IMPLEMENTATION_PLAN/cross-track-reconciliation.md` (L188)
  - `docs/04_IMPLEMENTATION_PLAN/M3_FRONTEND/phase-03-authentication-and-role-aware-ui.md` (L11, L22)
  - `docs/04_IMPLEMENTATION_PLAN/M4_INTEGRATION_BACKEND/phase-03-database-implementation.md` (L13: `admin and operator accounts`)
  - `docs/04_IMPLEMENTATION_PLAN/M4_INTEGRATION_BACKEND/phase-05-authentication-and-rbac.md` (L10)
  - `docs/05_TESTING_EVALUATION/evaluation-plan.md` (L271)
  - `docs/05_TESTING_EVALUATION/testing-plan.md` (L326–328)
  - `docs/final-project-audit.md` (L87, L206, L224–227)

---

## 6. Contract 1 (`DetectionBatch`) Shape, Coordinate Format & Normalization Ownership — Status: `Resolved`

- Standardized to **`module-interface-contract.md`** (`schema_version`, `camera_id`, `frame_index`, `pts_timestamp_ms`, `native_resolution`, `detections[].{detection_id, class_name, confidence, bbox_normalized}` in `[x1, y1, x2, y2]` normalized `[0.0, 1.0]`, normalized by M1):
  - `docs/04_IMPLEMENTATION_PLAN/cross-track-reconciliation.md` (L106)
  - `docs/final-project-audit.md` (L134)
  - `docs/05_TESTING_EVALUATION/testing-plan.md` (L209)
  - `docs/04_IMPLEMENTATION_PLAN/M1_AI_DETECTION/phase-04-detection-inference-pipeline.md` (L50–52)
  - `docs/04_IMPLEMENTATION_PLAN/M1_AI_DETECTION/phase-07-detection-output-and-m2-handoff.md` (L28, L48: `"MOCK_CAM"`)
  - `docs/03_WORK_SPLIT/m1-ai-detection.md` (L115)
  - `docs/01_PROJECT_PLANNING/system-architecture.md` (L264, L427)
  - `docs/06_TEAM_MANAGEMENT/decision-closure-register.md` (L80, L107)
- **Open Note (Non-blocking):** `module-interface-contract.md` L86 permits `"cigarette"` alongside `"smoking_cue"` as an accepted alias while training uses 5 classes (`smoking_cue`).

---

## 7. Contracts 2, 3, 5, 7, 8, 9, 10 & Mock Generator Drift — Status: `Resolved`

1. **Contract 2 & 3 (`TrackedBatch`, `TrackHistory`) & Mock Generators — Status: `Resolved`**
   - Updated `docs/01_PROJECT_PLANNING/system-architecture.md` (L130, L137) to Contract 2/3 field names.
   - Updated M2 sample code in `phase-07-phone-usage-rule.md`, `phase-08-helmet-rule.md`, `phase-09-crowd-detection-rule.md`, `phase-10-line-crossing-rule.md`, `phase-11-movement-rule.md` from `t.state`/`centroid_norm`/`bbox_norm` to `t.track_state`/`centroid_normalized`/`bbox_normalized`.
   - Updated `phase-09-no-parking-rule.md` (L18: `velocity_norm_per_sec`) and `evaluation-plan.md` (L254: `smoothed normalized velocity`).
   - Updated track lifecycle states to `NEW -> TRACKED -> LOST -> REMOVED` in `M2/phase-02` (L18), `knowledge-sharing.md` (L42), `testing-plan.md` (L361).
   - Fixed `mock_detection_generator()` (`schema_version="1.0.0"`) and `generate_mock_violation()` (`violation_id`, `review_status="PENDING_REVIEW"`, `dwell_time_seconds=2.0`, `associated_track_ids=[]`) in `module-interface-contract.md` (L117, L322–335).
2. **Contract 5 Model Name (`PotentialViolationEvent`) — Status: `Resolved`**
   - Replaced all 27 occurrences of `PotentialViolationPayload` across `docs/` with `PotentialViolationEvent`.
3. **Contract Numbering & Endpoint Paths — Status: `Resolved`**
   - Fixed Contract 6/7/8 misnumberings in `definition-of-done.md` (L58), `M4/phase-04` (L17), `testing-plan.md` (L48, L201–202, L211, L213), `core-violation-scope-change-audit.md` (L39: `Contracts 1–10`). *(Historical summary in `final-project-audit.md` L16/L79/L132 left as `1–8` audit note.)*
   - Fixed `/api/v1/incidents/...` & `/api/v1/cameras/{id}/zones` in `system-architecture.md` (L97, L230, L302, L304, L310).
   - Fixed missing `/api/v1` prefixes and `status=` param in `M3/readme.md` (L37), `M3/phase-05` (L18), `M3/phase-13` (L21), `M4/phase-04` (L15).
4. **Contract 8, 9, 10 & API/DB Fields — Status: `Resolved (Core) / Deferred (Extension Snippets)`**
   - **Resolved:** `backend-api-spec.md` (`bounding_box_normalized`, `geometry_type`), `module-interface-contract.md` (`source_uri`, `user`), `M4/phase-05` (`expires_in_seconds`), `M4/phase-04` (offset pagination), `testing-plan.md` (`clip_url`), `evaluation-plan.md` (`review_status`).
   - **Deferred:** Legacy/extension Python snippets in `M2/phase-07` through `phase-11` still read flat config keys (`"polygon"`, `"min_persistence_seconds"`) rather than nested Contract 8 `geometry`/`parameters`.

---

## 8. Severity Enum (`LOW/MEDIUM/HIGH` vs `CRITICAL`) — Status: `Resolved`

- Removed `CRITICAL` from `docs/04_IMPLEMENTATION_PLAN/cross-track-reconciliation.md` (L111, L185) and `docs/final-project-audit.md` (L184, L203).

---

## 9. Association Geometry & IoU Thresholds — Status: `Resolved (Geometry) / Partial (Legacy Code)`

- Standardized Smoking Cue upper-body region to **`upper 60%`** across `m2-tracking-rules.md` (L41, L58), `team-responsibility.md` (L62), `M2/phase-03` (L21), `M2/phase-08-smoking-rule.md` (L17, L37), `testing-plan.md` (L144, L283), `core-violation-scope-change-audit.md` (L15), and `decision-closure-register.md` (L91).
- Updated `M2/phase-08-helmet-rule.md` L18 prose to `IoU >= 0.35`. *(Legacy illustrative code at L142–160 in that superseded file remains unchanged.)*

---

## 10. M2 Phase Numbering, Duplicate Files & `readme.md` Mismatch — Status: `Resolved (Indexing & Cross-Refs)`

- **Resolved:**
  - Updated `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/readme.md` rows `10/11/12` to `12/13/14` matching `phase-12-configurable-rule-engine.md`, `phase-13-rule-testing-and-regression.md`, `phase-14-m2-final-handoff.md`, and added an **Optional Extensions & Alternative Numbering Files** table listing `phase-07-phone-usage-rule.md`, `phase-08-helmet-rule.md`, `phase-09-crowd-detection-rule.md`, `phase-10-line-crossing-rule.md`, `phase-11-movement-rule.md`.
  - Updated `phase-12-configurable-rule-engine.md` heading (`# Phase 12:`), base class (`BaseRule`), and tasks (`12.1`–`12.6`).
  - Updated cross-references in `phase-07-helmet-rule.md`, `phase-08-smoking-rule.md`, `phase-09-no-parking-rule.md`, `phase-13`, `phase-14` from `Phase 10` to `Phase 12`.
- **Deferred (Scope-Preserving):** Duplicate/optional M2 phase files remain in `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/` pending future `DEMO_SCOPE.md` archiving (`git mv` to `docs/_archive/`).

---

## 11. Absolute / Broken `file:///` Links — Status: `Resolved`

- Converted all 48 `file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/...` links across 16 files to relative links.
- Added `scripts/check_links.py` and verified all `.md` files under `docs/`: **99 markdown files, 228 local links, 0 absolute `file:///` links, 0 broken relative links**.

---

## 12. Non-Punitive Language Issues — Status: `Resolved`

- Updated `docs/04_IMPLEMENTATION_PLAN/M2_TRACKING_RULES/phase-08-helmet-rule.md` L291 (`unhelmeted riders`).
- Updated `Confirm Violation` to `Confirm as Potential Violation` in `docs/02_TECHNICAL_SPECIFICATIONS/frontend-spec.md` (L97) and `docs/04_IMPLEMENTATION_PLAN/M3_FRONTEND/phase-08-human-review-workflow.md` (L17).
- *(Minor code variable `self.active_speeders` in optional `phase-11-movement-rule.md` L90 left untouched.)*

---

## 13. Additional Technical & Governance Inconsistencies — Status: `Partially Resolved`

- **Resolved:**
  - `M1/phase-01` L82 `.total_mem` -> `.total_memory`.
  - `M1/phase-06` L63 & `M1/phase-09` L57 confidence thresholds aligned to `person=0.50, helmet=0.40, smoking_cue=0.35`.
  - `M3/phase-07` L19 aligned to server-annotated keyframe image.
  - `M4/phase-03` L22 SQLite pragmas (`synchronous=NORMAL`, `foreign_keys=ON` added).
  - `M4/phase-07` L13 `pts_timestamp_ms`.
  - `M4/phase-09` L17 `storage/keyframes/`.
  - `evaluation-plan.md` L141 (`30 FPS`, `108,000 frames`).
  - `git-workflow.md` L90–106 aligned to Conventional Commits (`feat:`, `fix:`, `refactor:`, `test:`, `docs:`).
- **Deferred / Open (Require Scope or Architecture Decision, Not Changed Here):**
  - Undocumented endpoints/params in M3/M4 phase checklists (`POST /cameras`, `GET /cameras/{id}`, `DELETE /api/v1/rules/{id}`, `/health`, date-range/sort filters, severity/hourly trends, `Active Cameras` KPI, `ONLINE/OFFLINE/ERROR` + `last_seen`).
  - Frontend view count/layout differences (`frontend-spec.md` 7 views/top navbar/dual tabs/desktop-only vs M3 phases 8 views/sidebar/side-by-side/768px tablet).
  - Deployment topology (`M4/phase-16` 3-service `docker-compose.yml` vs SQLite + FastAPI serving `dist/`), `services/pipeline/` missing from `M4/phase-01`, `VideoReader` ownership (M1 vs M4), M2 internal directory layout (`src/tracker.py` vs `src/tracker/bytetrack.py`) and `point_in_polygon` arity in extension snippets, and `M1/phase-08` `v2` vs `phase-09` `v1` model version naming.
  - Residual `ByteTrack / BoT-SORT` mentions in `project-context.md`, `prd.md`, `m2-tracking-rules.md` vs ADR-002 (`ByteTrack` only).
  - Historical metadata counts (`documentation-syntax-audit.md`, `final-project-audit.md`, `documentation-readability-audit.md`, `docs/readme.md`, `task-tracking.md`), `evaluation-plan.md` L200 ("six stressors" vs 5 listed), `testing-plan.md` seed credentials (`admin@college.edu` vs `admin` vs `chief_proctor`), Milestone 1 vs M8 naming, and RTSP fallback references.
