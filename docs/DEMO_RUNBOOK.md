# Demo Presentation Runbook (`DEMO_RUNBOOK.md`)

A repeatable step-by-step guide for running the **AI-Based Surveillance Rule Violation Detection System** live demo on an Intel laptop.

---

## 1. Pre-Demo Checklist

1. Confirm demo videos exist under `data/videos/`:
   - `data/videos/corridor_test_01.mp4` (pedestrians dwelling in the configured `RESTRICTED_AREA` polygon in `config/rules.yaml`).
   - *(Optional `NO_PARKING` live trigger)* A recorded `.mp4` showing a vehicle parked stationary inside `RC_PARKING_FIRE_LANE_01` for `>= 5.0s`.
2. Ensure `.env` exists (copy from `.env.example` if needed) with `DEMO_ADMIN_USERNAME=admin` and `DEMO_ADMIN_PASSWORD=Admin@123`.
3. Clean any previous demo database and generated keyframes/clips:
   ```bash
   python scripts/reset_demo.py
   ```
   **Expected Output:**
   ```text
   Demo state reset complete:
     DB files removed:   [...]
     Keyframes removed:  N
     Clips removed:      N
   ```

---

## 2. Live Execution Script

### Step 1 — Start Unified Backend + Pipeline Loop (Terminal 1)
```bash
python scripts/run_demo.py
# Or: make demo
```
**Expected Output:**
```text
Starting demo backend at http://127.0.0.1:8000 (API docs: /docs)
Pipeline auto-start: enabled | loop_video=true
Start the frontend in another terminal: cd frontend && npm run dev
INFO:     Started server process [...]
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```
*Background activity:* Seeds `admin`, `config/cameras.yaml`, and `config/rules.yaml`, then loops `.mp4` feeds through `YOLOv8n + ByteTrack -> RuleEngine -> Ingestion Queue`.

### Step 2 — Start Frontend Console (Terminal 2)
```bash
cd frontend
npm run dev
```
**Expected Output:**
```text
VITE v6.x  ready in ... ms
➜  Local:   http://127.0.0.1:5173/
```

### Step 3 — Walk Through All 4 Views in Browser
1. Open **`http://127.0.0.1:5173/login`**.
2. Sign in with **`admin` / `Admin@123`**.
   - **Verify:** Redirects to `/dashboard`; navbar shows green **`WS Live`** indicator.
3. Wait `5–15s` on **`/dashboard`** while `corridor_test_01.mp4` processes.
   - **Verify:** Toast banner **`"Potential Violation Detected, Requires Review"`** slides in, KPI counters increment (`Pending Review`), and incident rows appear with annotated keyframe thumbnails.
4. Click **`Violations`** in the top nav (**`/violations`**).
   - **Verify:** Paginated table displays incidents, **Rule Type / Review Status / Camera** filters work cleanly, and thumbnails load via `?token=...`.
5. Click **`Review Evidence`** on a pending incident (**`/violations/:id`**).
   - **Verify:** If `clip_status` is still `PENDING`, an amber **"Clip processing"** banner is displayed above the keyframe and switches to the HTML5 player automatically on `CLIP_READY`.
   - **Verify:** Play and scrub the `8s` H.264 clip (served via HTTP `206 Partial Content`), inspect telemetry (`Confidence %`, `Track #`, `Dwell Time`, `Trigger PTS`), enter **Review Notes**, and click **Confirm** / **Dismiss** / **Investigate**.
   - **Verify:** Status badge updates immediately and a new immutable entry appears under **Immutable Audit History**.

---

## 3. Troubleshooting & Fallback Plan

| Issue During Live Demo | Immediate Recovery Action |
|---|---|
| **Pipeline misses a trigger on custom footage** | Check/adjust polygon vertices interactively with `python scripts/pick_zone.py --video <path>`, paste into `config/rules.yaml`, and restart `scripts/run_demo.py`. |
| **No parked-vehicle `.mp4` triggers `NO_PARKING`** | Demonstrate unit-tested stationary vs. moving vehicle discrimination with `python -m pytest rules/tests -v`. |
| **FFmpeg clip fails or takes too long** | Phase 1 keyframe (`KEY_<id>.jpg`) is already saved and served even if Phase 2 sets `clip_status=FAILED`. Confirm keyframe tab renders cleanly. |
| **WebSocket `WS Live` briefly disconnects** | The frontend auto-reconnects with exponential backoff and automatically refetches `PENDING_REVIEW` alerts on reconnect, or click **Refresh** on `/dashboard`. |
| **Complete UI / browser issue fallback** | Show annotated offline output video directly from `python scripts/run_vision_demo.py --video data/videos/corridor_test_01.mp4` (`outputs/corridor_test_01_annotated.mp4`) and Swagger API at `http://127.0.0.1:8000/docs`. |

---

## 4. Clean Shutdown & Reset
Press `Ctrl+C` in both terminals and run `python scripts/reset_demo.py` to leave storage clean before the next run.
