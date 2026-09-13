# Knowledge Sharing & Viva Defense Preparation

**Integration Lead:** Vaibhav — M4

---

## The Viva Challenge

Examiners evaluate two dimensions:
1. **System-Wide Literacy** — Every member explains the complete architecture and dataflow.
2. **Individual Module Mastery** — Each engineer demonstrates deep expertise in their own code.

> A common failure: examiner asks the frontend engineer how YOLO works, and they say "That was my teammate's job." **This is unacceptable.**

---

## Universal Foundation (All Members Must Know)

Every team member must fluently explain:

| Topic | Key Points |
|---|---|
| **7-Tier Pipeline** | Acquisition → Processing → Detection → Tracking → Rules → Persistence → UI |
| **4 Core Violations** | Smoking, Helmet Violation, Restricted-Area Entry, No-Parking |
| **Contract-Driven Design** | Pydantic schemas, normalized coords [0.0, 1.0], `DetectionBatch`, `PotentialViolationPayload` |
| **Evidence Lifecycle** | Phase 1: WebSocket + JPEG keyframe; Phase 2: Async FFmpeg H.264 clip |
| **Human Review** | All detections are PENDING_REVIEW → human confirms/dismisses → audit log |
| **Technology Stack** | YOLOv8, ByteTrack, FastAPI, SQLite WAL, React 18, Vite |

---

## Individual Deep-Dive Topics

### M1 (AI / Detection)
- YOLO architecture, transfer learning, mAP metrics
- Dataset curation, leakage prevention, annotation guidelines
- Letterboxing, coordinate normalization, confidence thresholds
- ONNX export, FP16 inference optimization

### M2 (Tracking / Rules)
- ByteTrack algorithm, Kalman filter 8-state vector
- Track lifecycle (TENTATIVE → CONFIRMED → LOST → DELETED)
- Rule implementations: PIP, dwell timers, M-of-N, association strategies
- `BaseRule` abstraction and `RuleEngine` orchestrator

### M3 (Frontend)
- React 18 component architecture, hooks, context
- WebSocket integration and auto-reconnection
- Canvas zone editor with coordinate normalization
- Evidence video player with HTTP 206 byte-range scrubbing

### M4 (Backend / Integration)
- FastAPI dependency injection, SQLAlchemy ORM
- SQLite WAL mode, concurrent access patterns
- FFmpeg CLI flags (`-movflags +faststart`, `ultrafast` preset)
- Pipeline runner assembly and thread-safe event queue

---

## Knowledge Transfer Schedule

| Week | Activity |
|---|---|
| 6 | Each member presents 15-min "How My Module Works" talk |
| 8 | Cross-team code walkthroughs (read and comment on another track's code) |
| 10 | Mock viva: each member answers questions about ALL tracks |
| 11 | Final defense preparation with Q&A drills |

---

## References
- [System Architecture](../01_PROJECT_PLANNING/system-architecture.md)
- [Team Responsibilities](../03_WORK_SPLIT/team-responsibility.md)
- [Technical Decision Log](technical-decision-log.md)
