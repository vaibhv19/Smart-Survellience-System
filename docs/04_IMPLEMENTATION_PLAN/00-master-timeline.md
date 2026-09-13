# Master Implementation Timeline & Synchronization Plan

**Project:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions
**Horizon:** 12-Week Academic Semester
**Integration Lead:** Vaibhav — M4: Integration / Backend / System Engineer

---

## 1. Strategy

This document coordinates all four engineering tracks:
- **M1:** AI / Detection (9 Phases)
- **M2:** Tracking / Rules (14 Phases)
- **M3:** Frontend / Dashboard (16 Phases)
- **M4:** Integration / Backend — Vaibhav (17 Phases)

### 1.1 "Walking Skeleton" Principle

Build a **complete vertical slice (Restricted-Area Entry)** by Week 5, proving the full pipeline before expanding rules:

```
Campus Recorded Video (.mp4)
       │
       ▼ (M1: Frame Ingestion & YOLO Person Detection)
DetectionBatch [Contract 1]
       │
       ▼ (M2: ByteTrack Tracker & Restricted-Zone Rule)
PotentialViolationPayload [Contract 5]
       │
       ▼ (M4: Cooldown, SQLite Persistence & Evidence Clipping)
REST APIs & WebSockets (/ws/alerts) [Contract 6 & 7]
       │
       ▼ (M3: React Dashboard & Evidence Review Player)
Proctor Adjudication (CONFIRMED / DISMISSED) [Contract 8]
```

### 1.2 Non-Punitive Terminology
AI events are always **"Potential Violations"** (`review_status = "PENDING_REVIEW"`). Only a human administrator can transition an incident to `CONFIRMED` or `DISMISSED`.

---

## 2. Integration Milestones (M0–M11)

| ID | Week | Title | Who | Gate Criteria |
|---|---|---|---|---|
| **M0** | 1 | Foundation & Contract Freeze | All | Repos initialized; contracts locked; `mock_detection_generator()` and `generate_mock_violation()` passing schema tests |
| **M1** | 2 | Detection Baseline | M1 | Pretrained YOLOv8 yields person boxes in [0.0, 1.0] on sample video |
| **M2** | 2 | Tracking Baseline | M2 | ByteTrack produces consistent track IDs over 300 mock frames |
| **M3** | 3 | AI → Tracking Integration | M1, M2 | Live DetectionAdapter → M2 in-memory; zero tensor leakage; ≥15 FPS |
| **M4** | 3 | Restricted-Zone Rule | M2 | PIP + dwell accumulator flags entity in polygon after 2.0s |
| **M5** | 4 | Backend Event Integration | M2, M4 | M4 receives Contract 5 event, validates, enforces 30s cooldown, writes to DB |
| **M6** | 4 | Evidence & Persistence | M4 | JPEG keyframe + 10s MP4 clip with byte-range streaming |
| **M7** | 4 | Dashboard WebSocket | M3, M4 | `NEW_INCIDENT` alert renders in M3 without browser refresh |
| **M8** | **5** | **First Complete Vertical Slice** | **All** | **corridor_test_01.mp4 → M1 → M2 → M4 → M3; proctor reviews & confirms** |
| **M9** | 6–8 | Core Rule Expansion (4 Rules) | All | Custom YOLO fine-tuned; all 4 core rules integrated |
| **M10** | 9–10 | Full Pipeline Convergence | All | `pipeline_runner.py` multi-camera; ≥80% test coverage |
| **M11** | 11–12 | Demo-Ready Build & Defense | All | 60-min stress test; report; viva slides |

---

## 3. Stage-by-Stage Schedule

```
Week 1      Week 2-3      Week 4-5        Week 6-8          Week 9-10         Week 11-12
[Stage 0] ─▶ [Stage 1-2] ─▶ [Stage 3]   ─▶ [Stage 4]     ─▶ [Stage 5-6]    ─▶ [Stage 7-8]
Setup &      Baselines &   VERTICAL        CORE RULE        Convergence &     Optimization
Contracts    AI-Tracker    SLICE 1 (M8)    EXPANSION (M9)   Stress Testing    & Final Viva
```

### Stage 0: Foundation (Week 1)
- **M1:** [Phase 01](M1_AI_DETECTION/phase-01-setup-and-reproducibility.md) — PyTorch/CUDA setup, dataset hierarchy, seeds.
- **M2:** [Phase 01](M2_TRACKING_RULES/phase-01-setup-and-detection-adapter.md) — Tracking env, coordinate validator, detection adapter.
- **M3:** [Phase 01](M3_FRONTEND/phase-01-frontend-setup-and-reproducibility.md) — React 18, Vite, TailwindCSS, `mockApi.ts`.
- **M4:** [Phase 01](M4_INTEGRATION_BACKEND/phase-01-repository-and-system-setup.md), [Phase 02](M4_INTEGRATION_BACKEND/phase-02-backend-application-foundation.md), [Phase 03](M4_INTEGRATION_BACKEND/phase-03-database-implementation.md) — Monorepo, FastAPI skeleton, SQLAlchemy + SQLite WAL.
- **Milestone:** M0 (Contract Freeze).

---

### Stage 1: Module Foundations (Week 2)
- **M1:** [Phase 02](M1_AI_DETECTION/phase-02-dataset-preparation.md) (dataset curation), [Phase 03](M1_AI_DETECTION/phase-03-baseline-yolo-detector.md) (pretrained YOLOv8 baseline).
- **M2:** [Phase 02](M2_TRACKING_RULES/phase-02-multi-object-tracking.md) (ByteTrack), [Phase 03](M2_TRACKING_RULES/phase-03-track-history-and-association.md) (trajectory buffer), [Phase 04](M2_TRACKING_RULES/phase-04-spatial-temporal-features.md) (PIP + tripwire).
- **M3:** [Phase 02](M3_FRONTEND/phase-02-ui-structure-and-design-system.md) (AppShell, design system), [Phase 03](M3_FRONTEND/phase-03-authentication-and-role-aware-ui.md) (login, JWT, AuthContext).
- **M4:** [Phase 04](M4_INTEGRATION_BACKEND/phase-04-api-layer-and-data-access.md) (CRUD, pagination), [Phase 05](M4_INTEGRATION_BACKEND/phase-05-authentication-and-rbac.md) (JWT, bcrypt), [Phase 06](M4_INTEGRATION_BACKEND/phase-06-camera-configuration-and-management.md) (cameras).
- **Milestones:** M1 (Detection Baseline), M2 (Tracking Baseline).

---

### Stage 2: Core Pipeline Integration (Week 3)
- **M1:** [Phase 04](M1_AI_DETECTION/phase-04-detection-inference-pipeline.md) (inference pipeline), [Phase 07](M1_AI_DETECTION/phase-07-detection-output-and-m2-handoff.md) (Contract 1 adapter).
- **M2:** [Phase 05](M2_TRACKING_RULES/phase-05-restricted-zone-rule.md) (Restricted-Area rule with dwell ≥2.0s).
- **M3:** [Phase 04](M3_FRONTEND/phase-04-main-dashboard.md) (KPI cards, alert toasts), [Phase 05](M3_FRONTEND/phase-05-live-monitoring.md) (camera grid).
- **M4:** [Phase 07](M4_INTEGRATION_BACKEND/phase-07-video-ingestion-and-pipeline-orchestration.md) (video reader), [Phase 08](M4_INTEGRATION_BACKEND/phase-08-violation-event-integration.md) (event ingestion + cooldown), [Phase 09](M4_INTEGRATION_BACKEND/phase-09-evidence-storage-and-retrieval.md) (evidence clipping).
- **Milestones:** M3, M4.

---

### Stage 3: First Vertical Slice (Weeks 4–5)
- **M1:** Person detection on `corridor_test_01.mp4`.
- **M2:** [Phase 06](M2_TRACKING_RULES/phase-06-first-end-to-end-rule-integration.md) (full rule pipeline integration).
- **M4:** [Phase 12](M4_INTEGRATION_BACKEND/phase-12-m1-m2-backend-integration.md), [Phase 13](M4_INTEGRATION_BACKEND/phase-13-m3-frontend-integration.md) (M1/M2/M3 backend integration).
- **M3:** [Phase 06](M3_FRONTEND/phase-06-violation-history.md) (violation table), [Phase 07](M3_FRONTEND/phase-07-violation-details-and-evidence-viewer.md) (evidence viewer), [Phase 08](M3_FRONTEND/phase-08-human-review-workflow.md) (review workflow).
- **Milestone:** **M8 — First Complete Vertical Slice.**
  Gate: `corridor_test_01.mp4` processes M1→M2→M4→M3; incident appears within 3.0s; 10s clip plays; proctor submits `CONFIRMED` with audit log.

---

### Stage 4: Core Rule Expansion (Weeks 6–8)
- **M1:** [Phase 05](M1_AI_DETECTION/phase-05-custom-model-training.md) (custom training), [Phase 06](M1_AI_DETECTION/phase-06-model-evaluation.md) (mAP evaluation), [Phase 08](M1_AI_DETECTION/phase-08-model-improvement.md) (hard negatives, augmentation).
- **M2:** [Phase 07](M2_TRACKING_RULES/phase-07-helmet-rule.md) (Helmet), [Phase 08](M2_TRACKING_RULES/phase-08-smoking-rule.md) (Smoking), [Phase 09](M2_TRACKING_RULES/phase-09-no-parking-rule.md) (No-Parking), [Phase 12](M2_TRACKING_RULES/phase-12-configurable-rule-engine.md) (unified rule orchestrator).
- **M3:** [Phase 09](M3_FRONTEND/phase-09-analytics-and-statistics.md) (analytics), [Phase 10](M3_FRONTEND/phase-10-rule-configuration-ui.md) (zone editor canvas), [Phase 11](M3_FRONTEND/phase-11-camera-management-ui.md) (camera management).
- **M4:** [Phase 10](M4_INTEGRATION_BACKEND/phase-10-rule-configuration-backend.md) (rule config APIs), [Phase 11](M4_INTEGRATION_BACKEND/phase-11-statistics-and-dashboard-apis.md) (statistics APIs).
- **Milestone:** M9 (All 4 Core Rules Completed).

---

### Stage 5: Full Pipeline Convergence (Weeks 9–10)
- **M4:** [Phase 14](M4_INTEGRATION_BACKEND/phase-14-end-to-end-pipeline-integration.md) — Assembling `pipeline_runner.py`.
- **M2:** [Phase 14](M2_TRACKING_RULES/phase-14-m2-final-handoff.md) — Rule engine packaging and handoff.
- **M3:** [Phase 12](M3_FRONTEND/phase-12-backend-api-integration.md) (switch to live backend), [Phase 13](M3_FRONTEND/phase-13-frontend-error-loading-and-empty-states.md) (error handling, reconnect).

---

### Stage 6: Comprehensive Testing (Week 10)
- **M1:** [Phase 06](M1_AI_DETECTION/phase-06-model-evaluation.md) — mAP ≥70%, PR curves, latency.
- **M2:** [Phase 13](M2_TRACKING_RULES/phase-13-rule-testing-and-regression.md) — Regression, FP stress tests, MOTA.
- **M3:** [Phase 15](M3_FRONTEND/phase-15-frontend-testing-and-regression.md) — Vitest + Playwright.
- **M4:** [Phase 15](M4_INTEGRATION_BACKEND/phase-15-system-testing-and-regression.md) — Full pytest suite + 60-min soak test.
- **Milestone:** M10.

---

### Stage 7: Optimization & Deployment (Week 11)
- **M1:** [Phase 09](M1_AI_DETECTION/phase-09-optimization-and-packaging.md) — ONNX/TensorRT, FP16, target ≥20 FPS.
- **M3:** [Phase 14](M3_FRONTEND/phase-14-responsive-accessibility-and-usability.md) (accessibility), [Phase 16](M3_FRONTEND/phase-16-m3-final-handoff.md) (production build).
- **M4:** [Phase 16](M4_INTEGRATION_BACKEND/phase-16-deployment-and-demo-setup.md) (Docker compose), [Phase 17](M4_INTEGRATION_BACKEND/phase-17-m4-final-handoff.md) (final handoff).

---

### Stage 8: Demo & Viva Defense (Week 12)
- All members collate metrics (mAP, tracking accuracy, FPS, latency) into the project report.
- Prepare 30-second pre-rendered evidence reels for all 4 rules as backup.
- Rehearse live demo: trigger violation → WebSocket alert → scrub video → proctor review.
- **Milestone:** M11.

---

## 4. Cross-Track Dependency Matrix

| Upstream | Downstream | Contract | Artifact | When Available | Decoupled Fallback |
|---|---|---|---|---|---|
| M1 Phase 07 | M2 Phase 01 | Contract 1: `DetectionBatch` | `DetectionAdapter` | W2 (pretrained) / W6 (custom) | `mock_detection_generator()` |
| M2 Phase 05–06 | M4 Phase 08 | Contract 5: `PotentialViolationPayload` | Event queue | W3 (standalone) / W5 (slice 1) | `generate_mock_violation()` |
| M4 Phase 04, 08, 09 | M3 Phase 06–07 | Contract 6 & 7: REST, WS, HTTP 206 | FastAPI server | W4 (core) / W8 (complete) | `mockApi.ts` |
| M3 Phase 08 | M4 Phase 04 | Contract 8: Review Request | `PATCH /review` | W4 | Swagger UI / Postman |
| M3 Phase 10 | M4 Phase 10 | Zone Config | `POST /rules/zones` | W7 | Direct DB SQL seeding |
| M4 Phase 10 | M2 Phase 12 | Dynamic Rule Config | `RuleEngineConfig` | W7 | Static `rules_config.json` |
| M1 Phase 05 | M4 Phase 14 | Model Weights | `best.pt` | W7 | Standard `yolov8n.pt` |

---

## 5. Critical Path for Milestone 1

```
[M0: Contract Freeze (W1)]
       │
       ├──────────────────────────────────────────┐
       ▼                                          ▼
[M1: Baseline YOLO (W2)]                  [M2: ByteTrack Engine (W2)]
       │                                          │
       ▼                                          │
[M1: Detection Adapter (W3)]                      │
       │                                          │
       └───────────────────┬──────────────────────┘
                           ▼
               [M2: Restricted-Zone Rule (W3)]
                           │
       ┌───────────────────┴──────────────────────┐
       ▼                                          ▼
[M4: Database & Schema (W1-2)]             [M3: AppShell (W2)]
       ▼                                          │
[M4: Ingestion & Cooldown (W3-4)]                 │
       ▼                                          │
[M4: Evidence Clipping (W4)]                      │
       └───────────────────┬──────────────────────┘
                           ▼
               [M3: Alert & Review UI (W4)]
                           ▼
          =======================================
          MILESTONE 1: VERTICAL SLICE 1 (W5)
          =======================================
```

Milestone 1 does **NOT** depend on custom model training, secondary rules, zone canvas editor, or live RTSP.

---

## 6. Cross-Track Risks

| Risk | Impact | Severity | Mitigation |
|---|---|---|---|
| M1 custom dataset delay | Can't detect helmets/smoking | High | Milestone 1 uses COCO `person`; pipeline integrates while M1 fine-tunes |
| M2 identity switches in crowds | Track fragmentation, premature rules | Medium | Spatial dwell fallback with centroid voting filters |
| M4 transcoding latency on laptops | Video clip delayed >10s | Medium | Two-phase evidence: keyframe instant, clip transcodes async with `ultrafast` preset |
| Live RTSP unavailability | No live feed during viva | High | Recorded MP4 is the primary medium; RTSP is optional |
| Frontend-backend schema drift | M3 fails to render M4 responses | High | Both derive from Pydantic schemas; automated fixture tests |

---

## 7. Track Phase Summary

| Track | Phases | Directory | Key Handoffs |
|---|:---:|---|---|
| **M1** | 9 | [M1_AI_DETECTION/](M1_AI_DETECTION/) | Baseline (P03), Pipeline (P04), Custom Training (P05), Contract 1 (P07), ONNX (P09) |
| **M2** | 14 | [M2_TRACKING_RULES/](M2_TRACKING_RULES/) | Adapter (P01), ByteTrack (P02), PIP (P04), Zone Rule (P05), Core Rules (P07–P09) |
| **M3** | 16 | [M3_FRONTEND/](M3_FRONTEND/) | Mocks (P01), Design (P02), Auth (P03), Dashboard (P04), Evidence (P07), Canvas (P10) |
| **M4** | 17 | [M4_INTEGRATION_BACKEND/](M4_INTEGRATION_BACKEND/) | FastAPI (P02), SQLite (P03), Auth (P05), Events (P08), Evidence (P09), E2E (P12–14), Docker (P16) |
