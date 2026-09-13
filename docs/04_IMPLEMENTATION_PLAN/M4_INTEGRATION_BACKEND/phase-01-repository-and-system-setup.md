# Phase 01: Repository and System Setup

**Track:** M4 — Integration / Backend (Vaibhav)
**Depends on:** None (foundational)
**Unblocks:** All M4 phases, cross-team collaboration

---

## Purpose
Initialize the monorepo workspace, Git conventions, pre-commit hooks, and shared dependency baseline.

## Tasks
- [ ] 1.1: Create monorepo structure: `services/ai/`, `services/tracking/`, `services/backend/`, `services/frontend/`, `docs/`.
- [ ] 1.2: Configure Git: `.gitignore`, branch naming (`main`, `develop`, `feature/mX-*`).
- [ ] 1.3: Set up pre-commit hooks (linting, formatting).
- [ ] 1.4: Create root `readme.md` with project overview and setup instructions.
- [ ] 1.5: Configure shared Python version (3.10) and Node version.

## Acceptance Criteria
- [ ] Repo clones and builds cleanly.
- [ ] Pre-commit hooks run on all commits.
- [ ] Each service directory has its own `requirements.txt` or `package.json`.

## Done When
Any team member can clone, install, and run pre-commit hooks with zero manual configuration.
