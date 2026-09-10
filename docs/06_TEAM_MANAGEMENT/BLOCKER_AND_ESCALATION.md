# Blocker Resolution & Escalation Framework

**Project Title:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Document ID:** `BLOCKER_AND_ESCALATION.md`  
**Status:** Authoritative Incident & Blocker Governance  
**Version:** 2.0.0  
**Target Horizon:** 12-Week Academic Semester Major Project  
**Integration & Escalation Lead:** Vaibhav — M4: Integration / Backend / System Engineer  
**Parent Specifications & References:**
- [Team Responsibilities (`TEAM_RESPONSIBILITY.md`)](../03_WORK_SPLIT/TEAM_RESPONSIBILITY.md)
- [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](../02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md)
- [Collaboration Workflow (`COLLABORATION_WORKFLOW.md`)](COLLABORATION_WORKFLOW.md)
- [Task Tracking (`TASK_TRACKING.md`)](TASK_TRACKING.md)

---

## 1. Purpose & Core Principles

In an academic final-year software engineering project, progress is frequently derailed when a team member encounters a technical barrier and spends days quietly struggling in isolation. 

This framework establishes a structured, blame-free protocol to rapidly detect, classify, escalate, and resolve blockers. Our team adheres to four core principles:

1. **Immediate Transparency:** It is normal and expected to hit technical roadblocks. Hiding blockers delays the entire project. Surfacing an issue early allows the team to solve it together or activate an agreed fallback.
2. **Local vs. Systemic Separation:** A bug inside an isolated algorithm is the module owner's responsibility; an interface mismatch or integration failure is a collaborative effort coordinated by Vaibhav (M4).
3. **No Automatic Rescue Implementation:** Vaibhav coordinates integration solutions, but **does not write or take over other members' core code**. Every member retains ownership of their module.
4. **Decoupled Fallbacks First:** If an upstream dependency is stuck, the downstream member switches to an approved mock fixture rather than halting work.

---

## 2. Common Project Blocker Scenarios & Immediate Actions

| Category | Real Project Blocker Scenario | Immediate Diagnostic Action | Fallback / Resolution Path |
|---|---|---|---|
| **Perception (M1)** | PyTorch CUDA Out-Of-Memory (OOM) error during custom YOLO training. | Reduce batch size ($16 \to 8 \to 4$); enable mixed precision (`amp=True`); reduce image size to $640 \times 640$. | If training stalls, unblock M2/M4 by providing pretrained YOLOv8 weights detecting COCO classes. |
| **Dataset (M1)** | Roboflow annotation export contains missing labels or corrupted bounding box ratios. | Run M1 dataset validation script (`validate_dataset.py`) to prune bad labels. | Re-annotate corrupt batch; use synthetic mock detection JSON to unblock M2. |
| **Tracking (M2)** | ByteTrack loses track identity during close student crossings (ID swapping). | Tune Kalman observation covariance $R$ and increase `max_lost_frames` from $30 \to 45$. | Document as an environmental limitation if persistent; unblock M4 using mock events. |
| **Rule Math (M2)** | Ray-Casting algorithm fails on self-intersecting or complex concave polygon zones. | Add pre-check: clamp non-convex coordinates; ensure ray cast counts odd/even edge intersections. | Use rectangular bounding box containment as temporary emergency fallback. |
| **Database (M4)** | SQLite throws `OperationalError: database is locked` during concurrent pipeline testing. | Ensure `PRAGMA journal_mode=WAL` is active; verify database connection is closed after each session. | Increase timeout to `timeout=30.0`; buffer incoming violation events in an in-memory queue. |
| **API (M4/M3)** | Frontend Axios client fails with `CORS policy: No 'Access-Control-Allow-Origin'`. | Inspect FastAPI middleware configuration; ensure `CORSMiddleware` allows `http://localhost:5173`. | Vaibhav updates FastAPI CORS settings; M3 tests with `curl` to verify response headers. |
| **Video Ingestion**| OpenCV `cv2.VideoCapture` fails to connect to live campus RTSP stream or drops packets. | Verify camera IP ping; check RTSP URL credentials; test stream in VLC player. | Instantly engage the **Offline Fallback Strategy**: switch to recorded MP4 benchmark clips. |
| **Evidence (M4)** | FFmpeg video clipping takes $> 8\text{s}$ on student laptop CPU, freezing the pipeline runner. | Ensure FFmpeg runs in an asynchronous detached `subprocess.Popen`, never blocking the main thread. | Engage **Two-Phase Evidence Strategy**: dispatch JPEG keyframe immediately; generate clip in background. |
| **Team Absence** | A team member falls ill or has major semester exams during an active sprint. | Notify team on Discord; identify active tasks on project board. | Reassign supporting tasks (testing, docs) to peers; core technical tasks paused until return. |

---

## 3. The 8-Step Blocker Escalation Protocol

Whenever an engineer encounters an impediment that halts progress for more than **60 minutes**, they must execute this 8-step protocol:

```
[1. Identify] ──▶ [2. Record] ──▶ [3. Classify] ──▶ [4. Try Simple Fix]
                                                          │
[8. Update Board] ◀── [7. Fallback] ◀── [6. Vaibhav Sync] ◀── [5. Peer Ask]
```

### Step 1: Identify the Blocker
Formulate the exact failure: What was the intended behavior? What actually happened? What error message or exception was raised?

### Step 2: Record the Blocker
Post a message in the team chat (`#general-sync`):
> `[BLOCKER ALERT] M2 blocked on Track 05. Pytest fails in test_restricted_zone.py: expected dwell trigger at 2.0s, but timer resets on frame 45.`

### Step 3: Classify (Local vs. Cross-Module)
- **Local Blocker:** The problem is contained entirely inside your module (e.g. a Python syntax error, a faulty math formula, a CSS layout bug).
- **Cross-Module Blocker:** The problem involves data crossing boundaries between two members (e.g. M1's output format doesn't match M2's input adapter; M3 can't parse M4's JSON).

### Step 4: Attempt the Simplest Reasonable Fix
Spend no more than 30 minutes testing the most direct solution (e.g. check virtualenv dependencies, verify input data types, inspect recent git commit diff).

### Step 5: Ask the Relevant Member
If the issue touches an adjacent module, ping the specific owner:
- *M1 $\leftrightarrow$ M2 issues:* M1 and M2 jump on a 15-minute screen-share call.
- *M3 $\leftrightarrow$ M4 issues:* M3 and Vaibhav debug the endpoint schema together.

### Step 6: Escalate to Integration Coordination (Involve Vaibhav)
If the issue affects:
- Multiple modules simultaneously
- The master pipeline runner (`pipeline_runner.py`)
- Database migrations or schema integrity
- The upcoming milestone deadline (e.g. Milestone 1 Core)
Tag **Vaibhav (M4)** to coordinate an emergency technical resolution.

### Step 7: Activate Documented Fallback
If the root cause cannot be fixed within 24 hours, **activate the agreed fallback fixture** (Section 5) so downstream members can continue developing without waiting.

### Step 8: Update Task Board & Documentation
Move the affected card on the GitHub Projects board to **Blocked**, link the resolution discussion, and update the task status once unblocked.

---

## 4. Vaibhav's Role in Escalation (Integration Coordinator, Not Rescuer)

Because Vaibhav holds the integration and backend role, teammates naturally bring system-level problems to him. It is crucial to maintain healthy team boundaries:

### 4.1 What Vaibhav Does:
- **Investigates Compatibility:** Analyzes contract payloads between M1, M2, M3, and M4 to pinpoint which side of the interface diverged.
- **Coordinates Cross-Module Debugging:** Convenes short, focused pairing calls between affected members.
- **Protects the Integration Baseline:** If a merged PR breaks `develop`, Vaibhav initiates a clean GitHub revert to keep the rest of the team unblocked.
- **Maintains Fallback Fixtures:** Ensures `mock_detection_generator()`, `generate_mock_violation()`, and mock API endpoints remain functional and aligned with current contracts.

### 4.2 What Vaibhav Does NOT Do (Anti-Overload Safeguard):
> [!CAUTION]
> **No Takeover Policy:** Vaibhav must **NOT** implement or rewrite another member's module simply because an issue is difficult or a deadline is approaching.
> - If M1's model has low precision: M1 owns the model retraining.
> - If M2's tracking math has edge-case bugs: M2 owns the algorithm fix.
> - If M3's React canvas has layout glitches: M3 owns the UI component.
> 
> Taking over another member's work causes severe burnout, breaks academic project contribution tracking, and leaves teammates unprepared for individual viva defense questions.

---

## 5. Standard Fallback Strategies (Preserving Parallel Velocity)

Fallbacks are temporary, decoupled development fixtures that allow downstream engineers to keep making progress while upstream bugs are being resolved:

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           TEMPORARY FALLBACKS                            │
├──────────────────────────┬─────────────────────────┬────────────────────┤
│ If this subsystem stalls:│ Downstream engineer:    │ Activates fallback:│
├──────────────────────────┼─────────────────────────┼────────────────────┤
│ M1: YOLO Detection       │ M2: Tracking & Rules    │ mock_detection_gen │
│ M2: Tracking & Rules     │ M4: Backend Ingestion   │ generate_mock_viol │
│ M4: FastAPI Backend      │ M3: Frontend Dashboard  │ mockApi.ts         │
│ Live Campus RTSP Stream  │ Full Pipeline Runner    │ benchmark MP4 file │
│ FFmpeg Video Clipping    │ Evidence Delivery       │ Two-Phase JPEG     │
└──────────────────────────┴─────────────────────────┴────────────────────┘
```

### 5.1 Fallback Rules of Engagement
1. **Explicit Notification:** When an engineer enables a fallback, they must announce it in `#general-sync`.
2. **Never Silently Permanent:** A fallback is a temporary scaffolding tool. It must **never** be quietly left in the final submission without team consent.
3. **Re-Integration Requirement:** Once the upstream module is repaired, the downstream engineer must run an integration test against the real component before closing the task.

---

## 6. Blocker Severity Classification & SLA

Every blocker is assigned an explicit urgency tier:

| Severity Level | Definition & Criteria | Target Resolution Window | Escalation Requirement |
|---|---|---|---|
| **P0: Critical Blocker** | Completely halts Milestone 1 Core (Walking Skeleton) or blocks multiple teammates from working. | **< 24 Hours** | Immediate notification; emergency screen-share pairing; fallback activated within 4 hours if unresolved. |
| **P1: Major Blocker** | Halts progress on an individual member's current phase task, but does not block other members. | **< 48 Hours** | Surfaced at morning standup; module owner attempts fix; peer pairing scheduled if stuck after 24h. |
| **P2: Minor Blocker** | Non-breaking edge case, minor styling glitch, or documentation discrepancy. | **< 1 Week** | Recorded on project board; resolved during regular sprint cycle; discussed at Saturday sync. |

---

## 7. Emergency Escalation Contact Protocol

If a P0 Critical Blocker occurs within **72 hours of a university evaluator presentation**:
1. Post immediately in `#general-sync` with prefix: `🚨 [URGENT P0 DEMO BLOCKER]`.
2. Send direct notification via phone/WhatsApp to all 4 members.
3. Convene an immediate voice call to decide whether to:
   - Apply a rapid 1-line patch.
   - Execute a Git revert back to the last stable release tag on `main`.
   - Toggle to the pre-recorded video benchmark fallback mode (`USE_SIMULATED_FEED=true`).
4. **Never attempt high-risk Git surgery or unvetted rewrites under panic.** Safe, reversible recovery always takes priority.
