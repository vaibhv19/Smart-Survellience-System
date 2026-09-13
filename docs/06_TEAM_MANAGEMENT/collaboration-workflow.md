# Collaboration & Communication Workflow

**Integration Lead:** Vaibhav — M4

---

## Philosophy

1. **Async-first** — No endless meetings. Chat + project board, supplemented by focused syncs.
2. **Strict ownership** — Each member has full technical autonomy over their module.
3. **Transparent dependencies** — No one silently waits for another.
4. **Living documentation** — Decisions go in the repo, not private chats.

---

## Synchronization Rhythms

### Daily Async Check-In (Discord / Chat, by 10:00 AM)

Post 3 bullets:
```
✅ Yesterday: [What I completed]
🔨 Today: [What I'm working on]
🚫 Blockers: [What's stuck, or "None"]
```

### Weekly Integration Sync (Saturdays, 60 min)

| Segment | Duration | Purpose |
|---|---|---|
| Timeline Review | 15 min | Check milestone progress vs. Master Timeline |
| Live Demo | 20 min | Each member demos their latest working output |
| Contract Alignment | 15 min | Review interface changes, schema updates |
| Next Week Planning | 10 min | Assign priority tasks, identify dependencies |

---

## Communication Channels

| Channel | Use For | Response Time |
|---|---|---|
| **Team Chat (Discord)** | Daily updates, quick questions, blocker alerts | <4 hours |
| **GitHub PR Comments** | Code review, technical feedback | <24 hours |
| **GitHub Issues** | Bug reports, feature requests | Next business day |
| **Saturday Sync** | Strategic decisions, integration planning | Weekly |
| **Emergency DM** | Critical blockers only | <1 hour |

---

## Cross-Module Communication Protocol

When your work depends on another module:

1. **Check the contract** — Read `module-interface-contract.md` first.
2. **Use mock fixtures** — Don't wait; develop against approved mocks.
3. **Post in chat** — "I need X from M{Y} by [date]. Current mock works but live integration needed by Phase Z."
4. **Track on board** — Create a dependency card linking your task to theirs.

---

## PR Review Protocol

1. **Author** submits PR against `develop` with description and checklist.
2. **Reviewer** assigned (any teammate, ideally the downstream consumer).
3. **Review window:** 24 hours maximum.
4. **Merge:** Author merges after approval; delete feature branch.

---

## References
- [Team Responsibilities](../03_WORK_SPLIT/team-responsibility.md)
- [Master Timeline](../04_IMPLEMENTATION_PLAN/00-master-timeline.md)
- [Git Workflow](git-workflow.md)
- [Task Tracking](task-tracking.md)
