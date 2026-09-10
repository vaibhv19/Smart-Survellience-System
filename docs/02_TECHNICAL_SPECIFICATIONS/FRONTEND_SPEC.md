# Frontend Web Dashboard Specification

**Project Title:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Document ID:** `FRONTEND_SPEC.md`  
**Status:** Authoritative Technical Specification  
**Version:** 1.0.0  
**Primary Subsystem Owner:** Module 3 (Frontend / Dashboard Engineer)  
**Parent Context References:** [Project Context (`PROJECT_CONTEXT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/PROJECT_CONTEXT.md), [Product Requirements Document (`PRD.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/01_PROJECT_PLANNING/PRD.md), [System Architecture Specification (`SYSTEM_ARCHITECTURE.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/01_PROJECT_PLANNING/SYSTEM_ARCHITECTURE.md), [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md)  

---

## 1. Application Architecture & UI Principles

- **Framework & Build:** React 18+ with Vite, utilizing modern component-driven patterns and TailwindCSS / Vanilla CSS for styling.
- **Client State Management:** React Context / Zustand for global authentication and real-time alert state; local component state for forms and canvas drawing.
- **Real-Time Responsiveness:** Resilient WebSocket client auto-subscribing to `/ws/alerts`, updating badge counters, alert toasts, and live feeds instantly without full page reloads.
- **Cardinal UI Principle: Non-Punitive Ethical Design:**
  > [!IMPORTANT]
  > All interfaces must consistently label events as **"Potential Violations"** or **"Flagged Incidents for Review"**. Under no circumstances should the UI display terms like *"Guilty Student"*, *"Offender"*, or *"Autonomous Penalty"*. The interface is strictly an evidential review workspace for authorized administrators.

---

## 2. Page & View Specifications

```
┌────────────────────────────────────────────────────────────────────────┐
│                   MAIN APPLICATION NAVIGATION BAR                      │
├─────────┬──────────────┬──────────────┬───────────┬─────────┬──────────┤
│Dashboard│Live Feeds    │Incidents (3) │Analytics  │Rules    │Cameras   │
└─────────┴──────────────┴──────────────┴───────────┴─────────┴──────────┘
```

### 2.1 View: Login Page (`/login`)
- **Purpose:** Secure authentication gateway for campus proctors and operators.
- **UI Components:** Clean login card with username/password fields, error callout banner, and institutional project title.
- **Data Consumed:** `POST /api/v1/auth/login`.
- **States:** Default, Submitting (disabled button with spinner), Error (`401 Invalid Credentials`).

---

### 2.2 View: Main Executive Dashboard (`/dashboard`)
- **Purpose:** High-level operational overview presenting critical metrics and recent unreviewed incidents.
- **UI Components:**
  - **KPI Metric Cards:** Total Violations, Pending Review Count (highlighted with amber badge), Confirmed Today, Active Cameras.
  - **Live Alert Feed Column:** Real-time animated cards sliding in via WebSocket when new potential violations occur.
  - **Recent Incidents Table:** Quick preview of the last 10 incidents with direct links to the Evidence Viewer.
- **Data Consumed:** `GET /api/v1/statistics/overview`, WebSocket `NEW_INCIDENT` events.
- **States:** Loading skeleton cards, empty state (*"No active alerts"*), live connected badge.

---

### 2.3 View: Live Monitoring & Playback (`/live`)
- **Purpose:** Grid-based visual monitoring of registered camera locations with bounding box overlay toggles.
- **UI Components:**
  - Responsive 2x2 or 3x3 camera grid layout.
  - Camera status banner (Active / Inactive, FPS, Camera Name).
  - Overlay Toggle Controls: Checkboxes to toggle polygon zone outlines, tripwire lines, and detection bounding boxes.
- **Data Consumed:** `GET /api/v1/cameras`, camera snapshot feeds.
- **Actions:** Click on any camera card to view enlarged stream and active zone geometry.

---

### 2.4 View: Violation Incident History (`/incidents`)
- **Purpose:** Comprehensive, searchable, and filterable tabular log of all recorded potential violations.
- **UI Components:**
  - **Filter Bar:** Multi-select dropdown for Rule Type (`Restricted Area`, `Helmet`, `Phone`, etc.), Status filter (`Pending Review`, `Confirmed`, `Dismissed`), Camera selector, and Date picker.
  - **Incident Table Columns:** Thumbnail Keyframe, Incident ID, Camera Location, Rule Category, Severity Badge, Confidence Score, Trigger Timestamp, Review Status, Action Button (*"Review Evidence"*).
  - **Pagination Controls:** Previous, Next, page size selector (10/20/50).
- **Data Consumed:** `GET /api/v1/violations` with query parameters.
- **States:**
  - *Loading:* Shimmer row animation.
  - *Empty:* *"No incidents match the selected filter criteria."*
  - *Error:* Red alert banner with retry button.

---

### 2.5 View: Evidence Inspection Workspace (`/incidents/:id`)
- **Purpose:** The central human-in-the-loop review interface allowing proctors to inspect primary evidence and submit verified judgments.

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

- **Key UI Components:**
  - **Dual Media Tabs:** Toggle between the statically annotated high-res JPEG keyframe and the playable H.264 video clip.
  - **Custom HTML5 Video Controls:** Play/Pause button, scrubbing seek bar, time display (`00:03 / 00:08`), and $\pm 1$ frame stepping buttons for precise frame inspection.
  - **Clip Buffering Indicator:** If `clip_status === "PENDING"`, displays an animated banner: *"Video clip is currently transcoding... Displaying high-resolution keyframe in the interim."* Auto-replaces with the video player when WebSocket broadcasts `CLIP_READY`.
  - **Triage Action Bar:**
    - `Confirm Violation` button (updates status to `CONFIRMED`).
    - `Dismiss as False Alarm` button (updates status to `DISMISSED`).
    - `Review Notes` textarea (mandatory justification for audit compliance).
- **Data Consumed:** `GET /api/v1/violations/{id}`, `PATCH /api/v1/violations/{id}/review`.
- **Human Review Flow:**
  $$\text{Inspect Keyframe / Play Clip} \longrightarrow \text{Select Review Status} \longrightarrow \text{Enter Notes} \longrightarrow \text{Submit Review} \longrightarrow \text{Audit Log Updated}$$

---

### 2.6 View: Analytics & Trend Reports (`/analytics`)
- **Purpose:** Visual summary of safety trends across campus for administrative reporting.
- **UI Components:**
  - **Bar Chart:** Incidents grouped by rule category.
  - **Doughnut Chart:** Proportion of Confirmed Violations vs. False Alarms.
  - **Heatmap / Bar Chart:** Most frequent violation locations by camera ID.
  - **Hourly Activity Curve:** Temporal distribution of rule breaches throughout the school day.
- **Data Consumed:** `GET /api/v1/statistics/overview`.

---

### 2.7 View: Rule & Virtual Zone Configuration (`/rules`)
- **Purpose:** Visual editor allowing administrators to define polygonal restricted zones and virtual tripwires directly over camera frames.
- **UI Components:**
  - **Camera Selector Dropdown:** Selects target camera to fetch background reference frame.
  - **Interactive Canvas Overlay:**
    - Displays frozen camera JPEG snapshot fetched from `GET /api/v1/cameras/{id}/snapshot`.
    - Allows administrators to click to place polygon vertices.
    - Drag-to-adjust existing vertices.
    - Visual vertex coordinates automatically normalized to `[0.0, 1.0]`.
  - **Parameter Tuning Form:** Sliders/inputs for Dwell Time Threshold (seconds), Cooldown Interval (seconds), and Severity Level.
  - **Save Configuration Button:** Submits coordinates to `POST /api/v1/rules/zones`.

---

## 3. UI States & Error Handling Standards

| UI State | Standard Visual Representation | User Feedback / Recovery |
|---|---|---|
| **Loading State** | Subtle skeleton shimmer placeholders matching layout dimensions. | Prevents layout shift during REST queries. |
| **Empty State** | Centered clean graphic with descriptive caption and CTA button. | E.g., *"No incidents found. Try adjusting your filter range."* |
| **WebSocket Disconnect** | Persistent yellow indicator badge in top navbar (*"Live Alerts Offline - Reconnecting..."*). | Automatic exponential backoff reconnection with fallback polling every 10 seconds. |
| **Video Playback Error** | Error message inside player viewport (*"Video format unavailable on this browser"*). | Direct link to download the video clip or inspect the static keyframe. |

---

## 4. Open Decisions / To Be Finalized

1. **[Recommended] Component Library:** Use TailwindCSS with Headless UI / Lucide React icons for a clean, professional aesthetic without heavy framework dependencies.
2. **[Configurable] Audio Ping on Alert:** Include an optional toggle in the top navbar to play a soft chime upon receiving a `HIGH` severity WebSocket alert.
3. **[To Be Decided] Mobile Responsiveness:** Primary target is desktop browsers ($1920 \times 1080$ and $1366 \times 768$ monitors in control rooms); mobile viewport support is **[Recommended for Phase 2]**.
