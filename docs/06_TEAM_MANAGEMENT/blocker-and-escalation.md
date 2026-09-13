# Blocker Resolution & Escalation Framework

**Escalation Lead:** Vaibhav — M4

---

## Principles

1. **Immediate transparency** — Hiding blockers delays the entire project. Surface issues early.
2. **Local vs. systemic** — Module bugs are the owner's responsibility; interface mismatches are collaborative.
3. **No automatic rescue** — Vaibhav coordinates, but does not take over other members' code.
4. **Fallbacks first** — If an upstream dependency is stuck, switch to an approved mock fixture.

---

## Common Blockers & Immediate Actions

| Category | Scenario | Immediate Action | Fallback |
|---|---|---|---|
| **M1 Training** | CUDA OOM during YOLO training | Reduce batch (16→8→4), enable AMP, reduce image size | Use pretrained COCO weights for M2/M4 |
| **M1 Dataset** | Corrupted annotations | Run `validate_dataset.py` to prune bad labels | Use mock detection JSON to unblock M2 |
| **M2 Tracking** | ID swapping during crossings | Tune Kalman noise, increase `max_lost_frames` | Document as limitation; use mock events for M4 |
| **M2 Rules** | PIP fails on complex polygons | Add pre-check for self-intersections | Use rectangular containment as fallback |
| **M4 Database** | SQLite locked during concurrent writes | Verify WAL mode; increase timeout to 30s | Buffer events in memory queue |
| **M4/M3 CORS** | Frontend blocked by CORS | Check `CORSMiddleware` allows M3 origin | Test with `curl` to isolate |
| **Video** | RTSP stream drops | Verify IP, credentials, test in VLC | Switch to recorded MP4 clips |

---

## Escalation Protocol

```
[0–4 hours]  Self-diagnose using documentation and stack traces
    │
    ▼
[4–8 hours]  Post in team chat with error details and attempted fixes
    │
    ▼
[8–24 hours] Pair session with relevant module owner
    │
    ▼
[24+ hours]  Emergency sync: activate approved fallback, re-scope timeline
```

---

## Blocker Report Template

```markdown
### 🚫 BLOCKER: [Brief Title]
**Reporter:** @engineer  |  **Track:** M{X}  |  **Phase:** {YY}
**Severity:** 🔴 Critical / 🟡 Major / 🟢 Minor
**Duration Blocked:** X hours

**What's stuck:**
One-sentence description.

**What I've tried:**
1. Step 1
2. Step 2

**What I need:**
Specific help needed or decision required.

**Suggested fallback:**
Approved mock/alternative that unblocks other tracks.
```

---

## Golden Rule

> No team member should be silently blocked for more than 4 hours without posting in the team chat.

---

## References
- [Team Responsibilities](../03_WORK_SPLIT/team-responsibility.md)
- [Module Interface Contract](../02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md)
- [Collaboration Workflow](collaboration-workflow.md)
