# Phase 08: Human Review Workflow

**Track:** M3 — Frontend / Dashboard
**Depends on:** Phase 07 (evidence viewer)
**Unblocks:** Milestone 1 (complete review loop)

---

## Purpose

Implement the proctor review workflow: Confirm/Dismiss buttons with mandatory review notes, optimistic UI updates, and audit trail.

---

## Tasks

- [ ] 8.1: Review action buttons: `Confirm as Potential Violation`, `Dismiss as False Alarm`, `Under Investigation`.
- [ ] 8.2: Mandatory review notes textarea (required for Confirm/Dismiss).
- [ ] 8.3: `PATCH /api/v1/violations/{id}/review` API call.
- [ ] 8.4: Optimistic UI update with error rollback on failure.
- [ ] 8.5: Status badge updates immediately on success.
- [ ] 8.6: Confirmation dialog before irreversible actions.

---

## Non-Punitive Language

> [!IMPORTANT]
> Button labels must use: "Confirm as Potential Violation" / "Dismiss as False Alarm". Never use "Punish", "Penalize", or "Guilty."

---

## Acceptance Criteria

- [ ] Review submission persists to DB and returns updated record.
- [ ] Empty notes textarea prevents submission.
- [ ] Optimistic update rolls back cleanly on network error.
- [ ] Audit history shows reviewer name, timestamp, and notes.

---

## Done When

Complete review workflow: view evidence → submit decision → audit log created.
