# Evidence Compilation & Alerting Specification

**Project Title:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions  
**Document ID:** `EVIDENCE_ALERTING_SPEC.md`  
**Status:** Authoritative Technical Specification  
**Version:** 1.0.0  
**Primary Subsystem Owner:** Vaibhav — M4: Integration / Backend / System Engineer  
**Parent Context References:** [Project Context (`PROJECT_CONTEXT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/PROJECT_CONTEXT.md), [Product Requirements Document (`PRD.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/01_PROJECT_PLANNING/PRD.md), [System Architecture Specification (`SYSTEM_ARCHITECTURE.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/01_PROJECT_PLANNING/SYSTEM_ARCHITECTURE.md), [Module Interface Contract (`MODULE_INTERFACE_CONTRACT.md`)](file:///d:/Work/Projects----Academic/Smart%20Survellience%20System/docs/02_TECHNICAL_SPECIFICATIONS/MODULE_INTERFACE_CONTRACT.md)  

---

## 1. Overview & Objectives

This specification defines the complete lifecycle that occurs when the rule engine identifies a potential violation. In contrast to conventional alarm systems that emit momentary, unverified signals, this system automatically aggregates contextual evidence (annotated keyframe snapshots and synchronized video buffer clips) and orchestrates real-time delivery to the operator dashboard.

### Core Terminology Mandate
> [!IMPORTANT]
> The system strictly records **"Potential Rule Violations"**. Under no circumstances does the automated pipeline declare definitive culpability or issue automated disciplinary penalties. Every incident packet is an evidential brief compiled to assist human administrative review.

---

## 2. The Two-Phase Event & Buffering Lifecycle

To resolve the architectural paradox where future post-roll video frames ($T_{\text{post}}$) have not yet been decoded at the instant a violation triggers, an asynchronous **Two-Phase Lifecycle** is implemented:

```mermaid
sequenceDiagram
    autonumber
    participant Rule as M2 Rule Engine
    participant Pipe as Master Pipeline Buffer
    participant Evid as M4 Evidence Service
    participant DB as SQLite Database
    participant WS as WebSocket Hub
    participant UI as M3 Web Dashboard

    Note over Rule: Persistence Threshold Satisfied (Frame F)
    Rule->>Evid: Phase 1: Emit PotentialViolationEvent
    Evid->>Evid: Extract Frame F, Render Annotated Keyframe (JPEG)
    Evid->>DB: Insert Incident (status='PENDING_REVIEW', clip_status='PENDING')
    DB->>WS: Broadcast NEW_INCIDENT (Includes Keyframe URL)
    WS->>UI: UI Rings Alert & Displays Keyframe Snapshot Immediately
    
    Note over Pipe: Pipeline Continues Ingesting Next 150 Frames (5.0s Post-Roll)
    Pipe->>Evid: Phase 2: Post-Roll Frames Accumulated
    Evid->>Evid: Slice Buffer (F-90 to F+150), Transcode via FFmpeg (H.264)
    Evid->>DB: Update Evidence (clip_status='READY', clip_path='...')
    DB->>WS: Broadcast CLIP_READY (Includes Video Clip URL)
    WS->>UI: UI Auto-Mounts HTML5 Video Player with Scrubbing Controls
```

### 2.1 Phase 1: Immediate Alert & Keyframe Dispatch ($t = 0\text{s}$)
1. **Trigger Condition Met:** M2 detects that persistence thresholds have been reached at video frame $F$.
2. **Keyframe Extraction:** The exact raw frame $F$ is retrieved from the pipeline buffer.
3. **Visual Annotation:** Bounding boxes, entity track IDs, and active polygon outlines are rendered onto a copy of frame $F$ using OpenCV.
4. **Keyframe Persistence:** Saved to `storage/keyframes/KEY_<event_id>.jpg`.
5. **Database Entry:** Record created with `clip_status = "PENDING"`.
6. **Real-Time Push:** WebSocket broadcasts `NEW_INCIDENT` with the keyframe URL.
7. **Latency Target:** Dashboard displays the alert within $\le 1.0\text{ second}$ of trigger.

### 2.2 Phase 2: Asynchronous Video Clip Encoding ($t = +T_{\text{post}}$)
1. **Buffer Accumulation:** The vision pipeline continues processing subsequent video frames until the post-roll window is complete.
2. **Buffer Slicing:** A temporal frame slice is extracted spanning:
   - **Pre-Roll Window ($T_{\text{pre}}$):** $3.0\text{ seconds}$ (90 frames at 30 FPS) prior to trigger frame $F$.
   - **Post-Roll Window ($T_{\text{post}}$):** $5.0\text{ seconds}$ (150 frames at 30 FPS) after trigger frame $F$.
   - **Total Clip Length:** $8.0\text{ seconds}$ (240 frames).
3. **Web-Compatible Transcoding:** The raw frame sequence is piped to `FFmpeg` (`imageio-ffmpeg`) encoding with:
   - Video Codec: `H.264 (libx264)`.
   - Pixel Format: `yuv420p` (universal browser standard).
   - FastStart Flag: `-movflags +faststart` (moves MP4 atom to file start for instant web streaming).
4. **Storage Persistence:** Saved to `storage/clips/CLIP_<event_id>.mp4`.
5. **Database Update:** Status updated to `clip_status = "READY"`.
6. **WebSocket Update:** Broadcasts `CLIP_READY` event, prompting the dashboard to enable video playback.

---

## 3. Storage Hierarchy & Naming Conventions

Media artifacts are organized in a clean directory hierarchy on the server filesystem, indexed via relative URIs in the database:

```
storage/
├── keyframes/
│   └── KEY_<violation_id>.jpg         # Annotated still image (JPEG, ~250 KB)
│
└── clips/
    └── CLIP_<violation_id>.mp4        # H.264 browser-compatible clip (~2-4 MB)
```

### File Naming Standard
- Keyframe: `KEY_<violation_id>.jpg` (e.g., `KEY_b8c73d9e-5e32-4d2b-98cf-3c22b10934ef.jpg`).
- Video Clip: `CLIP_<violation_id>.mp4` (e.g., `CLIP_b8c73d9e-5e32-4d2b-98cf-3c22b10934ef.mp4`).

---

## 4. Alert Broadcast & WebSocket Payloads

### 4.1 Immediate Alert Payload (`NEW_INCIDENT`)
```json
{
  "event_type": "NEW_INCIDENT",
  "timestamp": "2026-09-10T14:32:00.124Z",
  "data": {
    "violation_id": "viol_b8c73d9e-5e32-4d2b-98cf-3c22b10934ef",
    "camera_id": "CAM_CORRIDOR_01",
    "camera_name": "Academic Block A - Floor 2 Corridor",
    "rule_type": "RESTRICTED_AREA",
    "severity": "HIGH",
    "confidence_score": 0.912,
    "primary_track_id": 104,
    "trigger_pts_ms": 7000.0,
    "keyframe_url": "/api/v1/evidence/keyframes/KEY_b8c73d9e-5e32-4d2b-98cf-3c22b10934ef.jpg",
    "clip_status": "PENDING"
  }
}
```

### 4.2 Video Ready Payload (`CLIP_READY`)
```json
{
  "event_type": "CLIP_READY",
  "timestamp": "2026-09-10T14:32:05.812Z",
  "data": {
    "violation_id": "viol_b8c73d9e",
    "clip_url": "/api/v1/evidence/clips/CLIP_b8c73d9e.mp4",
    "clip_status": "READY",
    "duration_seconds": 8.0
  }
}
```

---

## 5. Privacy, Ethics & Data Protection

1. **Anonymous Ephemeral Tracks:** Evidence packets record numerical `primary_track_id` values (e.g., `Track #104`), reset across video sessions. No biometric records, student registration numbers, or facial embeddings are generated.
2. **Access Control & RBAC:** Static media endpoints (`/api/v1/evidence/...`) require valid JWT authentication tokens belonging to an authorized `ADMIN` or `OPERATOR` role.
3. **Data Retention Policy:** 
   - Unreviewed or dismissed incidents are subject to an automated 30-day purge cycle.
   - Confirmed incidents are archived for the duration of the institutional academic semester.
4. **Audit Immutability:** Every review action, note, and status modification creates a permanent record in `review_audit_logs`.

---

## 6. Human Review Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> DETECTED: Persistence Rule Satisfied
    DETECTED --> PENDING_REVIEW: Keyframe Saved & WebSocket Alert Dispatched
    
    state PENDING_REVIEW {
        [*] --> ClipBuffering: clip_status = 'PENDING'
        ClipBuffering --> ClipReady: clip_status = 'READY'
    }

    PENDING_REVIEW --> CONFIRMED: Admin reviews evidence & confirms breach
    PENDING_REVIEW --> DISMISSED: Admin reviews & marks as false alarm
    PENDING_REVIEW --> UNDER_INVESTIGATION: Admin flags for proctorial inquiry

    CONFIRMED --> [*]: Preserved in Semester Archive
    DISMISSED --> [*]: Purged after 30 days
    UNDER_INVESTIGATION --> CONFIRMED: Inquiry concludes violation
    UNDER_INVESTIGATION --> DISMISSED: Inquiry concludes innocence
```

---

## 7. Open Decisions / To Be Finalized

1. **[Configurable] Default Pre/Post Roll Durations:** Default set to $T_{\text{pre}} = 3.0\text{s}$ and $T_{\text{post}} = 5.0\text{s}$ ($8.0\text{s}$ total), configurable in `.env`.
2. **[To Be Decided] Automated Face Blurring in Clips:** Evaluated as an **[Optional / Recommended for Phase 2]** feature to dynamically blur facial regions on non-flagged individuals during video transcoding.
3. **[Configurable] Storage Drive Allocation:** Maximum evidence cache ceiling set to 20 GB with FIFO (First-In, First-Out) rotation for unconfirmed clips.
