# Team Collaboration & Communication Workflow

**Project Title:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Document ID:** `COLLABORATION_WORKFLOW.md`  
**Status:** Authoritative Team Collaboration Governance  
**Version:** 2.0.0  
**Target Horizon:** 12-Week Academic Semester Major Project  
**Team Structure:** 4-Member Engineering Team (Integration Coordinated by Vaibhav — M4: Integration / Backend / System Engineer)  
**Parent Specifications & References:**
- [Team Responsibilities (`TEAM_RESPONSIBILITY.md`)](../03_WORK_SPLIT/TEAM_RESPONSIBILITY.md)
- [Master Timeline (`00_MASTER_TIMELINE.md`)](../04_IMPLEMENTATION_PLAN/00_MASTER_TIMELINE.md)
- [Git Workflow (`GIT_WORKFLOW.md`)](GIT_WORKFLOW.md)
- [Task Tracking (`TASK_TRACKING.md`)](TASK_TRACKING.md)
- [Blocker Resolution & Escalation (`BLOCKER_AND_ESCALATION.md`)](BLOCKER_AND_ESCALATION.md)

---

## 1. Collaboration Philosophy

Building a multi-tier computer vision and full-stack surveillance system in an academic semester requires clear communication, rapid unblocking, and disciplined coordination. Because all four team members are balancing coursework, exams, and project development:

1. **Lightweight & Asynchronous-First:** We avoid endless, unstructured meetings. Communication happens primarily asynchronously via project boards and team chat, supplemented by focused, scheduled touchpoints.
2. **Shared Responsibility, Strict Technical Ownership:** Each member has full technical autonomy over their module:
   - **M1:** AI / Detection Subsystem
   - **M2:** Tracking & Rule Engine Subsystem
   - **M3:** Frontend / Dashboard Application
   - **M4 (Vaibhav):** Integration, Backend & System Engineering
   *Vaibhav coordinates cross-module compatibility and backend integration, but does not act as an authoritarian project manager or single decision-maker.*
3. **Transparent Dependencies:** No member silently waits for another member. Upstream deliverables and downstream needs are identified before writing code.
4. **Living Documentation:** Technical decisions, interface adjustments, and project milestones are recorded in the repository documentation rather than remaining trapped in private chats.

---

## 2. Team Synchronization Rhythms

To maintain momentum without meeting fatigue, the team follows two structured synchronization cadences:

```
┌─────────────────────────────────────────────────────────────┐
│ DAILY ASYNCHRONOUS CHECK-IN (Discord / Chat)                │
│ By 10:00 AM: 3 bullets (Completed, Working On, Blockers)   │
└─────────────────────────────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ WEEKLY INTEGRATION & MILESTONE SYNC (Saturdays, 60 Minutes) │
│ - 15m Timeline Review | 20m Live Demo | 15m Contracts | 10m Plan │
└─────────────────────────────────────────────────────────────┘
```

### 2.1 Daily Asynchronous Standup (Mon–Fri by 10:00 AM)
Each member posts a concise 3-bullet update in the team chat (`#general-sync`):
1. **Completed Yesterday:** What phase tasks or commits were completed (with PR reference).
2. **Planned Today:** What specific task is targeted for today.
3. **Blockers / Dependencies:** Any contract ambiguity, dependency hold, or technical impediment.

*Example Standup Update:*
> **M2 (Tracking / Rules):**
> 1. Completed unit tests for Ray-Casting PIP algorithm on concave polygons (PR #14 merged).
> 2. Today: Integrating dwell-time accumulation logic for Rule 01 (Restricted Zone).
> 3. Blocker: Need M1's `mock_detections_corridor.json` to verify normalized coordinate bounds.

### 2.2 Weekly Integration & Milestone Sync (Saturdays, 60 Minutes)
Held weekly in-person or via voice call to maintain alignment:
- **00–15 min: Master Timeline Audit:** Review current week progress against [Master Timeline (`00_MASTER_TIMELINE.md`)](../04_IMPLEMENTATION_PLAN/00_MASTER_TIMELINE.md) milestones (M0–M11).
- **15–35 min: Live Pipeline Demonstration:** Vaibhav and module leads run the latest integrated build on `develop` to inspect walking skeleton health.
- **35–50 min: Interface & Technical Decision Alignment:** Review any proposed contract updates or ADR candidates.
- **50–60 min: Next Sprint Commitments:** Confirm task assignments and milestone readiness for the upcoming week.

---

## 3. Phase Progression & Handoff Lifecycle

Work proceeds according to a disciplined 4-step lifecycle across all implementation tracks:

```
[1. Phase Kickoff] ──▶ [2. Active Sprint] ──▶ [3. Peer Verification] ──▶ [4. Integration Handoff]
 (Review Prerequisites)   (Code, Test, Standup)  (PR Review & Acceptance) (Downstream Validation)
```

### Step 1: Before Starting a Phase (Prerequisites Check)
- Read the relevant phase markdown file (e.g. `PHASE_05_RESTRICTED_ZONE_RULE.md`).
- Verify required upstream inputs (e.g. Does M2 have M1's `DetectionBatch` DTO or mock fixture ready?).
- Confirm that required development environment packages are installed.

### Step 2: During Active Work (Communication & Guardrails)
- Adhere strictly to the branch naming strategy (`feature/<track>-<task>`) as defined in [Git Workflow (`GIT_WORKFLOW.md`)](GIT_WORKFLOW.md).
- Keep changes scoped to the assigned phase. Do not refactor another member's module without prior alignment.
- If an unforeseen blocker or interface limitation arises, post immediately in `#general-sync` (do not wait days).

### Step 3: Before Handoff (Author Acceptance Verification)
- Author verifies all items in [Definition of Done (`DEFINITION_OF_DONE.md`)](DEFINITION_OF_DONE.md) are met.
- Ensure all local unit and module test suites pass with zero regressions.
- Open a Pull Request with completed PR template and assign peer reviewers.

### Step 4: After Handoff (Downstream Integration Validation)
- The receiving downstream engineer pulls the merged `develop` branch and tests the adapter against their consumer code:
  - *M1 $\to$ M2 Handoff:* M2 confirms `DetectionAdapter` feeds ByteTrack smoothly.
  - *M2 $\to$ M4 Handoff:* Vaibhav confirms `PotentialViolationPayload` persists to database and triggers clipping.
  - *M4 $\to$ M3 Handoff:* M3 confirms REST endpoints and WebSocket alert toasts function on the dashboard.

---

## 4. Communication Channels & Information Hygiene

To prevent fragmented communication and lost decisions, the team organizes discussions into dedicated channels:

| Channel / Tool | Purpose & Protocol | Permitted Content |
|---|---|---|
| **`#general-sync`** | Daily async standups, meeting notes, project announcements. | High-level status, scheduling, blockers, milestone achievements. |
| **`#m1-perception`** | M1 YOLO training, dataset annotations, Roboflow exports. | Detection accuracy, bounding box formats, dataset splits. |
| **`#m2-tracking-rules`**| M2 ByteTrack tuning, spatial math, rule state machines. | Trajectory buffers, polygon math, rule threshold calibration. |
| **`#m3-frontend`** | M3 React UI, component styling, canvas drawing, video UX. | UI wireframes, client-side state, Axios integration, CSS. |
| **`#m4-backend-sys`** | Vaibhav's backend services, SQLite/Postgres DB, FFmpeg, pipeline. | REST schemas, Alembic migrations, pipeline runner scripts. |
| **GitHub Issues / Projects**| Authoritative task board, bug tracking, and PR reviews. | Formal tasks, bug reports, diff reviews, code comments. |
| **Shared Cloud Drive** | Heavy media repository (raw CCTV clips, model weight files). | Video files $> 50\text{ MB}$, dataset zip archives. (Never committed to Git). |

---

## 5. Interface Changes & Non-Unilateral Governance

Interfaces defined in [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](../02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md) represent binding agreements between teammates.

> [!WARNING]
> **No Unilateral Interface Modifications:** No engineer may rename a JSON field, alter bounding box coordinate formats, change a REST route, or alter an enum value without prior agreement from affected teammates.

### Protocol for Proposing an Interface Modification:
1. **Identify Affected Parties:** Determine who produces the data and who consumes it (e.g. M2 changing a violation payload field affects Vaibhav/M4).
2. **Post in `#general-sync`:** Detail what needs to change, why the current contract is insufficient, and the proposed new structure.
3. **Consensus Required:** Both upstream producer and downstream consumer must explicitly agree. Vaibhav reviews the impact on end-to-end integration.
4. **Update Documentation First:** Submit a PR modifying `MODULE_INTERFACE_CONTRACT.md` before changing code.
5. **Coordinated Code Update:** Both members update their respective serialization/deserialization code in synchronized feature branches.

---

## 6. Asking for Help & Collaborative Pair Programming

When a team member encounters a difficult technical hurdle:
1. **The 60-Minute Rule:** If stuck on an unexpected bug, algorithm error, or setup issue for more than 60 minutes, **stop struggling in isolation** and ask the team.
2. **How to Ask for Help Effectively:**
   - State what you are trying to accomplish.
   - Describe the exact error message or unexpected behavior.
   - Summarize what you have already attempted.
   - Provide the branch name and commit hash so peers can reproduce it locally.
3. **Pair Programming Sessions:** For complex cross-cutting tasks (e.g. connecting M1 detector directly to M2 tracker in-memory, or debugging WebSocket handshake between M3 and M4), members schedule 30-to-45-minute focused pair programming calls with screen sharing.

---

## 7. Integration Coordination & Vaibhav's Role

Vaibhav (M4) holds primary responsibility for system integration and backend stability. The team coordinates with Vaibhav through clear boundaries:

- **What Vaibhav Coordinates:**
  - Maintaining the master integration pipeline (`pipeline_runner.py`).
  - Verifying that incoming PRs into `develop` do not break cross-module contracts.
  - Ensuring the local database and backend server boot cleanly across team machines.
  - Executing weekly integration smoke tests prior to Saturday syncs.
- **What Vaibhav Does NOT Do:**
  - Vaibhav does not act as an all-powerful dictator; architectural decisions are made by team consensus.
  - Vaibhav does not fix bugs inside M1's YOLO training scripts or M3's React UI layout. Each engineer owns their code.

---

## 8. Team Health, Workload Rebalancing & Anti-Burnout

In academic major projects, personal academic workloads (exams, lab assignments, submissions) fluctuate:

### 8.1 Detecting Workload Imbalances
During weekly syncs, the team actively reviews board health to detect:
- **Overloaded Member:** An engineer assigned $> 3$ complex tasks simultaneously.
- **Blocked Member:** An engineer unable to proceed due to an upstream dependency delay.
- **Idle Dependency:** A finished component waiting days for peer review or downstream pickup.
- **Orphaned Work:** Necessary integration scripts or documentation nobody has claimed.

### 8.2 Safe Workload Redistribution Protocol
If an engineer is temporarily overwhelmed by university exams or illness:
1. The member notifies the group in advance during daily standup.
2. The team reviews the member's active tasks.
3. Supporting tasks (writing unit tests, dataset labeling, preparing documentation, formatting JSON fixtures) may be temporarily reassigned to another teammate.
4. **Core Technical Ownership Remains Preserved:** The module owner retains architectural authority over their subsystem upon return.

---

## 9. Pre-Milestone & Demo Preparation Rhythm

Demonstrations before college guides, project committees, and external evaluators require flawless execution. The team follows a strict 72-hour countdown:

```
T-72 Hours: Feature Freeze ──▶ T-48 Hours: Full E2E Audit ──▶ T-24 Hours: Dry Run & Fallback Check
```

- **T-Minus 72 Hours (Feature Freeze):** No new features may be merged into `develop` or `main`. All open feature PRs are paused.
- **T-Minus 48 Hours (Full Regression & Soak Audit):** Vaibhav runs the 60-minute continuous pipeline soak test on `develop`. M3 audits dashboard rendering. M1 and M2 verify detection accuracy on benchmark footage.
- **T-Minus 24 Hours (Dress Rehearsal & Dry Run):**
  - Merge `develop` into `main` and apply official milestone release tag (e.g. `v1.0-final-demo`).
  - Perform a complete simulated presentation dry-run where each member speaks to their module.
  - Verify that local offline fallback video feeds (`USE_SIMULATED_FEED=true`) are tested and ready in case live campus network drops.

---

## 10. Living Documentation Governance

Documentation is our authoritative project baseline, not a disposable academic formality:
- Whenever an architectural decision is approved, it must be recorded in [Architectural Decision Records (`TECHNICAL_DECISION_LOG.md`)](TECHNICAL_DECISION_LOG.md).
- Whenever an API endpoint or DTO field changes, the author must update [Backend API Specification (`BACKEND_API_SPEC.md`)](../02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md) or [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](../02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md) in the same Pull Request.
- Documentation pull requests are reviewed with the same diligence as production code.
