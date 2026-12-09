# Frontend Web Dashboard Specification

**Project:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions
**Owner:** Module 3 (Frontend / Dashboard Engineer)
**Parent:** [module-interface-contract.md](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/module-interface-contract.md)

---

## 1. Architecture & Principles

- **Framework:** React 18+ with Vite, TailwindCSS / Vanilla CSS.
- **State:** React Context / Zustand for auth and real-time alerts; local state for forms and canvas.
- **Real-Time:** Resilient WebSocket client auto-subscribing to `/ws/alerts`, updating badges, toasts, and feeds without page reloads.
- **Non-Punitive Design:**
  > [!IMPORTANT]
  > All interfaces must label events as **"Potential Violations"** or **"Flagged Incidents for Review"**. Never display "Guilty Student", "Offender", or "Autonomous Penalty". This is strictly an evidential review workspace.

---

## 2. Page Specifications

```
┌────────────────────────────────────────────────────────────────────────┐
│                   MAIN APPLICATION NAVIGATION BAR                      │
├─────────┬──────────────┬──────────────┬───────────┬─────────┬──────────┤
│Dashboard│Live Feeds    │Incidents (3) │Analytics  │Rules    │Cameras   │
└─────────┴──────────────┴──────────────┴───────────┴─────────┴──────────┘
```

### 2.1 Login Page (`/login`)
- **Purpose:** Secure auth gateway.
- **UI:** Login card with username/password, error banner, project title.
- **API:** `POST /api/v1/auth/login`.
- **States:** Default, Submitting (disabled + spinner), Error (401).

---

### 2.2 Executive Dashboard (`/dashboard`)
- **Purpose:** High-level operational overview with unreviewed incidents.
- **UI:**
  - **KPI Cards:** Total Violations, Pending Review (amber badge), Confirmed Today, Active Cameras.
  - **Live Alert Feed:** Animated cards sliding in via WebSocket on new violations.
  - **Recent Incidents Table:** Last 10 incidents with links to Evidence Viewer.
- **API:** `GET /api/v1/statistics/overview`, WebSocket `NEW_INCIDENT`.
- **States:** Loading skeletons, empty ("No active alerts"), live connection badge.

---

### 2.3 Live Monitoring & Playback (`/live`)
- **Purpose:** Grid-based camera monitoring with bounding box overlay toggles.
- **UI:**
  - Responsive 2×2 or 3×3 camera grid.
  - Camera status banner (Active/Inactive, FPS, Name).
  - Overlay toggles: polygon zones, tripwires, detection boxes.
- **API:** `GET /api/v1/cameras`, camera snapshot feeds.
- **Actions:** Click any camera card for enlarged view with zone geometry.

---

### 2.4 Incident History (`/incidents`)
- **Purpose:** Searchable, filterable log of all potential violations.
- **UI:**
  - **Filter Bar:** Rule Type (Smoking, Helmet Violation, Restricted-Area Entry, No-Parking), Status (Pending/Confirmed/Dismissed), Camera, Date picker.
  - **Table Columns:** Thumbnail, Incident ID, Camera, Rule Category, Severity Badge, Confidence, Timestamp, Status, "Review Evidence" button.
  - **Pagination:** Previous/Next, page size (10/20/50).
- **API:** `GET /api/v1/violations` with query params.
- **States:** Loading shimmer, empty ("No incidents match filters"), error banner with retry.

---

### 2.5 Evidence Inspection Workspace (`/incidents/:id`)
- **Purpose:** Central human-in-the-loop review interface.

```
┌───────────────────────────────────────┬────────────────────────────────┐
│         EVIDENCE MEDIA VIEWER         │     INCIDENT TELEMETRY PANEL   │
├───────────────────────────────────────┼────────────────────────────────┤
│ [Keyframe Tab] | [Video Clip Tab]     │ Incident ID: viol_b8c73d9e     │
│                                       │ Rule: Restricted-Area Entry    │
│ ┌───────────────────────────────────┐ │ Camera: Academic Block A - F2  │
│ │                                   │ │ Trigger Time: 14:31:55         │
│ │   [ HTML5 VIDEO PLAYER WITH       │ │ Confidence: 91.2%              │
│ │     SCRUBBING TIMELINE &          │ │ Dwell Time: 2.5s               │
│ │     FRAME-STEPPING CONTROLS ]     │ ├────────────────────────────────┤
│ │                                   │ │     ADMINISTRATOR REVIEW       │
│ └───────────────────────────────────┘ │ Status: [ Pending Review     ▼]│
│                                       │ Notes:                         │
│                                       │ [ Verified student entry...  ] │
│                                       │ [ Confirm ]    [ Dismiss ]     │
└───────────────────────────────────────┴────────────────────────────────┘
```

- **Key Components:**
  - **Dual Media Tabs:** Toggle between annotated JPEG keyframe and playable H.264 video clip.
  - **Video Controls:** Play/Pause, scrubbing seek bar, time display, ±1 frame stepping.
  - **Clip Buffering:** If `clip_status === "PENDING"`, shows banner: *"Video clip transcoding... Displaying keyframe."* Auto-mounts player when WebSocket broadcasts `CLIP_READY`.
  - **Triage Bar:** `Confirm as Potential Violation` button, `Dismiss as False Alarm` button, `Review Notes` textarea.
- **API:** `GET /api/v1/violations/{id}`, `PATCH /api/v1/violations/{id}/review`.
- **Review Flow:**
  $$\text{Inspect Keyframe / Play Clip} \longrightarrow \text{Select Status} \longrightarrow \text{Enter Notes} \longrightarrow \text{Submit} \longrightarrow \text{Audit Log Updated}$$

---

### 2.6 Analytics & Trends (`/analytics`)
- **Purpose:** Visual safety trend summaries for admin reporting.
- **UI:**
  - **Bar Chart:** Incidents by rule category.
  - **Doughnut Chart:** Confirmed vs. False Alarms.
  - **Heatmap/Bar:** Most frequent locations by camera.
  - **Hourly Curve:** Temporal distribution of violations through the day.
- **API:** `GET /api/v1/statistics/overview`.

---

### 2.7 Rule & Zone Configuration (`/rules`)
- **Purpose:** Visual editor for defining polygonal zones and tripwires over camera frames.
- **UI:**
  - **Camera Selector:** Dropdown to fetch background reference frame.
  - **Interactive Canvas:** Frozen JPEG snapshot from `GET /api/v1/cameras/{id}/snapshot`. Click to place vertices, drag to adjust. Coordinates auto-normalized to [0.0, 1.0].
  - **Parameter Form:** Dwell Time (seconds), Cooldown (seconds), Severity level.
  - **Save:** Submits to `POST /api/v1/rules/zones`.

---

## 3. UI States & Error Handling

| State | Visual | Feedback |
|---|---|---|
| **Loading** | Skeleton shimmer placeholders | Prevents layout shift during REST queries |
| **Empty** | Centered graphic + caption + CTA | *"No incidents found. Try adjusting filters."* |
| **WebSocket Disconnect** | Yellow navbar badge: *"Live Alerts Offline - Reconnecting..."* | Exponential backoff + fallback polling every 10s |
| **Video Playback Error** | Error inside player viewport | Link to download clip or view keyframe |

---

## 4. Open Decisions

1. **[Recommended] Components:** TailwindCSS + Headless UI / Lucide React icons.
2. **[Configurable] Audio Alert:** Optional navbar toggle for soft chime on HIGH severity WebSocket alerts.
3. **[Phase 2] Mobile Responsiveness:** Primary target is desktop (1920×1080, 1366×768 control room monitors). Mobile viewport support recommended for Phase 2.
