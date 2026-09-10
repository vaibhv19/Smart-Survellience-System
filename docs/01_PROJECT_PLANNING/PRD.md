# Product Requirements Document (PRD)

**Project Title:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Document ID:** `PRD.md`  
**Status:** Complete / Approved for Technical Specification  
**Version:** 1.0.0  
**Target Academic Level:** B.Tech Final-Year Major Project  
**Lead Coordinator / Integration Lead:** Vaibhav — M4: Integration / Backend / System Engineer  
**Parent Context Reference:** [Project Context (`PROJECT_CONTEXT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/PROJECT_CONTEXT.md)  

---

## 1. Project Overview

The **AI-Based Surveillance Rule Violation Detection System for Educational Institutions** is an automated video analytics solution engineered to augment physical campus security and regulatory compliance. Educational campuses span expansive areas—academic buildings, laboratories, examination centers, corridors, perimeter boundaries, and parking facilities—monitored by numerous surveillance cameras.

Current operational models rely on passive manual monitoring, which suffers from severe human vigilance fatigue, delayed reaction times, and unrecorded infractions. This project provides an automated vision intelligence layer that continuously monitors recorded and incoming video footage, evaluates observed entity interactions against institutional safety and regulatory guidelines, and surfaces structured incident packets representing **potential rule violations** to authorized campus administrators for conclusive human assessment.

---

## 2. Problem Statement

Modern educational campuses face significant challenges in upholding institutional safety, academic integrity, and operational discipline:
1. **Inefficacy of Manual Surveillance:** Campus security teams cannot simultaneously watch dozens of video streams. Studies show that human operator attention degrades significantly after 20 minutes of continuous screen monitoring.
2. **Delayed and Reactive Incident Handling:** Infractions—such as unauthorized entry into restricted research facilities, mobile phone usage in examination halls, or dangerous campus riding without protective helmets—are typically identified only after an escalation occurs or through retrospective manual log searches.
3. **Absence of Objective Evidence Trails:** When disciplinary reviews occur, administrators frequently lack concise, verifiable visual evidence (e.g., pre-incident context, timestamps, trajectory traces), resulting in protracted disputes and subjective assessments.
4. **Integration and Resource Barriers:** Commercial enterprise surveillance suites are prohibitively costly, proprietary, and poorly suited to the nuanced policy enforcement needed in university environments.

---

## 3. Motivation

1. **Campus Safety Enhancement:** Rapid identification of unauthorized zone entry, crowding in egress points, or motorcycle safety violations prevents accidents and secures physical assets.
2. **Objective Evidence Packaging:** Automating the collation of pre- and post-incident video snippets and bounding-box trajectories eliminates human bias and manual timestamp searching.
3. **Engineering and Academic Merit:** Integrating deep learning object detectors, multi-object tracking, and stateful spatio-temporal rule reasoning into a cohesive web application provides a rigorous, end-to-end computer vision and software engineering capstone.
4. **Responsible Technology Demonstration:** Demonstrating that automated surveillance can prioritize individual privacy (anonymous tracking without facial biometrics) and ethical human-in-the-loop governance within an institutional setting.

---

## 4. Target Environment

The system is designed for deployment across standard educational institutional spaces:
- **Corridors & Hallways:** Monitoring high-speed movement, unauthorized after-hours occupancy, and crowd congestion near emergency exits.
- **Examination Halls & Silent Study Areas:** Detecting prohibited mobile phone usage during designated quiet or monitored sessions.
- **Restricted Facilities & Labs:** Enforcing zone-containment boundaries (e.g., server rooms, chemical storage, electrical substations, faculty-only premises).
- **Perimeter Walls & Gates:** Detecting virtual line-crossing or tripwire breaches in restricted directional flows.
- **Campus Roadways & Parking Zones:** Identifying motorcycle riders operating without protective safety helmets.

---

## 5. Target Users

| User Persona | Role & Description | Primary Needs & Interactions |
|---|---|---|
| **Security Control Room Operator** | On-duty security personnel monitoring daily campus operations. | Needs real-time/playback alert feeds, highlighted bounding boxes, audible/visual notifications, and quick triage controls (Acknowledge / Dismiss). |
| **Chief Proctor / Dean of Student Welfare** | Senior administrative authority overseeing discipline and campus safety policy. | Reviews aggregated incident packets, filters historical records by rule category/date/camera, inspects video evidence clips, and confirms or closes cases. |
| **System Administrator (Technical)** | Institutional IT or security systems manager. | Configures camera feeds, defines virtual polygonal zones and tripwire lines, manages user accounts/RBAC, and monitors system processing throughput. |

---

## 6. Project Goals

1. **Automate Violation Identification:** Reliably detect predefined campus safety and behavioral infractions from surveillance video without continuous human eye-to-screen monitoring.
2. **Enforce Ethical Human-in-the-Loop Operations:** Ensure every detected event is cataloged strictly as a *potential* violation requiring explicit human review and validation.
3. **Package Comprehensive Evidence:** Automatically generate self-contained incident evidence packets (annotated keyframes, trajectory summaries, short video clips) for rapid auditability.
4. **Maintain High Detection Reliability:** Maximize detection sensitivity while minimizing false triggers through multi-frame temporal persistence and spatial logic.
5. **Preserve Subject Privacy:** Enforce strict anonymity by tracking entities via ephemeral tracking IDs rather than identifying individuals through facial recognition biometrics.

---

## 7. Specific Objectives

- [ ] Ingest pre-recorded educational campus video files in common video formats (`.mp4`, `.avi`).
- [ ] Accurately localize the 4 primary target object classes: `person`, `phone`, `helmet`, and `motorcycle`.
- [ ] Maintain consistent identity tracks across frames using persistent multi-object tracking IDs.
- [ ] Implement spatio-temporal rule algorithms for at least 4 core campus violation categories in the final delivery.
- [ ] Generate incident evidence packets consisting of timestamped metadata, keyframe images with bounding overlays, and playable video evidence clips.
- [ ] Provide an intuitive, responsive web dashboard allowing operators to review incidents, filter records, and update status (`Pending Review`, `Confirmed`, `Dismissed`).
- [ ] Deliver a complete, functioning end-to-end "walking skeleton" rule (from video file to administrative dashboard review) early in the development lifecycle.

---

## 8. User / Use-Case Scenarios

### Use Case UC-01: Restricted-Area Intrusion Review
- **Actor:** Chief Proctor / Security Operator
- **Pre-condition:** A virtual polygon has been configured covering the "Server Room" area.
- **Scenario:**
  1. A person enters the restricted server room zone outside authorized operating hours.
  2. The system tracks the person’s trajectory and evaluates spatial containment over consecutive frames.
  3. When temporal dwell time exceeds the defined threshold, a potential violation event is triggered.
  4. An evidence packet containing keyframes and a 10-second video clip is stored and pushed to the dashboard.
  5. The operator opens the incident, reviews the video clip, and marks the incident as `Confirmed Violation` with an administrative note.

### Use Case UC-02: Mobile Phone Detection in Monitored Zone
- **Actor:** Examination Hall Proctor
- **Pre-condition:** Video recording from an examination hall is ingested with an active "Prohibited Mobile Phone" rule.
- **Scenario:**
  1. An individual in the monitored hall holds a mobile phone.
  2. The system detects both the `person` and `phone` classes and correlates their spatial proximity across multiple frames.
  3. When persistence thresholds are satisfied, a potential violation record is created.
  4. The proctor reviews the synchronized keyframe evidence and determines if the incident was genuine or a false trigger (e.g., an allowed calculator).

### Use Case UC-03: Campus Motorcycle Helmet Rule Enforcement
- **Actor:** Campus Security In-charge
- **Pre-condition:** Camera footage from the main campus vehicular entrance is processed.
- **Scenario:**
  1. A motorcycle enters the campus carrying a rider without a protective helmet.
  2. The system detects the `motorcycle` and `person`, associates the rider track with the vehicle, and confirms the absence of a `helmet` detection associated with the rider's upper bounding region across the trajectory.
  3. A potential violation is logged with a high-resolution snapshot showing the unhelmeted rider and license plate area (contextual capture only; no automatic OCR required).
  4. The security administrator reviews the evidence clip to verify the violation.

### Use Case UC-04: Virtual Tripwire / Line-Crossing Detection
- **Actor:** Night Shift Security Guard
- **Pre-condition:** A directional virtual boundary is set along the campus perimeter wall.
- **Scenario:**
  1. An individual climbs or crosses over the perimeter line in the inbound direction.
  2. The system tracks the person’s centroid vector and detects intersection with the virtual line segment in the restricted vector.
  3. An urgent alert is highlighted on the operator dashboard.
  4. The guard inspects the live review panel and dispatches on-ground security.

---

## 9. Functional Requirements (FR)

### Ingestion & Preprocessing
- **FR-01 (Video Ingestion):** The system shall accept standard pre-recorded video files (`.mp4`, `.avi`, `H.264` encoded) representing campus monitoring locations.
- **FR-02 (Playback / Ingestion Control):** The system shall allow users to select, upload, and process specific video files for analysis.

### Detection & Tracking
- **FR-03 (Target Detection):** The system shall detect four target object classes within video frames: `person`, `phone`, `helmet`, and `motorcycle`.
- **FR-04 (Multi-Object Tracking):** The system shall assign unique, ephemeral numeric track IDs to all detected objects and maintain track continuity across occlusions and motion.
- **FR-05 (Entity Association):** The system shall support relational association between detected entities (e.g., associating a `phone` with a specific `person` track; associating a `helmet` and `person` with a `motorcycle` track).

### Rule Processing & Alert Triggering
- **FR-06 (Spatial Rule Evaluation):** The system shall support operator-defined virtual zones (polygons) and virtual tripwires (line segments with directional vectors).
- **FR-07 (Temporal Persistence):** The system shall require potential violations to be sustained across a configurable temporal window (seconds or frame counts) before generating an alert.
- **FR-08 (Potential Violation Event Generation):** Upon rule condition fulfillment, the system shall emit a structured event packet containing timestamp, camera ID, rule type, confidence score, track ID, and spatial coordinates.

### Evidence Management
- **FR-09 (Keyframe Capture):** The system shall automatically extract and store annotated keyframes highlighting bounding boxes and track paths at the peak of the violation.
- **FR-10 (Evidence Video Clip Generation):** The system shall generate and persist a short video clip (pre-roll and post-roll duration around the trigger timestamp) for each incident.

### User Interface & Incident Triage
- **FR-11 (Incident Dashboard):** The web dashboard shall display a real-time/updated tabular and card-based feed of all recorded potential violations.
- **FR-12 (Evidence Inspection View):** The dashboard shall provide an incident detail view showing metadata, annotated keyframes, and an embedded HTML5 video player for clip playback.
- **FR-13 (Human Review Actions):** The dashboard shall allow authorized administrators to update incident status (`Pending Review`, `Confirmed`, `Dismissed`) and input textual review notes.
- **FR-14 (Incident Filtering & Search):** The dashboard shall enable filtering by rule type, date/time range, status, and camera location.

---

## 10. Non-Functional Requirements (NFR)

### Performance & Throughput
- **NFR-01 (Processing Frame Rate):** The offline video processing pipeline shall process 1080p recorded video at a sustained target rate of $\ge 15\text{ FPS}$ on standard workstation hardware equipped with an entry/mid-tier GPU.
- **NFR-02 (Alert Delivery Latency):** Once a potential violation is triggered, the incident record and keyframe shall become visible on the web dashboard within $\le 3\text{ seconds}$.
- **NFR-03 (Evidence Clip Availability):** Encoded evidence video clips shall be processed and available for playback within $\le 10\text{ seconds}$ of incident generation.

### Usability & Accessibility
- **NFR-04 (Operator UX):** The administrative dashboard shall provide a clean, modern web interface requiring zero specialized desktop software installations.
- **NFR-05 (Visual Clarity):** Bounding boxes, zone overlays, and track IDs must use distinguishable, color-coded visual styling to prevent visual confusion during review.

### Reliability & Data Integrity
- **NFR-06 (Data Consistency):** No incident record shall be created in the database without valid associations to its corresponding evidence files (keyframe/clip).
- **NFR-07 (Graceful Degradation):** Video decoding or frame drops shall not crash the core pipeline; the tracking engine must handle intermittent detection misses gracefully.

### Security & Privacy
- **NFR-08 (Role-Based Access):** Access to the administrative dashboard, video feeds, and evidence clips shall be protected by authenticated login credentials.
- **NFR-09 (Anonymity):** The system shall not store facial embeddings, biometric markers, or student personal directory linkages.

---

## 11. Core System Capabilities

1. **Multi-Class Campus Vision Analytics:** Simultaneous multi-target object detection optimized for educational campus environments.
2. **Persistent Multi-Target Trajectory Tracking:** Continuous trajectory maintenance over time with occlusion recovery.
3. **Stateful Rule Engine:** Composite spatio-temporal rule evaluation preventing instantaneous false alarms.
4. **Automated Evidence Compilation:** Automated extraction of localized visual proof (keyframes and contextual video buffers).
5. **Human-in-the-Loop Triage Portal:** Centralized administrative hub designed specifically for verifiable manual adjudication.

---

## 12. Initial Violation / Rule Scope

The system categorizes violation rules into **Core Evaluation Rules** (mandatory for project acceptance) and **Secondary / Stretch Rules** (functional extensions):

### 12.1 Core Evaluation Rules (Mandatory Baseline)
| Rule Identifier | Violation Category | Detection Requirements | Evaluation Logic | Target Deployment Space |
|---|---|---|---|---|
| **RULE-01** | **Restricted-Area Entry** | `person` | Centroid inside defined polygon zone for $> T_{\text{dwell}}$ seconds ($2.0\text{s}$ default) | Server rooms, chemical labs, roofs |
| **RULE-02** | **Mobile-Phone Usage** | `person`, `phone` | Spatial proximity and upper-body overlap of `phone` with `person` for $> 30$ consecutive frames | Examination halls, quiet study rooms |
| **RULE-03** | **Helmet Violation** | `person`, `motorcycle`, `helmet` | Association of `person` on `motorcycle` without an associated `helmet` across the track trajectory | Campus main gates, internal roads |
| **RULE-04** | **Crowd Gathering** | `person` | Simultaneous `person` tracks within a spatial zone exceeding count threshold $K \ge 5$ for $> 3.0\text{s}$ | Emergency exits, narrow corridors, foyers |

### 12.2 Secondary / Stretch Rules (Completed Functional Extensions)
| Rule Identifier | Violation Category | Detection Requirements | Evaluation Logic | Target Deployment Space |
|---|---|---|---|---|
| **RULE-05** | **Line Crossing / Virtual Tripwire** | `person` | Centroid path vector intersecting a designated virtual line segment in the restricted directional vector | Boundary walls, one-way exit gates |
| **RULE-06** | **Rapid Movement / Running Hazard** | `person` | Smoothed 2D image-space centroid displacement ($\Delta \text{pixels} / \Delta t$) exceeding a qualitative threshold over a sliding window *(no physical speed claimed)* | High-traffic corridors, indoor staircases |

---

## 13. Minimum Viable Product (MVP) Scope

To mitigate risk and enforce rapid integration, the MVP will deliver a single, complete end-to-end "walking skeleton" pipeline:

- **Input:** Single pre-recorded `.mp4` video file input.
- **Rule Scope:** **RULE-01 (Restricted-Area Entry)** — detection of `person`, tracking with consistent ID, and spatial containment within a single pre-configured polygon zone.
- **Pipeline:**
  $$\text{Video File} \longrightarrow \text{Person Detection} \longrightarrow \text{Object Tracking} \longrightarrow \text{Zone Rule Trigger} \longrightarrow \text{Evidence Keyframe Saved} \longrightarrow \text{Backend Ingest} \longrightarrow \text{DB Record} \longrightarrow \text{Dashboard Alert Card}$$
- **User Interface:** Simple dashboard listing incidents, displaying the annotated keyframe, and providing a manual button to mark the potential violation as `Reviewed`.

---

## 14. Final Intended Scope

Upon project completion, the system will deliver:
1. **Multi-Rule Evaluation:** Concurrent evaluation of 4 Core Mandatory Rules (Restricted-Area Entry, Mobile-Phone Usage, Motorcycle Helmet Non-Compliance, and Overcrowding) alongside 2 Secondary Stretch Rules (Line Crossing and Rapid Movement).
2. **Multi-Video Batch Analysis:** Ability to process multiple recorded video feeds representing different campus zones.
3. **Comprehensive Evidence Packets:** High-resolution annotated keyframes plus automatically generated, playable short video clips ($\approx 5\text{–}10\text{ seconds}$).
4. **Full Administrative Dashboard:**
   - Incident feed with multi-criteria filtering (rule type, severity, date, status).
   - Synchronized evidence viewer (video playback + metadata + keyframe inspection).
   - Human review workflow with auditable status flags and review notes.
   - Basic campus analytics summary (incident frequency by rule type and zone).
5. **Interactive Zone Configuration UI:** Basic interface allowing administrators to define polygonal coordinates for restricted zones and virtual tripwires.

---

## 15. Advanced & Future Features (Post-Final Scope)

The following capabilities are classified as optional, advanced, or future enhancements:
- **Pose Estimation Integration:** Using body-keypoint estimation (skeletal tracking) to enrich behavioral classification (e.g., verifying hand-to-ear/hand-to-face phone usage or falling/slip detection).
- **Live RTSP / CCTV Streaming:** Integration of real-time RTSP network video streams and multi-camera stream decoding.
- **Dynamic Face Blurring:** Automated blurring applied to all faces appearing in generated evidence clips to heighten student privacy prior to administrative export.
- **Automated Audio Alarms / Physical Relays:** Output triggers to sound control room buzzers or signal automated access doors.
- **Multi-Camera Re-Identification (Re-ID):** Tracking the same anonymous entity across non-overlapping camera fields of view.

---

## 16. Out-of-Scope Items

To prevent scope creep, the following features are **explicitly excluded** from this project:
- **Facial Recognition & Biometric Identification:** No student face database, no biometric identification, and no automatic matching to student enrollment numbers.
- **Autonomous Disciplinary Actions:** No automated fine generation, grade penalties, disciplinary notices, or campus access revocation.
- **Audio Surveillance & Eavesdropping:** No microphone ingestion, speech recognition, or audio sentiment analysis.
- **Physical Hardware Fabrication:** No custom camera enclosure design, robotic pan-tilt-zoom (PTZ) hardware builds, or embedded PCB fabrication.
- **Vehicle License Plate Recognition (ANPR):** OCR recognition of vehicle registration numbers is out of scope for the baseline project.

---

## 17. Privacy & Responsible-Use Requirements

1. **Anonymous Tracking by Default:** All multi-object tracking tracks are assigned non-persistent, ephemeral numeric identifiers (e.g., `Track #042`) valid only within the video session.
2. **No Biometric Profiling:** The system does not construct facial geometry embeddings or biometric profiles.
3. **Restricted Administrative Access:** Video feeds, violation records, and evidence media must only be visible to authenticated, authorized institutional personnel through secure login.
4. **Data Retention Limits:** Evidence files and incident logs must be governed by an institutional retention schedule (e.g., automated purge after 30 days unless marked for ongoing review).
5. **Ethical Framing in Documentation:** All reports, user interfaces, and presentations must describe the system as an *evidential assistant* and never as an autonomous judge.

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

1. **Advisory Status:** Every system output is strictly an evidentiary notification of a *potential* rule violation.
2. **Mandatory Human Validation:** No administrative or disciplinary inquiry may be initiated without a human operator inspecting the primary evidence video clip and confirming its validity.
3. **Accountability & Audit Logging:** The system records which administrator reviewed the incident, the timestamp of the review, the assigned status, and any accompanying justification notes.

---

## 19. Success Criteria

The project will be deemed successful if it meets the following benchmarks:
1. **End-to-End Pipeline Demonstration:** Successful, crash-free execution of the complete pipeline from video input to dashboard review for the MVP rule and subsequent core rules.
2. **Detection Performance:** Achievement of an acceptable detection sensitivity on representative campus video datasets (target benchmark: $\ge 70\%$ mAP@50 on campus test sets).
3. **Temporal Filtering Effectiveness:** Demonstration that multi-frame temporal persistence significantly reduces single-frame false alarm triggers (target: $> 80\%$ reduction compared to unbuffered single-frame triggers).
4. **Operational Latency:** Near real-time evidence generation and dashboard availability ($\le 5\text{ seconds}$ from event completion to dashboard record).
5. **Academic Presentation & Defense:** Comprehensive documentation, verifiable demonstration, clean Git repository structure, and a polished final project presentation.

---

## 20. Project Constraints

- **Team Size:** 4 student engineers with specialized module roles.
- **Project Duration:** Academic semester / final-year major project schedule.
- **Hardware Limitations:** Development and evaluation constrained to personal computing hardware and available university lab workstations equipped with standard consumer GPUs.
- **Dataset Constraints:** Campus video footage must be collected or synthesized ethically within university guidelines, with appropriate consent and privacy protections.
- **Budgetary Constraints:** No budget for proprietary enterprise video management software or paid cloud GPU clusters; reliance on open-source libraries and local execution.

---

## 21. Assumptions

1. Video footage will be captured by static, fixed-viewpoint cameras with sufficient lighting and resolution ($\ge 720\text{p}$).
2. The primary subjects of interest (students, phones, motorcycles, helmets) will be reasonably unobstructed and visible within typical camera fields of view.
3. Campus administrators possess standard web browsers (Chrome, Firefox, Edge) to access the administrative dashboard.
4. Video data will be processed sequentially or buffered in manageable file lengths during the recorded video testing phase.

---

## 22. Risks at the Product Level

| Risk Description | Severity | Likelihood | Mitigation Strategy |
|---|---|---|---|
| **High False Positive Rate** (e.g., hands held near ears mistaken for phones; shadows triggering zones). | High | High | Enforce multi-frame temporal persistence thresholds and bounding box spatial overlap logic before triggering an alert. |
| **Tracker Identity Switching / Loss** during occlusions in crowded corridors. | Medium | High | Utilize advanced association algorithms (ByteTrack/BoT-SORT) with Kalman filter velocity predictions and generous track memory parameters. |
| **Hardware Throughput Bottlenecks** leading to slow video processing and delayed evidence compilation. | Medium | Medium | Implement frame skipping/stride options during inference (e.g., process every $k$-th frame while interpolating tracking). |
| **Scope Overreach** attempting to build too many rules before stabilizing the core architecture. | High | Medium | Strictly adhere to the MVP walking-skeleton principle: stabilize RULE-01 end-to-end before opening development on secondary rules. |
| **Privacy Concerns / User Resistance** from campus community regarding surveillance ethics. | High | Low | Explicitly publish the strict no-facial-recognition architecture and transparent human-in-the-loop review policy. |

---

## 23. Acceptance Criteria

The system will achieve final acceptance when:
- [ ] A user can upload or designate a campus video file and trigger automated processing.
- [ ] The system accurately identifies and tracks `person`, `phone`, `helmet`, and `motorcycle` objects in recorded footage.
- [ ] At least 4 distinct campus rule categories are successfully evaluated and emit potential violation events when breached.
- [ ] For every triggered event, an evidence packet containing an annotated keyframe and a playable video clip is stored and indexed in the database.
- [ ] The web dashboard displays all incidents with filtering capabilities and plays back evidence clips without client-side plugins.
- [ ] An administrator can review an incident, change its status to `Confirmed` or `Dismissed`, attach a review note, and have the decision persistently saved in the database.
- [ ] System documentation (PRD, Technical Specs, Work Split, Test Plans) is complete, consistent, and validated against actual system behavior.

---

## 24. Product Baseline Decisions & Operational Specifications

The foundational product decisions for the system have been formalized and established as follows:

1. **Final Core Rule Scope:** Formalized as **4 Core Mandatory Rules** (`RESTRICTED_ZONE_ENTRY`, `PHONE_DISTRACTION`, `NO_HELMET_MOTORCYCLE`, `OVERCROWDING`) as the primary evaluation suite, with **2 Secondary Stretch Rules** (`LINE_CROSSING`, `RUNNING_HAZARD`) implemented as functional extensions.
2. **Video Ingestion Delivery:** Standardized on a dual-ingestion architecture: pre-staged recorded `.mp4` video files in designated server directories as the primary, 100% reproducible viva evaluation input, alongside an HTTP multi-part web upload portal (`POST /api/v1/videos/upload`) in the dashboard.
3. **Evidence Buffer Durations:** Standardized on canonical factory defaults: $T_{\text{pre}} = 3.0\text{ seconds}$ pre-roll and $T_{\text{post}} = 5.0\text{ seconds}$ post-roll ($8.0\text{ seconds}$ total clip duration, 240 frames at 30 FPS), configurable via system environment variables.
4. **Operator Notification Scope:** Standardized on offline-capable, in-app WebSocket alert streams with real-time incident card updates and navbar audio alerts. External alert delivery (SMS, WhatsApp, institutional SMTP email) is formally deferred to Phase 2 roadmap extensions.
5. **Privacy & Face Blurring Policy:** Standardized on anonymous ephemeral tracking IDs (`Track #104`) with strictly zero facial biometrics or facial recognition databases. Automated Gaussian face blurring on exported video clips is documented as an ethical Phase 2 roadmap enhancement.
