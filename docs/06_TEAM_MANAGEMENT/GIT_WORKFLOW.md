# Team Git Workflow & Repository Management Guide

**Project Title:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Document ID:** `GIT_WORKFLOW.md`  
**Status:** Authoritative Repository & Collaboration Governance  
**Version:** 2.0.0  
**Target Audience:** 4-Member B.Tech Engineering Team  
**Integration & Repository Lead:** Vaibhav — M4: Integration / Backend / System Engineer  

---

## 1. Purpose

### 1.1 Why Our Team Needs a Strict Git Workflow
We are a 4-person student team building an end-to-end AI surveillance system consisting of computer vision models (M1), tracking algorithms (M2), a React web dashboard (M3), and a FastAPI backend with relational databases (M4 — Vaibhav). 

Without a shared workflow, teammates will inevitably overwrite each other's files, break running code on `main`, lose work, or push massive multi-gigabyte video files that freeze the repository. Git provides a structured safety net, ensuring:
- **Zero Accidental Overwrites:** Every engineer works in an isolated workspace (branch) without interfering with others.
- **Traceability & History:** Every line of code has an author, a timestamp, and an explanation of *why* it was added.
- **Rollback Safety:** If a change breaks the system, we can instantly return to the previous working version with zero panic.
- **Asynchronous Independence:** M1 can train YOLO models, M2 can tune ByteTrack heuristics, M3 can build UI layouts, and Vaibhav can architect database schemas simultaneously without waiting for one another.

### 1.2 Why Nobody Modifies `main` Directly
The `main` branch is our institutional source of truth. At any given moment, the code on `main` must be runnable, clean, and ready to demonstrate to project evaluators and professors. 
Directly pushing untested code to `main` turns a minor bug into a project-wide blocker. Therefore:
- Direct pushes to `main` are disabled.
- Code enters `main` only after it is tested, reviewed, and validated.

### 1.3 How Vaibhav / M4 Coordinates Integration
Vaibhav is responsible for keeping all four modules compatible. However, **Vaibhav is not a substitute for peer testing, nor is he required to write or fix everyone else's code**. Instead, Vaibhav acts as the repository coordinator:
- Ensuring Pull Requests follow interface contracts (`MODULE_INTERFACE_CONTRACT.md`).
- Checking that cross-module dependencies do not break the end-to-end pipeline.
- Overseeing scheduled merges into the integration branch.

---

## 2. Repository Structure

We adopt a streamlined, low-overhead branching model suited specifically for a 4-person academic team:

```
main (Production / Evaluator-Ready / Demo Baseline)
  │
  └── develop (Active Integration Branch: Feature Staging & Testing)
        │
        ├── feature/m1-dataset-curation
        ├── feature/m2-bytetrack-integration
        ├── feature/m3-dashboard-layout
        └── feature/m4-database-schema
```

### 2.1 Branch Definitions & Ownership
1. **`main` (Protected Production Branch):**
   - **What it represents:** Evaluator-ready, stable milestone releases (e.g. Milestone 1 Core, Milestone 2 Full Rules, Final Demo).
   - **Who works here:** Nobody commits directly. Only Vaibhav (Integration Lead) merges tested builds from `develop` into `main` at scheduled milestone checkpoints.
2. **`develop` (Active Integration Branch):**
   - **What it represents:** The unified staging environment where completed phase tasks converge.
   - **Who works here:** Nobody commits directly. All engineers merge feature branches into `develop` via peer-reviewed Pull Requests (PRs).
3. **`feature/*` (Working Branches):**
   - **What it represents:** Isolated development sandboxes for individual phases or specific tasks.
   - **Who works here:** Created by individual engineers (M1, M2, M3, M4) off `develop`.

---

## 3. Branching Strategy

### 3.1 Naming Conventions
Branch names must be lower-case, hyphen-separated, and include the module prefix:

| Branch Type | Format | Real Project Example |
|---|---|---|
| **Perception (M1)** | `feature/m1-<descriptor>` | `feature/m1-yolo-inference-pipeline` |
| **Tracking / Rules (M2)** | `feature/m2-<descriptor>` | `feature/m2-restricted-zone-rule` |
| **Frontend UI (M3)** | `feature/m3-<descriptor>` | `feature/m3-evidence-player` |
| **Backend / Sys (M4)** | `feature/m4-<descriptor>` | `feature/m4-violation-api-endpoints` |
| **Bug Fixes** | `fix/<track>-<descriptor>` | `fix/m2-kalman-division-by-zero` |
| **Documentation** | `docs/<descriptor>` | `docs/timeline-sync-update` |
| **Integration Staging** | `integration/<milestone>` | `integration/milestone-1-walking-skeleton` |

### 3.2 Branch Lifecycle Rules
- **Create From:** Always branch off the latest `develop`.
- **Lifespan:** Branches should be short-lived (1 to 4 days max). Long-lived branches drift apart from the rest of the codebase and cause painful merge conflicts.
- **Scope Limit:** One branch = One logical task or implementation phase. If a branch takes more than 4 days, split it into smaller sub-tasks (e.g., split `feature/m3-full-ui` into `feature/m3-layout-shell` and `feature/m3-incident-table`).
- **Never Commit Directly to `main` or `develop`:** All changes must arrive via a Pull Request.

---

## 4. Daily Workflow — Step by Step

Follow this exact sequence whenever you sit down to work:

```
[1. Switch to develop] ──▶ [2. Pull latest] ──▶ [3. Branch out] ──▶ [4. Code & Test]
                                                                          │
[8. Merge PR] ◀── [7. Review & Approve] ◀── [6. Open PR] ◀── [5. Commit & Push]
```

### Step 1: Switch to `develop`
Make sure you are on the integration branch before starting:
```bash
git switch develop
```
*Why:* You must always start your new feature from the most up-to-date team code.

### Step 2: Download Latest Team Changes
```bash
git pull origin develop
```
*Why:* Your teammates may have merged new work since yesterday. Starting from an outdated base guarantees conflicts later.

### Step 3: Create Your Feature Branch
```bash
git switch -c feature/m2-restricted-zone-rule
```
*Why:* The `-c` flag creates and switches to your new branch in one safe step.

### Step 4: Do Your Work Locally
Write code, add tests, run them locally, and make sure everything passes.

### Step 5: Stage and Commit Small Logical Changes
```bash
git status
git add src/rules/restricted_zone.py tests/test_restricted_zone.py
git commit -m "Implement point-in-polygon ray-casting for restricted zone rule"
```
*Why:* Check `git status` before committing to avoid staging unintended files (like temporary videos or `.env`). Commit related files together with a clear message.

### Step 6: Push Your Branch to GitHub
```bash
git push -u origin feature/m2-restricted-zone-rule
```
*Why:* The `-u origin <branch>` sets up tracking so subsequent pushes only require typing `git push`.

### Step 7: Open a Pull Request (PR) on GitHub
Go to the repository on GitHub. You will see a prompt: *"Compare & pull request"*. Click it, select `develop` as the base branch, fill out the PR template, and assign a reviewer.

### Step 8: Peer Review & Required Changes
Reviewers test the branch or inspect the diff. If adjustments are requested, edit files locally on your branch, commit them, and push:
```bash
git add src/rules/restricted_zone.py
git commit -m "Address review feedback: add 2-second dwell timer persistence"
git push
```
The PR will automatically update with your new commits.

### Step 9: Merge into `develop`
Once approved, click **Squash and merge**.

### Step 10: Clean Up
Delete your merged branch on GitHub, then clean up your local machine:
```bash
git switch develop
git pull origin develop
git branch -d feature/m2-restricted-zone-rule
```
*Why:* Deleting merged branches prevents clutter and confusion on your local machine.

---

## 5. First-Day Setup

Every team member must perform this one-time setup on their machine:

### 5.1 Step 1: Verify Git Installation
Open PowerShell or your terminal and run:
```bash
git --version
```
Expected output: `git version 2.x.x` (if not installed, install Git from [git-scm.com](https://git-scm.com)).

### 5.2 Step 2: Configure Your Git Identity
Configure your full name and the email associated with your GitHub account:
```bash
git config --global user.name "Vaibhav Gupta"
git config --global user.email "your_github_email@example.com"
git config --global init.defaultBranch main
git config --global core.autocrlf true
```
*Why:* On Windows, `core.autocrlf true` prevents Git from converting Linux line endings (`LF`) to Windows line endings (`CRLF`), avoiding phantom diffs across Python and TypeScript files.

### 5.3 Step 3: Clone the Repository
Clone the project repository to your local workspace:
```bash
git clone https://github.com/vaibhv19/Smart-Survellience-System.git
cd Smart-Survellience-System
```

### 5.4 Step 4: Verify Existing Branches
Check your current branch:
```bash
git branch -a
```
You should see `* main` and `remotes/origin/develop`.

### 5.5 Step 5: Test Branch Creation (Dry Run)
Verify you can create a test branch and switch back safely:
```bash
git switch -c feature/m4-setup-verification
git switch develop
git branch -d feature/m4-setup-verification
```

---

## 6. Commit Workflow

### 6.1 What Makes a Good Commit
- **Atomic:** Each commit should represent one logical change (e.g. *"Add letterbox resizing helper"* instead of *"Add letterbox, start database schema, and modify camera table"*).
- **Tested:** Never commit code that causes syntax errors or breaks basic unit tests.
- **Frequent:** Commit after completing each small logical sub-task (e.g. 2 to 5 commits per feature branch).

### 6.2 Commit Message Format
Use simple, imperative language (start with a verb in present tense):

| Format | Meaning |
|---|---|
| `Add <feature>` | New functionality or file created |
| `Fix <bug>` | Bug or calculation error resolved |
| `Update <component>` | Existing logic modified or improved |
| `Refactor <module>` | Code restructured without changing external behavior |
| `Test <suite>` | Unit tests or integration test cases added |
| `Docs <topic>` | Markdown documentation or comments updated |

### 6.3 Good vs. Bad Commit Message Examples

```
GOOD COMMIT MESSAGES:
✔ "Add normalized coordinate validator for detection input adapter"
✔ "Implement Ray-Casting PIP algorithm for restricted zone"
✔ "Add JWT authentication endpoint to FastAPI backend"
✔ "Fix bounding box coordinate clipping on image boundary"
✔ "Update PR template with integration testing checklist"

BAD COMMIT MESSAGES:
✖ "fixed bug" (Which bug? Where?)
✖ "changes" (Vague and unhelpful)
✖ "WIP" (Never push work-in-progress to shared branches)
✖ "updated code for college presentation final final v2" (Unprofessional and chaotic)
✖ "asdfghjkl" (Completely unacceptable)
```

---

## 7. Pull Request (PR) Workflow

A Pull Request (PR) is a formal request to merge code from your working feature branch into `develop`. It provides a dedicated web interface where teammates can inspect diffs, leave line-by-line comments, and verify test results before code touches the shared baseline.

### 7.1 When to Open a PR
- When your feature branch is complete, tested locally, and meets the phase goals.
- When you want early design feedback from a teammate before finishing (in this case, prefix title with `[DRAFT]`).

### 7.2 Standard PR Description Template
Copy and paste this template into every GitHub Pull Request description:

```markdown
## 1. Subsystem & Task
- **Module:** [M1 Perception / M2 Rules / M3 Frontend / M4 Backend & System]
- **Phase Document:** [e.g. Phase 05: Restricted-Zone Rule]
- **Summary:** Briefly explain what this PR accomplishes.

## 2. Changes Made
- Added `RestrictedZoneRule` class in `src/rules/restricted_zone.py`.
- Implemented ray-casting point-in-polygon algorithm.
- Added synthetic test fixture validating 2.0s dwell persistence.

## 3. Interface Contract Verification
- [ ] Conforms to `MODULE_INTERFACE_CONTRACT.md` Contract 5 (`PotentialViolationPayload`).
- [ ] No undocumented changes to data schemas, column names, or API routes.

## 4. Testing Performed
- [ ] Unit tests added and passing locally (`pytest tests/test_restricted_zone.py`).
- [ ] Verified on benchmark video clip (`corridor_test_01.mp4`).
- [ ] Zero lint/formatting errors.

## 5. Visual Evidence (Screenshots / CLI Output)
[Paste terminal test output or UI screenshot here if applicable]

## 6. Known Limitations / Open Items
- None (or note any temporary hardcoded values).
```

---

## 8. Code Review Rules

Code review is a collaborative quality check, not an academic exam. The goal is to catch mistakes early while keeping development moving smoothly.

### 8.1 Core Principles
1. **Respectful & Constructive:** Point out issues with the code, never the person. Suggest solutions (e.g. *"Should we add a check here for empty bounding boxes to prevent index errors?"*).
2. **Review Promptly:** Aim to review pending PRs within 24 hours so teammates are not blocked.
3. **Focus on Substance:** Check algorithm logic, edge cases (e.g. empty lists, zero division, missing timestamps), and contract compatibility rather than trivial personal styling preferences.
4. **Author Retains Responsibility:** Getting an approval does not excuse the author from making sure their code works in real life.
5. **Shared Burden:** Vaibhav must not be the bottleneck reviewing every minor change. Review duties are shared based on module dependencies.

---

## 9. Who Reviews What (Review Matrix)

To distribute review work fairly and protect cross-module interfaces, follow this assignment matrix:

| Module Under Review | Primary Reviewer | Secondary / Integration Reviewer | Review Focus |
|---|---|---|---|
| **M1 — Perception (YOLO)** | **M2 (Rules)** | Vaibhav (M4) | DTO format (`DetectionBatch`), coordinate normalization $[0.0, 1.0]$, inference FPS, memory footprint. |
| **M2 — Tracking & Rules** | **M1 (Perception)** | Vaibhav (M4) | Contract 1 input compatibility, Contract 5 event output schema, deduplication timers, math edge cases. |
| **M3 — Frontend UI** | **Vaibhav (M4)** | M2 or M1 | API contract compatibility (`BACKEND_API_SPEC.md`), non-punitive UI copy, error/loading state handling. |
| **M4 — Backend / System** | **M3 (Frontend)** | M2 or M1 | REST response schemas, WebSocket broadcast formats, database query performance, Docker readiness. |

> [!TIP]
> When Vaibhav opens an M4 PR (such as database migrations or API endpoints), **M3 (Frontend)** reviews it to ensure the endpoints match what the UI expects, and **M2** reviews event ingestion endpoints. This prevents Vaibhav from approving his own critical changes without peer oversight.

---

## 10. `main` & `develop` Branch Protection Settings

To prevent accidents, configure GitHub branch protection rules in the repository settings:

### Recommended GitHub Settings for `main`:
1. **Require a pull request before merging:** Enabled.
2. **Require approvals:** At least 1 review required.
3. **Dismiss stale pull request approvals when new commits are pushed:** Enabled.
4. **Do not allow bypassing the above settings:** Enabled.
5. **Do not allow force pushes (`git push --force`):** Blocked for everyone.
6. **Do not allow deletions:** Blocked.

### Recommended GitHub Settings for `develop`:
1. **Require a pull request before merging:** Enabled.
2. **Require approvals:** At least 1 review required.
3. **Do not allow force pushes:** Blocked for everyone.

*Note for Urgent Hotfixes:* Even if a bug is found 10 minutes before a professor review, **do not disable branch protection**. Open a hotfix PR from `fix/<name>`, have a teammate approve it on Discord in 2 minutes, and merge properly. Hasty direct pushes during panic are the #1 cause of broken demo builds.

---

## 11. Merge Strategy: Squash and Merge

Our team strictly standardizes on **Squash and Merge** for all Pull Requests into `develop`.

```
feature branch:  -- commit A -- commit B -- commit C --
                                                       \
develop branch:  ────────────────────────────────────── [Squashed Commit A+B+C] ──
```

### Why Squash and Merge is Ideal for Our Team:
1. **No Clutter on `develop`:** During development, an engineer might make 6 commits (*"typo fix"*, *"test run 2"*, *"wip"*). Squash and merge condenses all 6 commits into **one single, clean commit** on `develop`.
2. **Linear, Readable History:** Makes tracking feature completion effortless during weekly supervisor meetings.
3. **Trivial Reversibility:** If a feature turns out to be broken, Vaibhav can revert the entire feature by reverting just **one commit** using GitHub’s one-click "Revert" button.

---

## 12. Merge Conflicts: How to Resolve Safely

A merge conflict happens when two teammates edit the exact same lines of the same file in different branches. Git pauses and asks: *"Which version do you want to keep?"*

### 12.1 The Cardinal Rule of Merge Conflicts
> [!CAUTION]
> **NEVER** blindly accept "Incoming" or "Current" without reading both snippets.
> **NEVER** delete your teammate's logic because you don't recognize it. If in doubt, hop on a 5-minute Discord call with the author and resolve it together.

### 12.2 Step-by-Step Conflict Resolution Procedure
If GitHub reports that your PR has conflicts with `develop`:

1. **Update your local `develop`:**
   ```bash
   git switch develop
   git pull origin develop
   ```
2. **Switch to your feature branch:**
   ```bash
   git switch feature/m2-phone-rule
   ```
3. **Merge `develop` into your feature branch:**
   ```bash
   git merge develop
   ```
   Git will notify you: `CONFLICT (content): Merge conflict in src/config.py`.
4. **Open the conflicted file in VS Code:**
   You will see conflict markers:
   ```python
   <<<<<<< HEAD (Your Branch)
   PHONE_USAGE_DWELL_SECONDS = 3.0
   =======
   PHONE_USAGE_DWELL_SECONDS = 2.5
   RESTRICTED_ZONE_DWELL_SECONDS = 2.0
   >>>>>>> develop (Incoming Changes from Team)
   ```
5. **Resolve the Conflict Manually:**
   Delete the marker lines (`<<<<<<<`, `=======`, `>>>>>>>`) and keep the correct combined code:
   ```python
   PHONE_USAGE_DWELL_SECONDS = 3.0
   RESTRICTED_ZONE_DWELL_SECONDS = 2.0
   ```
6. **Test Your Code:**
   Run your unit tests locally to make sure the combined code actually runs without syntax errors.
7. **Commit the Resolution and Push:**
   ```bash
   git add src/config.py
   git commit -m "Resolve merge conflict with develop in config.py"
   git push origin feature/m2-phone-rule
   ```
   Your PR on GitHub will now show: *"This branch has no conflicts with the base branch"* and is ready to merge.

---

## 13. Keeping Branches Updated

Do not work in an isolated feature branch for a week without checking what your teammates have done. 

### Best Practice Rhythms:
- **Every Morning:** Before writing code, pull `develop` into your active feature branch:
  ```bash
  git switch feature/my-branch
  git fetch origin
  git merge origin/develop
  ```
- **Before Opening a PR:** Always merge the latest `develop` into your branch first and run all local tests. This guarantees zero surprise conflicts when your PR is reviewed.

---

## 14. Rebase Policy: Strictly Discouraged for Beginners

**Rule: Do NOT use `git rebase` on shared branches.**

### Why Rebase is Dangerous for Our Team:
- Rebasing rewrites Git commit history. If you rebase a branch that someone else has checked out, you desynchronize their local history and cause severe errors.
- A failed rebase leaves you in a detached `HEAD` state where commits can easily appear lost.
- Plain `git merge origin/develop` preserves all history safely and reversibly.
- **`git push --force` is strictly prohibited on all team branches.**

---

## 15. Handling Mistakes & Failed Changes

Everyone makes mistakes in Git. Here is how to fix them calmly without data loss:

### 15.1 "I broke my local code and want to discard uncommitted changes"
If you haven't committed yet and want to restore a file to its clean state:
```bash
git restore src/rules/restricted_zone.py
```
*Note:* This permanently discards uncommitted edits in that file.

### 15.2 "I accidentally committed a file I didn't mean to, but haven't pushed"
To undo the commit while keeping your work intact in your files:
```bash
git reset --soft HEAD~1
```
Now unstage the file (`git restore --staged <file>`) and commit again properly.

### 15.3 "A merged PR on `develop` broke the system"
Do not try complicated Git history surgery. Use GitHub’s built-in Revert:
1. Open the merged PR on GitHub.
2. Scroll to the bottom and click the **Revert** button.
3. This creates a clean new PR that reverses the broken code.
4. Merge the revert PR. The system is instantly back to a working state.
5. The author can fix the issue on their feature branch at their own pace.

### 15.4 "I accidentally committed a huge file or secret"
Stop immediately. Do **not** push to GitHub. Alert Vaibhav on Discord. Run:
```bash
git reset --soft HEAD~1
git restore --staged <sensitive_or_huge_file>
```
Add the file to `.gitignore`, and re-commit.

---

## 16. What Stays Out of Git: Datasets, Models, Videos & Secrets

Git is designed for text and code, **not large binary media or sensitive credentials**. Committing heavy files permanently bloats repository clone sizes and slows down everyone's machines.

### 16.1 Prohibited Git Artifacts
The following items must **NEVER** be committed to Git:
1. **Raw CCTV & Benchmark Videos:** `.mp4`, `.avi`, `.mkv` files (store in shared Google Drive / OneDrive).
2. **Deep Learning Model Weights:** `.pt`, `.onnx`, `.engine` files $> 50\text{ MB}$ (store on shared drive or release asset storage; only keep lightweight baseline config files).
3. **Image Datasets & Annotations:** Roboflow zip archives, raw JPEG bursts (keep in local `data/` directory, excluded via `.gitignore`).
4. **Compiled Artifacts & Caches:** `__pycache__/`, `node_modules/`, `.pytest_cache/`, `dist/`, `.vite/`.
5. **Virtual Environments:** `venv/`, `.venv/`, `env/`.
6. **Secrets & Credentials:** `.env`, API secret keys, database passwords, JWT private salts.

### 16.2 Standard `.gitignore` Reference
Ensure your root `.gitignore` includes:
```gitignore
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
.venv/
env/

# Node / React
node_modules/
dist/
.eslintcache

# Environment & Secrets
.env
.env.local
*.pem
*.key

# Data & Models (Heavy Binaries)
data/
datasets/
models/*.pt
models/*.onnx
models/*.engine
*.mp4
*.avi
*.mkv
evidence_storage/

# IDE & OS
.vscode/
.idea/
.DS_Store
Thumbs.db
```

---

## 17. Directory Ownership vs. Git Collaboration

Our architecture divides the codebase into clear domains, but **engineers do not own directories as personal private property**:

- **Perception Code (`src/perception/`):** Primary owner is M1. However, M2 may inspect adapters to verify tensor coordinate conversion.
- **Rule Engine Code (`src/rules/`, `src/tracking/`):** Primary owner is M2. However, M4 may review event emission hooks.
- **Frontend Code (`frontend/`):** Primary owner is M3. However, M4 may verify API service types (`api/types.ts`).
- **Backend & Integration Code (`backend/`, `src/integration/`):** Primary owner is Vaibhav (M4).

**Collaboration Guideline:** If your change touches another member's primary directory, **tag them on the PR** and ask for their review before merging.

---

## 18. Handling Interface Contract Changes

Our system relies on 8 frozen contracts defined in [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](../02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md).

> [!WARNING]
> **Strict Contract Rule:** No engineer may unilaterally change an existing payload field name, bounding box normalization rule, enum value, or REST endpoint route.

If a requirement change makes modifying an interface unavoidable:
1. **Initiate Discussion:** Post the proposed change in the `#general-sync` channel explaining *why* it is needed.
2. **Consensus:** Both the sender (upstream) and receiver (downstream) engineers must explicitly agree.
3. **Update Documentation First:** Submit a PR updating `MODULE_INTERFACE_CONTRACT.md` before changing code.
4. **Coordinated Update:** The author and affected peers update their respective codebases simultaneously so integration does not break.

---

## 19. Vaibhav's Integration & Repository Coordinator Workflow

As M4 (Integration / Backend / System Engineer), Vaibhav maintains the technical stability of the repository. Here is Vaibhav's concrete operating checklist:

```
[1. Review Project Board] ──▶ [2. Check Open PRs] ──▶ [3. Verify Contract Compliance]
                                                                  │
[6. Tag Release Milestone] ◀── [5. Merge develop to main] ◀── [4. Run Pipeline Smoke Test]
```

### 19.1 Daily Responsibilities
1. **Check Open Pull Requests:** Inspect GitHub PRs at the start and end of the day. Ensure PRs have valid descriptions and passing local tests.
2. **Verify Contract Adherence:** When M1, M2, or M3 submit code touching communication boundaries, ensure field names match `MODULE_INTERFACE_CONTRACT.md`.
3. **Prevent Bottlenecks:** If a PR is stuck waiting for a peer review, remind the assigned teammate in the group chat.

### 19.2 Weekly Integration Verification (Before Saturday Sync)
1. **Pull Latest `develop` Locally:**
   ```bash
   git switch develop
   git pull origin develop
   ```
2. **Run the Integration Smoke Test:**
   Execute the master integration test script on mock video:
   ```bash
   python -m pytest tests/integration/test_walking_skeleton.py
   ```
3. **If the Integration Test Fails:**
   - Identify which recent PR introduced the breakage.
   - Tag the author on Discord: *"Hey [M1/M2/M3], PR #14 broke the mock video feed test. Let's fix forward or revert."*
   - Do **not** rewrite their code yourself unless it is a minor import/path mismatch. Empower them to fix their own subsystem.

### 19.3 Milestone Release to `main` (Every 2–3 Weeks)
When an agreed milestone is reached (e.g. Milestone 1 Core at Week 5):
1. Ensure all milestone phases are merged into `develop`.
2. Run full regression tests on `develop`.
3. Open a PR from `develop` into `main` titled: `Release: Milestone 1 - First Complete Vertical Slice`.
4. Merge `develop` into `main` and create a release tag (see Section 22).

---

## 20. Decision Tree: What to Do When a Branch Breaks

```
                   Is the error happening only on your machine?
                                 │
                 ┌───────────────┴───────────────┐
                YES                              NO
                 │                               │
       Check virtualenv,                 Does it fail only inside
       dependencies & local files        your module's unit tests?
       (Section 15.1)                            │
                                 ┌───────────────┴───────────────┐
                                YES                              NO
                                 │                               │
                       Module Owner fixes         Is it an inter-module
                       code logic & tests         interface mismatch?
                                                         │
                                         ┌───────────────┴───────────────┐
                                        YES                              NO
                                         │                               │
                               Consult affected peer             System / Pipeline
                               & update contract                 Integration failure
                               (Section 18)                      (Involve Vaibhav / M4)
```

---

## 21. Emergency & Demo-Day Workflow

Before presenting our system to professors, evaluators, or viva panels:

### 21.1 48-Hour Code Freeze Rule
- **T-Minus 48 Hours:** No new features may be merged into `develop` or `main`.
- Only critical, verified bug fixes may be submitted.
- The `main` branch is tagged with the demo version tag (e.g. `v1.0-final-demo`).

### 21.2 Pre-Demo Verification Checklist (Executed by Team)
- [ ] **Code Base:** Checked out directly on `main` branch.
- [ ] **Dependencies:** Fresh virtual environment verified with `pip install -r requirements.txt` and `npm install`.
- [ ] **Local Database:** SQLite migrations applied and pre-seeded with test proctor credentials (`admin` / `operator`).
- [ ] **Benchmark Video:** Local benchmark video (`corridor_test_01.mp4`) present in `benchmark_videos/`.
- [ ] **Model Weights:** Pretrained/custom weights verified in `models/best.pt`.
- [ ] **Offline Fallback Ready:** Pre-recorded incident evidence clips cached locally in case live RTSP camera feed drops during viva.

---

## 22. Release Tagging Strategy

Git tags mark specific historical commits as permanent milestone releases. Evaluators often ask to see our progression across the semester.

### 22.1 Official Project Milestone Tags

| Milestone Tag | Target Week | Description |
|---|---|---|
| `v0.1-contract-freeze` | Week 1 | Environment verified; interface schemas locked. |
| `v0.2-perception-baseline` | Week 2 | Baseline YOLOv8 & ByteTrack operating independently. |
| `v0.3-walking-skeleton` | Week 5 | **Milestone 1 Core:** Full vertical slice (M1 $\to$ M2 $\to$ M4 $\to$ M3). |
| `v0.4-full-rules` | Week 8 | Rules 01–06 active (Restricted Zone, Phone, Helmet, Crowd, Line, Movement). |
| `v0.5-system-convergence`| Week 10 | Complete automated pipeline runner, zone editor, and dashboard analytics. |
| `v1.0-final-demo` | Week 12 | Final academic defense build, frozen and benchmarked. |

### 22.2 How to Create and Push a Tag (Vaibhav Only)
```bash
git switch main
git pull origin main
git tag -a v0.3-walking-skeleton -m "Milestone 1 Core: End-to-end restricted area violation pipeline operational"
git push origin v0.3-walking-skeleton
```

---

## 23. Connecting Tasks to Git

We track our work using the GitHub Kanban Project Board (see [Task Tracking & Project Board Governance (`TASK_TRACKING.md`)](TASK_TRACKING.md)).

```
GitHub Issue / Task Card ──▶ Feature Branch ──▶ Commits ──▶ Pull Request ──▶ Task Moved to "Done"
```

### 23.1 Linking Commits to Tasks
In your commit messages or PR descriptions, reference the task issue number:
- `git commit -m "Implement point-in-polygon math (Closes #12)"`
- When the PR merges into `develop`, GitHub will automatically move Issue #12 into the **Done** column on our project board.

---

## 24. Beginner Git Command Cheat Sheet

Here are the only 12 Git commands you will need for daily work:

```bash
# 1. Check current status of modified/untracked files
git status

# 2. Switch to an existing branch
git switch <branch-name>

# 3. Create and immediately switch to a new branch
git switch -c <new-branch-name>

# 4. Download latest changes from GitHub for the current branch
git pull

# 5. Stage a file for the next commit
git add <path/to/file>

# 6. Stage all modified tracked files in the current folder
git add .

# 7. Save staged changes with an explanatory message
git commit -m "Descriptive summary of changes"

# 8. Push branch to GitHub (first time)
git push -u origin <branch-name>

# 9. Push subsequent commits to GitHub
git push

# 10. View recent commit history
git log --oneline -n 10

# 11. View unstaged changes in files
git diff

# 12. Safely discard uncommitted edits in a specific file
git restore <path/to/file>
```

> [!CAUTION]
> **Commands Beginners Must Avoid Without Senior / Team Guidance:**
> - `git reset --hard` (Deletes uncommitted code permanently)
> - `git push --force` (Overwrites repository history on GitHub)
> - `git clean -fd` (Deletes untracked files irreversibly)
> - `git rebase` (Rewrites commit timestamps and history)

---

## 25. Common Mistakes: "Do Not Do This"

| Mistake | Why It Causes Trouble | What to Do Instead |
|---|---|---|
| **Directly pushing to `main`** | Can break demo-ready code for the entire team. | Always branch out and open a Pull Request. |
| **Giant 1,000-line commits** | Impossible for teammates to review; impossible to debug if broken. | Make small, frequent commits (100–200 lines). |
| **Pushing raw videos / datasets** | Clones take 45 minutes; GitHub blocks repos $> 2\text{ GB}$. | Keep datasets local; share via Google Drive. |
| **Pushing `.env` files** | Exposes private passwords or tokens. | Put `.env` in `.gitignore`; share `.env.example`. |
| **Pushing `node_modules/` or `venv/`** | Uploads tens of thousands of third-party files. | Always ensure they are listed in `.gitignore`. |
| **Working for 5 days without pulling** | Guarantees painful merge conflicts at the end of the week. | Pull `origin/develop` every single morning. |
| **Silently renaming API fields** | Breaks frontend or tracking without warning. | Discuss interface changes in advance (Section 18). |
| **Blindly clicking "Resolve Conflict"** | Deletes teammate's code accidentally. | Read both snippets, test locally, or resolve together. |

---

## 26. Real-World Team Workflow Examples

### Example 1: M1 Implements Improved Phone Detection
1. **M1 branches out:**
   ```bash
   git switch develop
   git pull origin develop
   git switch -c feature/m1-phone-detection
   ```
2. M1 trains YOLO on custom phone images, adds coordinate normalization logic in `src/perception/detector.py`, and adds a unit test verifying Contract 1 compliance.
3. **M1 commits and pushes:**
   ```bash
   git add src/perception/ tests/test_detector.py
   git commit -m "Add fine-tuned phone detection class with normalized coordinates"
   git push -u origin feature/m1-phone-detection
   ```
4. M1 opens a PR into `develop`.
5. **Review:**
   - **M2** reviews the PR: Checks that detection labels match `"phone"` and bounding box coordinates are $[0.0, 1.0]$. Approves.
   - **Vaibhav (M4)** checks that no raw weights $> 50\text{ MB}$ were committed. Approves.
6. M1 merges via **Squash and Merge**.
7. M2 pulls `develop` into their tracking branch and begins writing the phone usage rule.

---

### Example 2: M3 Needs a New Incident Filter API from Vaibhav (M4)
1. M3 is building the incident history page and needs an endpoint to filter violations by camera ID: `GET /api/v1/violations?camera_id=CAM_01`.
2. M3 messages Vaibhav on Discord: *"Hey Vaibhav, can we add `camera_id` as an optional query param on the violation history endpoint?"*
3. Vaibhav checks [Backend REST & WebSocket API Specification (`BACKEND_API_SPEC.md`)](../02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md) and confirms it conforms to the specification.
4. Vaibhav branches out:
   ```bash
   git switch develop
   git pull origin develop
   git switch -c feature/m4-camera-filter-api
   ```
5. Vaibhav adds the query parameter in FastAPI and a test in `test_violations_api.py`.
6. Vaibhav pushes, opens a PR, and assigns **M3** as the reviewer.
7. M3 tests the endpoint against the frontend Axios client. Once verified, M3 approves the PR.
8. Vaibhav merges the PR into `develop`.

---

## 27. Definition of a Safe Merge

A Pull Request is considered **Safe to Merge** into `develop` only when all items on this checklist are satisfied:

- [ ] **Target Branch:** The base branch is set to `develop` (never `main` for feature PRs).
- [ ] **Single Focus:** The PR implements one clear task or phase.
- [ ] **No Prohibited Files:** No raw video files, weights $> 50\text{ MB}$, virtualenvs, or `.env` files are included in the diff.
- [ ] **Contract Compliance:** Any touched payloads adhere strictly to `MODULE_INTERFACE_CONTRACT.md`.
- [ ] **Passing Tests:** All local unit and integration tests run and pass without errors.
- [ ] **At Least One Peer Approval:** Reviewed and approved by the assigned peer reviewer.
- [ ] **Zero Unresolved Merge Conflicts:** The GitHub UI displays *"This branch has no conflicts with the base branch"*.
- [ ] **Author Confirms Functionality:** The author has executed a smoke test on their local machine.

---

## 28. "If You Are Confused": Step-by-Step Escalation Procedure

If you run into an unexpected Git error or don't know what to do next:

```
[1. STOP] ──▶ Do not run random commands from the internet or force-push!
   │
[2. CHECK] ──▶ Run: git status
   │           Read what branch you are on and what files are modified.
   │
[3. CONSULT] ─▶ Read Section 12 (Conflicts), Section 15 (Mistakes), or Section 24 (Cheat Sheet).
   │
[4. ASK] ─────▶ Ask the relevant module owner on Discord.
   │
[5. ESCALATE] ▶ If it affects integration or shared branches, alert Vaibhav (M4).
```

*Golden Rule:* As long as you do not use `--hard` or `--force`, **Git almost never permanently deletes code**. Take a breath, keep your local files safe, and solve it with your team.

---

## 29. Governance Consistency Check

This Git workflow has been cross-referenced and fully synchronized with all authoritative project governance documents:
- **Module Interface Contracts:** Enforces strict adherence to [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](../02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md) Contracts 1 through 8.
- **Team Responsibilities:** Aligns with [Team Responsibilities (`TEAM_RESPONSIBILITY.md`)](../03_WORK_SPLIT/TEAM_RESPONSIBILITY.md) regarding subsystem ownership and shared code review duties.
- **Master Timeline:** Matches the 12-milestone staging plan in [Master Timeline (`00_MASTER_TIMELINE.md`)](../04_IMPLEMENTATION_PLAN/00_MASTER_TIMELINE.md) (M0 through M11).
- **Task Tracking:** Directly feeds into the 6-stage Kanban board defined in [Task Tracking & Project Board Governance (`TASK_TRACKING.md`)](TASK_TRACKING.md).
- **Definition of Done:** Upholds all quality and review gates specified in [Definition of Done (DoD) & Quality Standards (`DEFINITION_OF_DONE.md`)](DEFINITION_OF_DONE.md).
- **Blocker Resolution:** Integrates with [Blocker Resolution & Escalation Framework (`BLOCKER_AND_ESCALATION.md`)](BLOCKER_AND_ESCALATION.md).
