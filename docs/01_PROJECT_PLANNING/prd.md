# Product Requirements Document (PRD)

> [!NOTE]
> Solo demo build, see [DEMO_SCOPE.md](../DEMO_SCOPE.md). Sections below describe the full-scope design; deferred items are marked [DEFERRED].

**Project:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions
**Level:** B.Tech Final-Year Major Project
**Integration Lead:** Vaibhav — M4: Integration / Backend / System Engineer
**Parent Reference:** [project-context.md](../project-context.md)

---

## 1. Project Overview

This system is an automated video analytics solution that helps campus security teams enforce safety rules. It monitors surveillance camera footage, detects potential rule violations, and notifies authorized administrators through a web dashboard.

Educational campuses have many areas to monitor — buildings, labs, corridors, parking lots, and entry gates — often covered by dozens of cameras. Manual monitoring is ineffective because human attention drops significantly after 20 minutes. This system adds an AI-powered layer that continuously watches for violations and packages evidence for human review.

---

## 2. Problem Statement

1. **Manual surveillance fails at scale** — Security staff can't watch dozens of video streams at once. Attention degrades fast.
2. **Violations are caught too late** — Smoking in prohibited areas, riding without helmets, unauthorized zone entry, or blocking emergency lanes are typically discovered only after an incident escalates or through slow manual log searches.
3. **No objective evidence** — When disciplinary reviews happen, administrators often lack clear visual proof (timestamps, trajectory traces, context clips), leading to disputes.
4. **Commercial solutions don't fit** — Enterprise surveillance platforms are too expensive and poorly suited to university-specific policy enforcement.

---

## 3. Motivation

1. **Campus Safety** — Quickly identify prohibited smoking, helmet violations, unauthorized zone entry, and parking obstructions to prevent accidents and enforce policies.
2. **Objective Evidence** — Automate the collection of pre/post-incident video snippets and bounding box trajectories, eliminating manual searching and human bias.
3. **Engineering Value** — Integrating deep learning detection, multi-object tracking, and rule reasoning into a full web application makes a strong computer vision + software engineering capstone.
4. **Responsible Technology** — Demonstrate that automated surveillance can prioritize privacy (anonymous tracking, no facial recognition) and ethical governance (human-in-the-loop review).

---

## 4. Target Environment

- **Corridors, Restrooms & Academic Zones** — Detecting smoking in tobacco-free areas.
- **Campus Roadways & Vehicular Gates** — Identifying motorcycle riders without helmets.
- **Restricted Facilities & Labs** — Enforcing zone boundaries (server rooms, chemical storage, staff-only areas).
- **Driveways, Fire Lanes & Entry Foyers** — Detecting unauthorized parking in no-parking zones.

---

## 5. Target Users

| User | Role | Primary Needs |
|---|---|---|
| **Security Operator** | On-duty security personnel | Real-time/playback alert feeds, highlighted bounding boxes, notifications, quick triage (Acknowledge/Dismiss) |
| **Chief Proctor / Dean** | Senior administrative authority | Review incident packets, filter by rule/date/camera, inspect evidence clips, confirm or close cases |
| **System Administrator** | IT/security systems manager | Configure cameras, define virtual zones, manage user accounts/RBAC, monitor system throughput |

---

## 6. Project Goals

1. **Automate violation detection** — Reliably detect campus safety violations from video without continuous human monitoring.
2. **Enforce human-in-the-loop** — Every detected event is a *potential* violation requiring explicit human review.
3. **Package evidence** — Automatically generate incident packets (annotated keyframes, trajectory summaries, video clips) for quick auditing.
4. **Maintain reliability** — Maximize detection sensitivity while minimizing false alarms through multi-frame temporal persistence and spatial logic.
5. **Preserve privacy** — Track entities using anonymous IDs, never facial recognition.

---

## 7. Specific Objectives

- [ ] Ingest pre-recorded campus video files (`.mp4`, `.avi`).
- [ ] Detect target classes: `person`, `helmet`, `motorcycle`, `vehicle`, and smoking visual cues.
- [ ] Maintain consistent identity tracks across frames using persistent tracking IDs.
- [ ] Implement rules for the 4 core violations: Smoking, Helmet Violation, Restricted-Area Entry, and No-Parking.
- [ ] Generate evidence packets: timestamped metadata, annotated keyframes, and playable video clips.
- [ ] Provide an intuitive web dashboard for reviewing incidents, filtering records, and updating status (`Pending Review`, `Confirmed`, `Dismissed`).
- [ ] Deliver a complete "walking skeleton" rule (video → dashboard review) early in development.

---

## 8. Use Cases

### UC-01: Restricted-Area Entry Review
- **Actor:** Chief Proctor / Security Operator
- **Setup:** A virtual polygon is configured over the "Server Room" area.
- **Flow:**
  1. A person enters the restricted zone outside authorized hours.
  2. The system tracks them and checks spatial containment across frames.
  3. When dwell time exceeds the threshold ($\ge 2.0\text{s}$), a potential violation is triggered.
  4. An evidence packet (keyframes + video clip) is stored and pushed to the dashboard.
  5. The operator reviews the clip and marks it as `Confirmed Violation` with a note.

### UC-02: Smoking Violation in Prohibited Zone
- **Actor:** Campus Security / Floor Proctor
- **Setup:** Camera covers a designated non-smoking area.
- **Flow:**
  1. A person smokes in a prohibited area.
  2. The system detects the person and smoking cues, maintaining association across frames.
  3. When persistence is satisfied ($\ge 3.0\text{s}$), a potential violation is created.
  4. The proctor reviews keyframe and clip to confirm genuine smoking vs. false trigger (eating, touching face).

### UC-03: Helmet Violation
- **Actor:** Campus Security In-charge
- **Setup:** Camera covers the main vehicular entrance or internal road.
- **Flow:**
  1. A motorcycle rider enters campus without a helmet.
  2. The system detects `motorcycle` and `person`, associates the rider with the vehicle, and confirms helmet absence ($\ge 1.0\text{s}$).
  3. A potential violation is logged with a snapshot showing the unhelmeted rider.
  4. The administrator reviews the evidence clip.

### UC-04: No-Parking Violation
- **Actor:** Campus Traffic / Facility In-charge
- **Setup:** A no-parking polygon is drawn over an emergency driveway or fire exit.
- **Flow:**
  1. A vehicle or motorcycle enters and stays stationary in the no-parking zone.
  2. The system tracks the vehicle, verifies it's inside the polygon, and accumulates stationary dwell time.
  3. When dwell exceeds the threshold ($\ge 5.0\text{s}$), a potential violation is emitted.
  4. The parking coordinator confirms the obstruction and dispatches security.

---

## 9. Functional Requirements

### Ingestion & Preprocessing
- **FR-01:** Accept standard pre-recorded video files (`.mp4`, `.avi`, H.264).
- **FR-02:** Allow users to select and upload specific video files for analysis.

### Detection & Tracking
- **FR-03:** Detect target classes within video frames: `person`, `helmet`, `motorcycle`, `vehicle`, and smoking cues.
- **FR-04:** Assign unique, temporary track IDs to detected objects and maintain continuity across occlusions.
- **FR-05:** Support entity association (smoking cue → person, helmet → motorcycle rider, vehicle → parking zone).

### Rule Processing & Alerts
- **FR-06:** Support operator-defined virtual zones (polygons for restricted areas and no-parking).
- **FR-07:** Require temporal persistence (sustained across configurable time/frame windows) before generating alerts.
- **FR-08:** Emit structured violation events containing timestamp, camera ID, rule type, confidence score, track ID, and spatial coordinates for the 4 core rules.

### Evidence Management
- **FR-09:** Automatically extract and store annotated keyframes showing bounding boxes and track paths at violation peak.
- **FR-10:** Generate short video clips (pre-roll + post-roll around trigger timestamp) for each incident.

### Dashboard & Triage
- **FR-11:** Display a real-time feed of all potential violations (table + card views).
- **FR-12:** Provide incident detail view with metadata, annotated keyframes, and embedded video player.
- **FR-13:** Allow administrators to update status (`Pending Review`, `Confirmed`, `Dismissed`) and add review notes.
- **FR-14:** Enable filtering by rule type, date range, status, and camera location.

---

## 10. Non-Functional Requirements

### Performance
- **NFR-01:** Processes recorded video offline on CPU; all timing uses video PTS so processing speed does not affect rule correctness. Report measured processing FPS in the README.
- **NFR-02:** Incident record and keyframe visible on dashboard within `<= 3.0` seconds measured from event trigger to dashboard display (not from video time).
- **NFR-03:** Evidence video clips available for playback within ≤10 seconds of trigger.

### Usability
- **NFR-04:** Web dashboard requiring zero desktop software installation.
- **NFR-05:** Bounding boxes, zone overlays, and track IDs must use distinguishable, color-coded styling.

### Reliability
- **NFR-06:** No incident record created without valid evidence files (keyframe/clip).
- **NFR-07:** Frame drops or decoding issues must not crash the pipeline; tracking handles intermittent misses gracefully.

### Security & Privacy
- **NFR-08:** Dashboard, video feeds, and evidence protected by authenticated login.
- **NFR-09:** No facial embeddings, biometric markers, or student identity linkages stored.

---

## 11. Core System Capabilities

1. **Multi-Class Detection** — Simultaneous multi-target detection optimized for campus environments.
2. **Persistent Tracking** — Continuous trajectory maintenance with occlusion recovery.
3. **Stateful Rule Engine** — Time-and-location-based rule evaluation preventing instant false alarms.
4. **Automated Evidence** — Localized visual proof (keyframes + contextual video clips) generated automatically.
5. **Human-in-the-Loop Triage** — Centralized review hub for manual verification of flagged incidents.

---

## 12. Rule Scope

### 12.1 Core Rules (Mandatory)

| Rule | Category | Severity | Detection Needs | Trigger Logic | Target Location |
|---|---|---|---|---|---|
| **RULE-01** | **Smoking** `[DEFERRED]` | **HIGH** | `person`, smoking cues `[DEFERRED]` | Smoking cue associated with person track for >3.0s | Corridors, restrooms, outdoor pavilions |
| **RULE-02** | **Helmet Violation** `[DEFERRED / OPTIONAL]` | **HIGH** | `person`, `motorcycle`, `helmet` | Person on motorcycle without helmet for >1.0s (requires manual weights) | Campus gates, internal roads |
| **RULE-03** | **Restricted-Area Entry** | **MEDIUM** | `person` | Person centroid inside restricted polygon for >2.0s | Server rooms, chemical labs, rooftop access |
| **RULE-04** | **No-Parking** | **LOW/MEDIUM** | `vehicle`, `motorcycle` | Stationary vehicle inside no-parking polygon for >5.0s | Fire lanes, entrance driveways |

### 12.2 Future Extensions (Post-Core) `[DEFERRED]`

| Rule | Category | Detection | Logic | Location |
|---|---|---|---|---|
| **OPT-01** | Line Crossing / Tripwire | `person` | Centroid crosses a virtual line in restricted direction | Boundary walls, one-way exits |
| **OPT-02** | Rapid Movement | `person` | Smoothed centroid displacement exceeds threshold over sliding window | High-traffic corridors, staircases |
| **OPT-03** | Mobile-Phone Usage | `person`, `phone` | Phone proximity + upper-body overlap in quiet zones | Exam halls, silent library rooms |
| **OPT-04** | Crowd Gathering | `person` | Person count ≥5 in a zone for >3.0s | Emergency exits, narrow corridors |

---

## 13. MVP Scope

The MVP delivers a single complete end-to-end pipeline:

- **Input:** One pre-recorded `.mp4` video file.
- **Rule:** Restricted-Area Entry — detect `person`, track with consistent ID, check containment in a pre-configured polygon.
- **Pipeline:**
  $$\text{Video File} \longrightarrow \text{Person Detection} \longrightarrow \text{Object Tracking} \longrightarrow \text{Zone Rule Trigger} \longrightarrow \text{Evidence Keyframe Saved} \longrightarrow \text{Backend Ingest} \longrightarrow \text{DB Record} \longrightarrow \text{Dashboard Alert Card}$$
- **UI:** Simple dashboard listing incidents, showing annotated keyframes, and providing a button to mark violations as `Reviewed`.

---

## 14. Final Intended Scope

On completion, the system delivers:

1. **Core Rules:** Demo delivers `RESTRICTED_AREA` and `NO_PARKING` (`HELMET_VIOLATION` optional if weights supplied; Smoking `[DEFERRED]`).
2. **Multi-Video Processing** `[DEFERRED]` — Demo processes pre-recorded `.mp4` files sequentially in single-process mode.
3. **Full Evidence Packets** — Annotated keyframes + auto-generated video clips (8 seconds: 3s pre-roll + 5s post-roll).
4. **Dashboard (4 Demo Views):**
   - Live alert feed and summary dashboard.
   - Incident list with filters (rule type, severity, status, camera) and synchronized evidence viewer (video + metadata + keyframe).
   - Human review workflow with auditable status changes and notes.
   - Basic analytics (incident frequency by rule type and zone) `[DEFERRED]`.
5. **Interactive Zone Configuration** `[DEFERRED]` — Demo loads zones from `config/rules.yaml`; UI canvas editor is deferred.

---

## 15. Advanced / Future Features (Post-Final Scope)

- **Pose Estimation** — Skeletal tracking for enriching behavior classification (smoking gestures, falls).
- **Live RTSP Streaming** — Real-time CCTV network feeds with multi-camera decoding.
- **Dynamic Face Blurring** — Auto-blur faces in evidence clips for enhanced privacy.
- **Physical Alarms** — Trigger control room buzzers or automated access controls.
- **Cross-Camera Re-ID** — Track anonymous entities across non-overlapping camera views.

---

## 16. Out-of-Scope

Explicitly excluded:
- **Facial recognition / biometric ID** — No face databases or identity matching.
- **Autonomous disciplinary actions** — No automated fines, grade penalties, or access revocation.
- **Audio surveillance** — No microphones, speech recognition, or audio analysis.
- **Custom hardware** — No camera enclosures, PTZ hardware, or PCB fabrication.
- **License plate recognition** — ANPR/OCR is out of scope.

---

## 17. Privacy & Responsible Use

1. **Anonymous tracking** — Ephemeral numeric IDs (e.g., `Track #042`) valid only within the video session.
2. **No biometric profiling** — No facial geometry or biometric data collected.
3. **Restricted access** — Only authenticated, authorized personnel can view video feeds, violations, and evidence.
4. **Data retention limits** — Configurable retention schedule (e.g., auto-purge after 30 days unless flagged for ongoing review).
5. **Ethical framing** — All documentation, UI, and presentations describe the system as an *evidential assistant*, never an autonomous judge.

---

## 18. Human-Review Principle

```
[ Automated Vision Pipeline ]
             │
             ▼
[ Potential Violation Flagged ] ──▶ [ Evidence Packet Compiled ]
                                               │
                                               ▼
                                   ┌──────────────────────┐
                                   │  HUMAN ADMINISTRATOR │
                                   │  INSPECTION & REVIEW │
                                   └──────────┬───────────┘
                                              │
                    ┌─────────────────────────┴─────────────────────────┐
                    ▼                                                   ▼
         [ Confirmed Violation ]                             [ Dismissed / False Alarm ]
         (Forwarded to campus authorities)                   (Closed with audit record)
```

1. **Advisory only** — Every system output is a notification of a *potential* violation.
2. **Mandatory human review** — No administrative action may start without a human inspecting the evidence video clip.
3. **Audit trail** — The system records who reviewed each incident, when, the decision, and any notes.

---

## 19. Success Criteria

1. **End-to-End Crash-Free Demo** — Full pipeline runs end-to-end on pre-recorded `.mp4` inputs without crashes.
2. **Alert Latency** — Potential violation record, keyframe, and WebSocket alert reach the dashboard within `<= 3.0s` measured from event trigger to dashboard display (not from video time). Processes recorded video offline on CPU using video PTS; measured processing FPS reported in README.
3. **Playable Evidence Clip** — `8s` H.264 MP4 evidence clip streams and plays cleanly in the browser (HTTP 206).
4. **Review Audit Log** — Human review actions (`CONFIRMED`, `DISMISSED`, `UNDER_INVESTIGATION`) persist and create immutable audit log entries.
5. **Detection Performance (`>= 70% mAP@50`) & Formal False-Alarm Reduction (`> 80%`)** `[DEFERRED]` — Deferred with custom training; demo relies on pretrained COCO YOLOv8 + temporal dwell persistence.

---

## 20. Constraints

- **Team Size:** 4 student engineers with specialized module roles.
- **Duration:** Academic semester / final-year major project schedule.
- **Hardware:** Personal computers and university lab workstations with standard consumer GPUs.
- **Datasets:** Campus footage collected or synthesized ethically with appropriate consent.
- **Budget:** No paid enterprise software or cloud GPU clusters — open-source tools and local execution only.

---

## 21. Assumptions

1. Cameras are static, fixed-viewpoint, with sufficient lighting and resolution (≥720p).
2. Target subjects (`person`, `helmet`, `motorcycle`, `vehicle`, smoking cues) are reasonably visible in camera views.
3. Administrators have standard web browsers (Chrome, Firefox, Edge) for the dashboard.
4. Video data is processed sequentially or in manageable file lengths during testing.

---

## 22. Product-Level Risks

| Risk | Severity | Likelihood | Mitigation |
|---|---|---|---|
| High false positive rate (eating mistaken for smoking, brief stops mistaken for parking violations) | High | High | Multi-frame persistence thresholds (≥3.0s smoking, ≥5.0s parking) + spatial zone containment |
| Track ID switching/loss during occlusions in crowded areas | Medium | High | ByteTrack/BoT-SORT with Kalman filter predictions and generous track memory |
| Hardware bottlenecks causing slow processing | Medium | Medium | Frame skipping/stride options (process every k-th frame, interpolate tracking) |
| Scope creep from attempting too many rules before stabilizing core | High | Medium | Strictly follow MVP walking-skeleton principle: stabilize Restricted-Area Entry first |
| Privacy concerns from campus community | High | Low | Publish the no-facial-recognition architecture and human-in-the-loop policy |

---

## 23. Acceptance Criteria

The system achieves final acceptance when:

- [ ] Pipeline processes pre-recorded `.mp4` files from `data/videos/` crash-free (HTTP upload portal `[DEFERRED]`).
- [ ] System detects and tracks `person`, `motorcycle`, and `vehicle` via pretrained COCO YOLOv8 + Ultralytics ByteTrack (`smoking_cue` `[DEFERRED]`; `helmet` `[DEFERRED / OPTIONAL]`).
- [ ] Demo rules (`RESTRICTED_AREA`, `NO_PARKING`, and optional `HELMET_VIOLATION` if weights provided) evaluate correctly and emit `PotentialViolationEvent` payloads (`SMOKING` `[DEFERRED]`).
- [ ] Every triggered event produces an evidence packet (annotated keyframe + playable `8s` H.264 clip) stored in SQLite/filesystem within `<= 3.0s` alert latency.
- [ ] Dashboard (4 demo views) displays alerts, filters incidents, and plays back `8s` evidence clips in browser without plugins.
- [ ] Admin user can review incidents, change status to `CONFIRMED`, `DISMISSED`, or `UNDER_INVESTIGATION`, add notes, and have immutable audit log records saved permanently.
- [ ] Documentation is complete, consistent with `DEMO_SCOPE.md`, and verified against actual system behavior.

---

## 24. Baseline Product Decisions

1. **Core Rule Scope:** 4 mandatory rules — `SMOKING` (HIGH), `HELMET_VIOLATION` (HIGH), `RESTRICTED_AREA` (MEDIUM), `NO_PARKING` (LOW/MEDIUM).
2. **Video Ingestion:** Dual approach — pre-staged `.mp4` files in server directories (primary, reproducible for viva) + HTTP upload portal (`POST /api/v1/videos/upload`) in dashboard.
3. **Evidence Buffer Durations:** Pre-roll $T_{\text{pre}} = 3.0\text{s}$, post-roll $T_{\text{post}} = 5.0\text{s}$ (8.0s total, 240 frames at 30 FPS). Configurable via environment variables.
4. **Notifications:** In-app WebSocket alerts with real-time card updates and audio notifications. External delivery (SMS, email) deferred to Phase 2.
5. **Privacy:** Anonymous ephemeral track IDs (`Track #104`) with zero facial biometrics. Automated face blurring on exported clips is a Phase 2 enhancement.
