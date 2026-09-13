# Architectural Decision Records (ADR Log)

**Integration Lead:** Vaibhav — M4

---

## Decision Process

```
Identify Need → Identify Stakeholders → Research Alternatives → Consensus Sync → Record ADR → Update Docs → Implement
```

> [!IMPORTANT]
> Vaibhav coordinates architecture alignment but does **not** have unilateral veto power. Module owners hold primary authority over tools and algorithms internal to their domains.

---

## ADR-001: YOLOv8 as Primary Detection Architecture

| Field | Value |
|---|---|
| **Status** | Accepted |
| **Affected** | M1 (owner), M2, M4 |
| **Decision** | Ultralytics YOLOv8 (`yolov8n` baseline, `yolov8s` fine-tuned) |

**Why:** Real-time multi-class detection needed on student laptops.

| Alternative | Rejection Reason |
|---|---|
| Faster R-CNN | >90ms/frame, impossible for real-time |
| YOLOv5 | Lacks anchor-free split-head improvements |
| SSD-MobileNet | Poor small-object recall on smoking/helmet |

**Impact:** ≤25ms inference on RTX laptops; native ONNX export.

---

## ADR-002: ByteTrack over DeepSORT

| Field | Value |
|---|---|
| **Status** | Accepted |
| **Affected** | M2 (owner), M1, M4 |
| **Decision** | ByteTrack with 8-state Kalman + dual-threshold IoU matching |

| Alternative | Rejection Reason |
|---|---|
| DeepSORT | Requires Re-ID network: +15ms latency, +1.5GB VRAM |
| Centroid Tracker | Fails when students cross paths |
| BoT-SORT | Camera motion compensation unnecessary for fixed CCTV |

**Impact:** >60 FPS on CPU; no GPU memory contention with M1.

---

## ADR-003: SQLite WAL Mode

| Field | Value |
|---|---|
| **Status** | Accepted |
| **Affected** | M4 (owner), M3 |
| **Decision** | SQLite + WAL mode + SQLAlchemy 2.0 ORM |

| Alternative | Rejection Reason |
|---|---|
| PostgreSQL | Setup friction for evaluators lacking Docker |
| MongoDB | No ACID transactions or FK constraints for audit trails |

**Impact:** Zero-setup single `.db` file; unlimited concurrent readers; 100% PostgreSQL compatible via `DATABASE_URL` switch.

---

## ADR-004: Two-Phase Evidence Delivery

| Field | Value |
|---|---|
| **Status** | Accepted |
| **Affected** | M4 (owner), M3 |
| **Decision** | Phase 1: Instant JPEG keyframe (≤150ms) + WS alert. Phase 2: Async FFmpeg H.264 clip → `CLIP_READY`. |

| Alternative | Rejection Reason |
|---|---|
| Synchronous encoding | 5s delay before alert — violates sub-second requirement |
| HLS/WebRTC | Complex NVR infrastructure, impractical for student project |

**Impact:** Sub-second dashboard awareness; graceful skeleton loader until clip ready.

---

## ADR-005: Non-Punitive Educational Framing

| Field | Value |
|---|---|
| **Status** | Accepted |
| **Affected** | All (M1, M2, M3, M4) |
| **Decision** | Events are "Potential Violations" with `PENDING_REVIEW`. Human proctors confirm/dismiss. No facial recognition. |

**Impact:** Protects students from algorithmic false accusations; creates auditable human-in-the-loop workflow.

---

## ADR-006: React 18 + Vite + TailwindCSS

| Field | Value |
|---|---|
| **Status** | Accepted |
| **Affected** | M3 (owner), M4 |
| **Decision** | SPA with React 18, TypeScript, Vite, TailwindCSS |

| Alternative | Rejection Reason |
|---|---|
| Next.js SSR | Unnecessary complexity for internal dashboard |
| Streamlit/Gradio | No fine-grained DOM control for canvas/video |
| Vanilla JS | High maintenance, no reactive state management |

---

## ADR-007: Image-Space Pixel Velocity

| Field | Value |
|---|---|
| **Status** | Accepted |
| **Affected** | M2 (owner), M1, M4 |
| **Decision** | Measure movement via smoothed 2D pixel-centroid displacement over time. No claims of real-world metric speed. |

| Alternative | Rejection Reason |
|---|---|
| Homography-based | Requires manual ground-plane calibration per camera |
| Optical Flow | >40ms/frame, impractical alongside YOLO+ByteTrack |

---

## ADR-008: Normalized Coordinates [0.0, 1.0]

| Field | Value |
|---|---|
| **Status** | Accepted |
| **Affected** | All (M1, M2, M3, M4) |
| **Decision** | All bounding boxes, polygon vertices, and tripwires use normalized [0.0, 1.0] coordinates. $x_{\text{norm}} = x_{\text{px}} / W_{\text{frame}}$ |

**Impact:** Polygons drawn on 800×450 preview apply to 1920×1080 streams without recalculation.

---

## ADR-009: Typed Mock Harness for Parallel Development

| Field | Value |
|---|---|
| **Status** | Accepted |
| **Affected** | All (M1, M2, M3, M4) |
| **Decision** | Each upstream module provides typed mock generators from Day 1: M1→`mock_detection_generator()`, M2→`generate_mock_violation()`, M4→`mockApi.ts`. |

**Impact:** All 4 tracks develop simultaneously from Day 1; eliminates waterfall blocking.

---

## ADR-010: Four Core Violations Scope

| Field | Value |
|---|---|
| **Status** | Accepted |
| **Affected** | All (M1, M2, M3, M4) |
| **Decision** | Core scope frozen to exactly 4 violations: Smoking (HIGH), Helmet Violation (HIGH), Restricted-Area Entry (MEDIUM), No-Parking (LOW/MEDIUM). Phone usage and crowd gathering decommissioned to optional extensions. |

---

## References
- [System Architecture](../01_PROJECT_PLANNING/system-architecture.md)
- [Tech Stack](../01_PROJECT_PLANNING/tech-stack.md)
- [Module Interface Contract](../02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md)
