# Task Tracking & Project Board Governance

**Integration Lead:** Vaibhav — M4

---

## Task Hierarchy

```
SEMESTER MILESTONE (M0–M11)
  └── SUBSYSTEM PHASE (M1: 9, M2: 14, M3: 16, M4: 17)
      └── SPRINT TASK (GitHub Issue, 1–4 days)
          └── SUBTASK / PR CHECKLIST ITEM
```

1. **Milestone:** Strategic cross-track checkpoints (e.g., Milestone 1 at Week 5).
2. **Phase:** Module engineering chapters (e.g., M2 Phase 05: Restricted-Zone Rule).
3. **Sprint Task:** Concrete deliverable on the project board (e.g., `[M2-P05-T01] Implement PIP algorithm`).
4. **Subtask:** Fine-grained code steps in PR descriptions.

---

## Project Board (GitHub Projects Kanban)

```
[ Backlog ] → [ Ready ] → [ In Progress ] → [ Blocked ] → [ In Review (PR) ] → [ Done ]
```

### Column Definitions

| Column | Meaning | Entry Criteria | Exit Criteria |
|---|---|---|---|
| **Backlog** | Future work not yet scoped | Phase exists in implementation plan | Requirements clarified, dependencies identified |
| **Ready** | Scoped and unblocked | Prerequisites met, acceptance criteria written | Assigned to engineer, branch created |
| **In Progress** | Actively being coded | Branch exists, engineer working | Code complete, local tests pass |
| **Blocked** | Cannot proceed | Dependency unavailable or technical issue | Blocker resolved per escalation framework |
| **In Review** | PR submitted | PR opened against `develop` | Approved and merged |
| **Done** | Merged and verified | Merged to `develop`, tests pass | N/A |

---

## Sprint Task Naming Convention

```
[M{X}-P{YY}-T{ZZ}] {Descriptive Task Title}
```

Examples:
- `[M1-P02-T03] Annotate campus gate video frames`
- `[M2-P05-T01] Implement ray-casting PIP algorithm`
- `[M3-P07-T02] Build evidence video player component`
- `[M4-P08-T01] Implement violation ingestion service`

---

## Weekly Board Hygiene

1. **Monday:** Move cards from Backlog → Ready for the week's sprint.
2. **Daily:** Update In Progress tasks with status notes.
3. **Friday:** Close completed PRs; move Blocked items to escalation.
4. **Saturday Sync:** Review board health during weekly meeting.

---

## Task Card Template

```markdown
### [M{X}-P{YY}-T{ZZ}] Task Title
**Owner:** @engineer
**Phase:** Phase {YY} — {Phase Title}
**Priority:** HIGH / MEDIUM / LOW
**Estimated Effort:** X days

**Description:**
Brief technical description of the deliverable.

**Acceptance Criteria:**
- [ ] Criterion 1
- [ ] Criterion 2

**Dependencies:**
- Upstream: {dependency}
- Downstream: {who needs this}
```

---

## References
- [Master Timeline](../04_IMPLEMENTATION_PLAN/00-master-timeline.md)
- [Team Responsibilities](../03_WORK_SPLIT/team-responsibility.md)
- [Definition of Done](definition-of-done.md)
- [Git Workflow](git-workflow.md)
