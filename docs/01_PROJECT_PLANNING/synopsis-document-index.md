# Synopsis & Project Proposal Document Index

**Project:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions
**Level:** B.Tech Major Project Final-Year Submission
**Team:** M1 (AI/Detection), M2 (Tracking/Rules), M3 (Frontend), M4 — Vaibhav (Integration/Backend)

---

## 1. Purpose

This guide lists the documents prepared for faculty review, synopsis submission, project defense, and viva examinations.

Faculty evaluators can understand the full project by reading the **Primary Synopsis Package**. The **Supporting Technical Package** provides deeper engineering detail for code defense and viva.

---

## 2. Primary Synopsis Package (Core Submission)

These three documents form the self-contained submission package (available as Markdown and PDF):

1. **Product Requirements Document**
   - Source: [prd.md](prd.md) | PDF: [prd.pdf](pdf/prd.pdf)
   - Explains **WHAT** the project does and **WHY**. Covers the campus safety problem, target users, human-in-the-loop philosophy, 4 core rules (Smoking, Helmet Violation, Restricted-Area Entry, No-Parking), privacy safeguards, and success criteria.

2. **Technology Stack Specification**
   - Source: [tech-stack.md](tech-stack.md) | PDF: [tech-stack.pdf](pdf/tech-stack.pdf)
   - Explains **WHICH** technologies were selected and why. Covers YOLOv8, ByteTrack, FastAPI, SQLite WAL, React 18 + Vite, TailwindCSS, and testing tools (`pytest`, `vitest`).

3. **System Architecture Specification**
   - Source: [system-architecture.md](system-architecture.md) | PDF: [system-architecture.pdf](pdf/system-architecture.pdf)
   - Explains **HOW** the components work together across the 7 architectural layers. Includes visual flowcharts, the single-process pipeline execution model, two-phase evidence packaging (keyframe + MP4 clip), and data flow contracts.

---

## 3. Supporting Technical Specifications (For Viva & Code Defense)

For deeper technical questions:

1. **[Database Schema](../02_TECHNICAL_SPECIFICATIONS/database-schema.md)** — Relational data models, ER diagrams, foreign keys, WAL concurrency, Alembic migrations.

2. **[Backend API Spec](../02_TECHNICAL_SPECIFICATIONS/backend-api-spec.md)** — REST endpoints, WebSocket payloads, JWT auth, HTTP 206 byte-range video streaming.

3. **[AI Tracking & Rules Spec](../02_TECHNICAL_SPECIFICATIONS/ai-tracking-rules-spec.md)** — Spatial/temporal rule logic, polygon containment tests, trajectory buffers, multi-frame persistence state machines.

4. **[Testing Plan](../05_TESTING_EVALUATION/testing-plan.md)** — Multi-tier testing: unit tests, mock pipeline integration, API verification, failure injection.

5. **[Evaluation Plan](../05_TESTING_EVALUATION/evaluation-plan.md)** — Academic benchmarking methodology, target metrics (mAP@50 ≥70%, FPS ≥15, false alarm reduction >80%), and hardware profiling.

---

## 4. Governance & Decision References

- **[Architecture Decision Records](../06_TEAM_MANAGEMENT/technical-decision-log.md)** — ADR-001 through ADR-009 explaining engineering rationale and trade-offs.
- **[Decision Closure Register](../06_TEAM_MANAGEMENT/decision-closure-register.md)** — 28-item audit of confirmed baselines, benchmarking checkpoints, and Phase 2 roadmap items.
