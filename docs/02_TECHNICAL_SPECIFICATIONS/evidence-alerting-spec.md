# Evidence Compilation & Alerting Specification

**Project:** AI-Based Surveillance Rule Violation Detection System for Educational Institutions
**Owner:** Vaibhav — M4: Integration / Backend / System Engineer
**Parent:** [module-interface-contract.md](module-interface-contract.md)

---

## 1. Overview

This specification defines what happens after the rule engine identifies a potential violation. Unlike conventional alarm systems that emit momentary signals, this system aggregates contextual evidence (annotated keyframe + synchronized video clip) and delivers it to the operator dashboard in real time.

> [!IMPORTANT]
> The system records **"Potential Rule Violations"**. It never declares culpability or issues automated penalties. Every incident packet is an evidential brief for human administrative review.

---

## 2. Two-Phase Event Lifecycle

To keep alerts fast without maintaining an in-memory rolling frame buffer, an asynchronous **two-phase lifecycle** is used:

```mermaid
sequenceDiagram
    autonumber
    participant Rule as M2 Rule Engine
    participant Src as Source Video File
    participant Evid as M4 Evidence Service
    participant DB as SQLite Database
    participant WS as WebSocket Hub
    participant UI as M3 Web Dashboard

    Note over Rule: Persistence Threshold Satisfied (trigger_pts_ms)
    Rule->>Evid: Phase 1: Emit PotentialViolationEvent + Trigger Frame
    Evid->>Evid: Render Annotated Keyframe (JPEG) from Trigger Frame
    Evid->>DB: Insert Incident (review_status='PENDING_REVIEW', clip_status='PENDING')
    DB->>WS: Broadcast NEW_INCIDENT (Includes Keyframe URL)
    WS->>UI: UI Rings Alert & Displays Keyframe Snapshot Immediately
    
    Note over Src,Evid: Phase 2: Async Direct FFmpeg Cut from Source Video
    Src->>Evid: Cut [max(0, trigger_pts_ms-3000), min(dur, trigger_pts_ms+5000)]
    Evid->>Evid: Re-encode via FFmpeg (H.264, yuv420p, +faststart)
    Evid->>DB: Update Evidence (clip_status='READY', clip_path='...')
    DB->>WS: Broadcast CLIP_READY (Includes Video Clip URL)
    WS->>UI: UI Auto-Mounts HTML5 Video Player with Scrubbing Controls
```

### 2.1 Phase 1: Immediate Alert & Keyframe ($t = 0$s)
1. Rule engine detects persistence thresholds reached at `trigger_frame_index` / `trigger_pts_ms`.
2. Trigger frame provided directly by the pipeline when the event fires.
3. Bounding boxes, track IDs, and polygon outlines rendered onto a copy using OpenCV.
4. Saved to `storage/keyframes/KEY_<violation_id>.jpg`.
5. DB record created with `clip_status = "PENDING"`.
6. WebSocket broadcasts `NEW_INCIDENT` with keyframe URL.
7. **Latency target:** Dashboard displays alert within `<= 3.0` seconds measured from event trigger to dashboard display.

### 2.2 Phase 2: Asynchronous Video Clip
1. Background FFmpeg worker cuts the **8.0s** clip directly from the source `.mp4` video file (no rolling frame buffer required):
   - Start timestamp: $\max(0, \text{trigger\_pts\_ms} - 3000)$ ms (3.0s pre-roll)
   - End timestamp: $\min(\text{video\_duration\_ms}, \text{trigger\_pts\_ms} + 5000)$ ms (5.0s post-roll)
   - Clamped to source video bounds.
2. **Transcoding** via FFmpeg (`imageio-ffmpeg`):
   - Codec: `H.264 (libx264)`
   - Pixel format: `yuv420p` (universal browser standard)
   - FastStart: `-movflags +faststart` (instant web streaming)
3. Saved to `storage/clips/CLIP_<violation_id>.mp4`.
4. DB updated to `clip_status = "READY"`.
5. WebSocket broadcasts `CLIP_READY` → dashboard enables video playback.

---

## 3. Storage Layout & Naming

```
storage/
├── keyframes/
│   └── KEY_<violation_id>.jpg         # Annotated still image (~250 KB)
│
└── clips/
    └── CLIP_<violation_id>.mp4        # H.264 browser-compatible clip (~2-4 MB)
```

- Keyframe: `KEY_<violation_id>.jpg`
- Video Clip: `CLIP_<violation_id>.mp4`

---

## 4. WebSocket Alert Payloads

### `NEW_INCIDENT` (immediate)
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

### `CLIP_READY` (when video encoding finishes)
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

## 5. Privacy & Data Protection

1. **Anonymous Tracks:** Evidence uses numerical `primary_track_id` (e.g., Track #104), reset per video session. No biometrics, student IDs, or facial embeddings.
2. **Access Control:** Evidence endpoints (`/api/v1/evidence/...`) require valid JWT tokens with `ADMIN` or `OPERATOR` role.
3. **Data Retention:**
   - Unreviewed/dismissed incidents: 30-day automated purge.
   - Confirmed incidents: archived for the academic semester.
4. **Audit Immutability:** Every review action creates a permanent `review_audit_logs` record.

---

## 6. Human Review State Machine

```mermaid
stateDiagram-v2
    [*] --> DETECTED: Persistence Rule Satisfied
    DETECTED --> PENDING_REVIEW: Keyframe Saved & WebSocket Alert Dispatched
    
    state PENDING_REVIEW {
        [*] --> ClipBuffering: clip_status = 'PENDING'
        ClipBuffering --> ClipReady: clip_status = 'READY'
    }

    PENDING_REVIEW --> CONFIRMED: Admin confirms breach
    PENDING_REVIEW --> DISMISSED: Admin marks as false alarm
    PENDING_REVIEW --> UNDER_INVESTIGATION: Admin flags for inquiry

    CONFIRMED --> [*]: Preserved in Semester Archive
    DISMISSED --> [*]: Purged after 30 days
    UNDER_INVESTIGATION --> CONFIRMED: Inquiry concludes violation
    UNDER_INVESTIGATION --> DISMISSED: Inquiry concludes innocence
```

---

## 7. Open Decisions

1. **[Configurable] Pre/Post Roll:** Default $T_{\text{pre}} = 3.0$s, $T_{\text{post}} = 5.0$s (8.0s total, cut directly from source video), configurable in `.env`.
2. **[Phase 2] Automated Face Blurring:** Blur non-flagged faces during clip transcoding (optional/recommended).
3. **[Configurable] Storage Ceiling:** Max 20 GB evidence cache with FIFO rotation for unconfirmed clips.
