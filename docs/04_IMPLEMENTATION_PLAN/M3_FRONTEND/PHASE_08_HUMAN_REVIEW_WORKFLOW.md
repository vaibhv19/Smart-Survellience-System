# Phase 08 — Human Review Workflow

**Document ID:** `M3-PHASE-08`  
**Track:** M3 — Frontend / Dashboard Engineer  
**Estimated Duration:** Days 26–28 (Stage 5 Master Timeline)  
**Deliverables:** Human-in-the-loop review triage action bar, decision confirmation dialog, mandatory review notes form, optimistic status updates, and audit compliance logging.

---

## 1. Phase Objective
Implement the administrative review action workflow inside the incident workspace (`/incidents/:id`). This enables authorized proctors and security staff to review evidence, enter mandatory audit justification notes, and submit authoritative determinations (`CONFIRMED`, `DISMISSED` / False Alarm, or `UNDER_INVESTIGATION`). The UI updates optimistically, handles network errors gracefully, and appends the decision to the immutable audit trail.

---

## 2. Why This Phase Exists
Under institutional surveillance ethics, an AI detection is strictly a *flagged candidate event*, not a conviction. A human operator must take explicit responsibility for confirming or dismissing an incident. Phase 08 guarantees that:
- Every status transition requires affirmative human intervention and mandatory justification notes.
- Accidental clicks are prevented via confirmation dialogs for high-impact actions.
- Proctors are clearly presented as the authoritative decision-makers, maintaining institutional trust and regulatory compliance.

---

## 3. Prerequisites
- Completion of Phase 03 (Authentication & Roles) and Phase 07 (Evidence Inspection Workspace).
- Review endpoint contract in [Backend API Specification (`BACKEND_API_SPEC.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/BACKEND_API_SPEC.md) Section 4.3.

---

## 4. Dependencies
- **M1 Dependency (AI Detection):** None directly.
- **M2 Dependency (Tracking & Rule Engine):** None directly.
- **M4 Dependency (Backend & Integration):** `PATCH /api/v1/violations/{id}/review`.

---

## 5. Inputs
- Review submission payload:
  ```json
  {
    "review_status": "CONFIRMED",
    "review_notes": "Verified student unauthorized entry into server room."
  }
  ```
- Allowed review status enum values:
  - `'CONFIRMED'`: Proves rule breach occurred after visual inspection.
  - `'DISMISSED'`: Determines flag was a false alarm (e.g. authorized personnel, sensor glitch).
  - `'UNDER_INVESTIGATION'`: Proctors require additional inquiries before final determination.
- Backend response: Updated `ViolationDetail` object with newly created `AuditLogEntry`.

---

## 6. Detailed Implementation Tasks

### 6.1 Review Triage Action Bar Construction
Create `src/components/incidents/TriageActionBar.tsx`:
- Positioned prominently at the bottom of the telemetry panel in `/incidents/:id`:
  - **Confirm Violation Button (Green):** Icon `CheckCircle`, label: *"Confirm Incident"*.
  - **Dismiss / False Alarm Button (Slate):** Icon `XCircle`, label: *"Dismiss as False Alarm"*.
  - **Mark Under Investigation Button (Blue):** Icon `HelpCircle`, label: *"Investigate Further"*.
- State gating:
  - If current user is not authenticated as `ADMIN` or `OPERATOR`, buttons are hidden or disabled with a tooltip: *"Review actions require Proctor or Security Operator privileges."*
  - If incident is already reviewed, displays current status with an "Amend Determination" button (restricted to `ADMIN`).

### 6.2 Review Justification Form & Modal
Create `src/components/incidents/ReviewConfirmModal.tsx`:
- Accessible modal dialog triggered upon clicking any review button:
  - Modal title clearly reflects selected action: e.g., *"Confirm Rule Violation Determination"*.
  - Advisory disclaimer: *"You are recording an authoritative determination on this surveillance incident. This action is permanently logged under your account."*
  - **Review Notes Textarea:**
    - Placeholder: *"Enter detailed observation (e.g., Verified unauthorized entry through Server Room door during class hours)..."*
    - Character counter (minimum 10 characters required to prevent empty/lazy submissions).
    - Validation error banner if submitted with empty or insufficient notes.
  - "Submit Determination" button with inline loading spinner.
  - "Cancel" button to abort.

### 6.3 Optimistic UI Updates & Error Rollback
In `src/hooks/useReviewViolation.ts`:
- When user confirms review submission:
  - Instantly update local React state: set `review_status = new_status` and append pending audit entry.
  - Dispatch `PATCH /api/v1/violations/{id}/review` via `violationService.submitReview(...)`.
  - On success: Display green toast notification (*"Determination successfully recorded in audit log."*).
  - On error (network failure or 400 Bad Request):
    - Roll back local status to previous state.
    - Display high-contrast error toast (*"Failed to record determination. Please retry."*).
    - Keep review modal open with user's typed notes preserved so no data is lost.

### 6.4 Audit Log Real-Time Append
- Upon successful patch, the new entry appears at the top of the `AuditHistoryList` showing:
  - Timestamp (just now), Proctor name (`user.full_name`), Action (`CONFIRMED`), and Notes.

---

## 7. Expected Technical Outputs
1. Completed `TriageActionBar` and `ReviewConfirmModal` components.
2. Custom hook `useReviewViolation` implementing optimistic updates and error rollback.
3. Non-punitive visual confirmation preventing accidental determinations.
4. Immediate visual synchronization between incident status and audit history.

---

## 8. Frontend Files, Components, and Modules Created/Modified
- `frontend/src/components/incidents/TriageActionBar.tsx`
- `frontend/src/components/incidents/ReviewConfirmModal.tsx`
- `frontend/src/hooks/useReviewViolation.ts`
- `frontend/src/services/violationService.ts`
- `frontend/src/pages/IncidentDetail.tsx`

---

## 9. Data and API Requirements
- `PATCH /api/v1/violations/{id}/review` with JSON payload `{ review_status, review_notes }`.
- Mock implementation returns simulated updated record with new audit log item.

---

## 10. UI States and Visual Feedback
- **Default State:** Clean action bar with three clear decision buttons.
- **Modal Active:** Focused review form with live character count validation.
- **Submitting State:** Submit button disabled with spinning indicator; notes textarea locked.
- **Success State:** Green toast notification; status badge in header flips immediately to new status.
- **Error State:** Red toast notification; status rolls back to previous state; form remains editable.

---

## 11. Acceptance Criteria
- [ ] Clicking "Confirm Incident" opens modal with mandatory review notes input.
- [ ] Submitting modal with less than 10 characters blocks submission with inline validation error.
- [ ] Submitting valid notes dispatches `PATCH /api/v1/violations/{id}/review` and displays loading spinner.
- [ ] Upon successful response, status badge flips immediately to `"Confirmed Incident"` and audit history updates.
- [ ] If network request fails, UI rolls back status to previous value and informs the user via error toast.
- [ ] The UI never uses punitive terms like *"Convict Student"* or *"Guilty"*.

---

## 12. Tests and Verification
- **Form Validation Tests:** Test that review modal disallows submission with empty or short notes.
- **Optimistic Update Tests:** Test status badge updating immediately upon submit and rolling back if API promise rejects.
- **Permission Tests:** Verify that unauthenticated users or unauthorized roles cannot trigger review actions.

---

## 13. Integration Points
- Upstream: Triggered from `IncidentDetail.tsx` (Phase 07).
- Downstream: Updates incident state reflected across Main Dashboard (Phase 04) and Violation History (Phase 06).

---

## 14. Parallel Work Possible with Other Members
- M3 tests triage action flows against `mockApi.ts`.
- M4 implements SQLAlchemy transaction and audit log persistence in parallel.

---

## 15. What This Phase Unblocks
- Delivers the core Human-in-the-Loop workflow required for Milestone 1 & 2 evaluation defense.

---

## 16. Potential Blockers and Failure Modes
- Concurrent review collision if two proctors review the same incident simultaneously (Mitigation: Backend returns latest state; frontend reloads telemetry).

---

## 17. Fallback Approach If Dependencies Are Unavailable
If M4 review endpoint is not yet connected, `mockApi.ts` simulates the patch response, updates in-memory fixture, and appends mock audit log.

---

## 18. Documentation and Update Requirements
- Document review status state machine and audit requirements in `frontend/README.md`.
