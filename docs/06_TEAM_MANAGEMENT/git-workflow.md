# Team Git Workflow & Repository Management

**Integration Lead:** Vaibhav — M4

---

## Why Git Workflow Matters

Without shared conventions, teammates overwrite files, break `main`, lose work, or push multi-GB video files. Our workflow ensures:
- **Zero overwrites:** Isolated feature branches.
- **Traceability:** Every line has an author and explanation.
- **Rollback safety:** Instantly revert broken changes.
- **Parallel independence:** All 4 tracks work simultaneously.

---

## Branch Model

```
main (Evaluator-Ready / Demo Baseline)
  └── develop (Integration / Feature Staging)
        ├── feature/m1-yolo-inference-pipeline
        ├── feature/m2-restricted-zone-rule
        ├── feature/m3-evidence-player
        └── feature/m4-violation-api-endpoints
```

| Branch | Purpose | Who Merges |
|---|---|---|
| `main` | Stable milestone releases | Vaibhav only (from `develop`) |
| `develop` | Active integration staging | Anyone via approved PR |
| `feature/*` | Individual development sandboxes | Created by each engineer |

### Naming Conventions

| Type | Format | Example |
|---|---|---|
| Feature | `feature/m{X}-<descriptor>` | `feature/m2-restricted-zone-rule` |
| Bug Fix | `fix/<track>-<descriptor>` | `fix/m2-kalman-division-by-zero` |
| Docs | `docs/<descriptor>` | `docs/timeline-sync-update` |
| Integration | `integration/<milestone>` | `integration/milestone-1` |

### Branch Rules
- Always branch from latest `develop`.
- Short-lived: 1–4 days maximum.
- One branch = one logical task.
- Never commit directly to `main` or `develop`.

---

## Daily Workflow

```
1. git switch develop
2. git pull origin develop
3. git switch -c feature/m2-smoking-rule
4. Write code, run tests
5. git add <files> && git commit -m "Descriptive message"
6. git push -u origin feature/m2-smoking-rule
7. Open PR on GitHub → assign reviewer
8. Address review feedback → push updates
9. Squash and merge into develop
10. git switch develop && git pull && git branch -d feature/m2-smoking-rule
```

---

## First-Day Setup

```bash
git --version                                    # Verify installation
git config --global user.name "Your Name"
git config --global user.email "your@email.com"
git config --global init.defaultBranch main
git config --global core.autocrlf true           # Windows line endings
git clone https://github.com/vaibhv19/Smart-Survellience-System.git
cd Smart-Survellience-System
git branch -a                                    # Verify branches
```

---

## Commit Conventions

### Rules
- **Atomic:** One logical change per commit.
- **Tested:** Never commit breaking code.
- **Frequent:** 2–5 commits per feature branch.

### Message Format (Imperative Verb)

| Prefix | Use |
|---|---|
| `Add` | New functionality |
| `Fix` | Bug resolved |
| `Update` | Logic modified |
| `Refactor` | Restructured, no behavior change |
| `Test` | Tests added |
| `Docs` | Documentation updated |

```
✔ "Add normalized coordinate validator for detection adapter"
✔ "Implement PIP ray-casting for restricted zone rule"
✖ "fixed bug"          ← Which bug?
✖ "changes"            ← Vague
✖ "WIP"                ← Never push WIP
```

---

## Pull Request Workflow

### PR Description Template

```markdown
## Subsystem & Task
- **Module:** [M1 / M2 / M3 / M4]
- **Phase:** [Phase title]
- **Summary:** Brief description.

## Changes Made
- List of specific changes.

## Contract Verification
- [ ] Conforms to module-interface-contract.md.
- [ ] No undocumented schema changes.

## Testing
- [ ] Unit tests pass locally.
- [ ] Verified on benchmark data.
- [ ] Zero lint errors.

## Known Limitations
- None (or note temporary hardcoded values).
```

---

## Code Review

### Review Matrix

| PR From | Primary Reviewer | Secondary | Focus |
|---|---|---|---|
| **M1** | M2 | Vaibhav (M4) | DetectionBatch format, coords, FPS |
| **M2** | M1 | Vaibhav (M4) | Contract 1 input, Contract 5 output, math |
| **M3** | Vaibhav (M4) | M2/M1 | API compatibility, UI copy, error states |
| **M4** | M3 | M2/M1 | REST schemas, WS formats, DB performance |

### Review Principles
1. Respectful and constructive — critique code, not people.
2. Respond within 24 hours.
3. Focus on logic, edge cases, contracts — not style preferences.
4. Review burden is shared; Vaibhav is not the sole reviewer.

---

## Branch Protection (GitHub Settings)

### `main`
- Require PR before merge ✅
- Require 1 approval ✅
- Dismiss stale approvals on new commits ✅
- Block force pushes ✅
- Block deletions ✅

### `develop`
- Require PR before merge ✅
- Require 1 approval ✅
- Block force pushes ✅

> [!CAUTION]
> Even for urgent hotfixes: open a PR from `fix/<name>`, get a quick approval on Discord, and merge properly. **Never disable branch protection during panic.**

---

## Merge Strategy: Squash and Merge

```
feature:  -- A -- B -- C --
develop:  ───────────────── [Squashed A+B+C] ──
```

- Condenses messy feature commits into one clean commit.
- Linear, readable history for supervisor meetings.
- One-click revert if feature breaks.

---

## Merge Conflict Resolution

> [!CAUTION]
> **Never** blindly accept one side. Read both snippets. When in doubt, call the author for a 5-minute Discord sync.

```bash
git switch develop && git pull origin develop
git switch feature/m2-smoking-rule
git merge develop
# Resolve conflict markers (<<<<<<< / ======= / >>>>>>>)
# Test the merged code
git add <resolved-file> && git commit -m "Resolve merge conflict"
git push
```

---

## .gitignore Essentials

```gitignore
# Large media
*.mp4
*.avi
*.mkv
*.mov

# AI artifacts
ai/data/raw/
ai/models/pretrained/
ai/models/checkpoints/
*.pt
*.onnx

# Python
__pycache__/
*.pyc
.venv/
*.egg-info/

# Node
node_modules/
dist/

# Environment
.env
*.db

# IDE
.vscode/
.idea/
```

> [!WARNING]
> **Never** commit video files, model weights, or `.env` files. Use `.gitignore` from Day 1. If someone accidentally commits a 2GB video, the repo is permanently bloated.

---

## References
- [Collaboration Workflow](collaboration-workflow.md)
- [Task Tracking](task-tracking.md)
- [Definition of Done](definition-of-done.md)
