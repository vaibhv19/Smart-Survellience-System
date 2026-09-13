# Synopsis and Project Proposal Document Index

**Project Title:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Document ID:** `SYNOPSIS_DOCUMENT_INDEX.md`  
**Current Status:** Authoritative Documentation Submission Guide  
**Target Academic Level:** B.Tech Major Project Final-Year Submission  
**Team Role Assignments:**
- `M1` — AI / Detection Engineer
- `M2` — Tracking / Behavior / Rule Engine Engineer
- `M3` — Frontend / Dashboard Engineer
- `Vaibhav — M4`: Integration / Backend / System Engineer

---

## 1. Overview & Purpose

This guide identifies the primary and supporting project documentation packages prepared for institutional faculty review, B.Tech major project synopsis submission, project defense presentations, and technical viva examinations.

The documentation is organized so that faculty evaluators can gain a complete understanding of the project's motivation, technical architecture, and implementation strategy by reviewing the **Primary Synopsis Package**, with deeper engineering specifications available in the **Supporting Technical Package**.

---

## 2. Primary Synopsis Package (Mandatory Core)

These three documents form the self-contained core submission package for project synopsis evaluation, available in both version-controlled Markdown and share-ready PDF formats:

1. **Product Requirements Document**
   - Markdown Source: [PRD.md](PRD.md)
   - Share-Ready PDF: [PRD.pdf](pdf/PRD.pdf)  
   *Purpose:* Explains **WHAT** the project accomplishes and **WHY**. It articulates the campus safety problem statement, target users, non-punitive human-in-the-loop philosophy, 4 Core Evaluation Rules vs. 2 Secondary Stretch Rules, privacy safeguards, and overall academic success criteria.
2. **Technology Stack Specification**
   - Markdown Source: [TECH_STACK.md](TECH_STACK.md)
   - Share-Ready PDF: [TECH_STACK.pdf](pdf/TECH_STACK.pdf)  
   *Purpose:* Explains **WHICH** technologies were selected and justifies each choice for this project. Covers Ultralytics YOLOv8, ByteTrack, FastAPI, SQLite (WAL mode), React 18 + Vite, TailwindCSS, and testing harnesses (`pytest`, `vitest`).
3. **System Architecture Specification**
   - Markdown Source: [SYSTEM_ARCHITECTURE.md](SYSTEM_ARCHITECTURE.md)
   - Share-Ready PDF: [SYSTEM_ARCHITECTURE.pdf](pdf/SYSTEM_ARCHITECTURE.pdf)  
   *Purpose:* Explains **HOW** the components function together across the 7 architectural layers. Contains rendered visual flowcharts, the single-process threaded pipeline execution model, two-phase asynchronous evidence packaging (keyframe + MP4 clip), and data flow contracts.

---

## 3. Supporting Technical Specifications (Reference & Viva Defense)

For deep technical inquiries, code defense, or laboratory viva examinations, provide the following supporting specifications:

1. **[Database Schema Specification (`docs/02_TECHNICAL_SPECIFICATIONS/DATABASE_SCHEMA.md`)](../02_TECHNICAL_SPECIFICATIONS/DATABASE_SCHEMA.md)**  
   *Purpose:* Details relational data models, ER diagrams, foreign key relationships, Write-Ahead Logging (WAL) concurrency, and Alembic version-controlled schema migrations.
2. **[Backend API Specification (`docs/02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md`)](../02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md)**  
   *Purpose:* Documents all REST endpoints, WebSocket real-time broadcast payloads, JWT authentication, and HTTP 206 Partial Content byte-range video streaming contracts.
3. **[AI Tracking & Rules Specification (`docs/02_TECHNICAL_SPECIFICATIONS/AI_TRACKING_RULES_SPEC.md`)](../02_TECHNICAL_SPECIFICATIONS/AI_TRACKING_RULES_SPEC.md)**  
   *Purpose:* Formulates the spatio-temporal mathematical logic, normalized polygon containment tests, centroid trajectory buffers, and multi-frame temporal persistence state machines.
4. **[Testing Plan (`docs/05_TESTING_EVALUATION/TESTING_PLAN.md`)](../05_TESTING_EVALUATION/TESTING_PLAN.md)**  
   *Purpose:* Outlines the multi-tier testing strategy, including unit tests, mock pipeline integration tests, API verification, and synthetic failure injection.
5. **[Evaluation Plan (`docs/05_TESTING_EVALUATION/EVALUATION_PLAN.md`)](../05_TESTING_EVALUATION/EVALUATION_PLAN.md)**  
   *Purpose:* Defines the academic empirical benchmarking methodology, target metrics (mAP@50 $\ge 70\%$, FPS $\ge 15$, reduction in false alarms $> 80\%$), and hardware profiling protocols.

---

## 4. Governance & Decision Closure Reference

- **[Architectural Decision Records (`docs/06_TEAM_MANAGEMENT/TECHNICAL_DECISION_LOG.md`)](../06_TEAM_MANAGEMENT/TECHNICAL_DECISION_LOG.md):** Formal records (ADR-001 through ADR-009) explaining the engineering rationale and trade-offs behind each key architectural choice.
- **[Decision Closure Register (`docs/06_TEAM_MANAGEMENT/DECISION_CLOSURE_REGISTER.md`)](../06_TEAM_MANAGEMENT/DECISION_CLOSURE_REGISTER.md):** Complete 28-item decision audit cataloguing confirmed baselines, operational benchmarking checkpoints, and non-blocking Phase 2 roadmap extensions.
