"""Integration tests for FastAPI backend using httpx/FastAPI TestClient."""

from __future__ import annotations

import pathlib

import cv2
import numpy as np
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from backend import Settings, create_app
from backend.ingest import QueuedViolation
from contracts import mock_event

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]


def _make_test_settings(tmp_path: pathlib.Path) -> Settings:
    db_path = tmp_path / "test_surveillance.db"
    return Settings(
        database_url=f"sqlite:///{db_path.as_posix()}",
        jwt_secret_key="test-secret-key",
        jwt_algorithm="HS256",
        jwt_expire_seconds=3600,
        demo_admin_username="admin",
        demo_admin_password="TestAdminPassword!123",
        demo_admin_full_name="Test Administrator",
        cameras_config_path=REPO_ROOT / "config" / "cameras.yaml",
        rules_config_path=REPO_ROOT / "config" / "rules.yaml",
        inference_config_path=REPO_ROOT / "config" / "inference.yaml",
        keyframes_dir=tmp_path / "keyframes",
        clips_dir=tmp_path / "clips",
        clip_pre_roll_seconds=3.0,
        clip_post_roll_seconds=5.0,
        ingest_cooldown_seconds=30.0,
        cors_origins=["http://localhost:5173"],
    )


def _login_headers(client: TestClient, username: str = "admin", password: str = "TestAdminPassword!123") -> dict[str, str]:
    resp = client.post("/api/v1/auth/login", json={"username": username, "password": password})
    assert resp.status_code == 200, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_sqlite_wal_pragmas_seed_and_auth_endpoints(tmp_path: pathlib.Path) -> None:
    app = create_app(_make_test_settings(tmp_path))
    with TestClient(app) as client:
        with app.state.engine.connect() as conn:
            journal_mode = conn.execute(text("PRAGMA journal_mode;")).scalar_one()
            foreign_keys = conn.execute(text("PRAGMA foreign_keys;")).scalar_one()
            assert str(journal_mode).lower() == "wal"
            assert int(foreign_keys) == 1

        bad_login = client.post(
            "/api/v1/auth/login",
            json={"username": "admin", "password": "wrong-password"},
        )
        assert bad_login.status_code == 401
        err = bad_login.json()
        assert err["error_code"] == "UNAUTHORIZED"
        assert "timestamp" in err

        headers = _login_headers(client)
        me_resp = client.get("/api/v1/auth/me", headers=headers)
        assert me_resp.status_code == 200
        assert me_resp.json()["username"] == "admin"
        assert me_resp.json()["role"] == "ADMIN"

        cams_resp = client.get("/api/v1/cameras", headers=headers)
        assert cams_resp.status_code == 200
        cam_ids = {c["camera_id"] for c in cams_resp.json()}
        assert {"CAM_CORRIDOR_01", "CAM_DRIVEWAY_01"} <= cam_ids


def test_websocket_receives_new_incident_and_cooldown_dedup(tmp_path: pathlib.Path) -> None:
    app = create_app(_make_test_settings(tmp_path))
    with TestClient(app) as client:
        headers = _login_headers(client)
        trigger_frame = np.full((360, 640, 3), 40, dtype=np.uint8)

        with client.websocket_connect("/ws/alerts") as ws:
            ev1 = mock_event(rule_type="RESTRICTED_AREA", primary_track_id=42)
            v1, _ = app.state.ingestor.ingest_one(
                QueuedViolation(event=ev1, trigger_frame=trigger_frame),
                dispatch_clip_job=False,
            )
            assert v1 is not None

            msg = ws.receive_json()
            assert msg["event_type"] == "NEW_INCIDENT"
            assert msg["data"]["violation_id"] == ev1.violation_id
            assert msg["data"]["clip_status"] == "PENDING"
            keyframe_url = msg["data"]["keyframe_url"]

            # Keyframe image is saved and served
            kf_resp = client.get(keyframe_url, headers=headers)
            assert kf_resp.status_code == 200
            assert kf_resp.headers["content-type"] == "image/jpeg"
            assert len(kf_resp.content) > 100

        # Same (camera, rule_type, track) within 30s cooldown is suppressed
        ev_dup = mock_event(rule_type="RESTRICTED_AREA", primary_track_id=42)
        ev_dup = ev_dup.model_copy(update={"trigger_pts_ms": ev1.trigger_pts_ms + 10000.0})
        suppressed, _ = app.state.ingestor.ingest_one(
            QueuedViolation(event=ev_dup, trigger_frame=trigger_frame),
            dispatch_clip_job=False,
        )
        assert suppressed is None


def test_list_filter_review_audit_and_statistics(tmp_path: pathlib.Path) -> None:
    app = create_app(_make_test_settings(tmp_path))
    with TestClient(app) as client:
        headers = _login_headers(client)
        frame = np.zeros((360, 640, 3), dtype=np.uint8)

        ev_restricted = mock_event(
            rule_type="RESTRICTED_AREA",
            camera_id="CAM_CORRIDOR_01",
            rule_id="RC_RESTRICTED_SERVER_01",
            severity="MEDIUM",
            primary_track_id=11,
        )
        ev_parking = mock_event(
            rule_type="NO_PARKING",
            camera_id="CAM_DRIVEWAY_01",
            rule_id="RC_PARKING_FIRE_LANE_01",
            severity="LOW",
            primary_track_id=22,
            dwell_time_seconds=5.0,
        )
        app.state.ingestor.ingest_one(QueuedViolation(event=ev_restricted, trigger_frame=frame), dispatch_clip_job=False)
        app.state.ingestor.ingest_one(QueuedViolation(event=ev_parking, trigger_frame=frame), dispatch_clip_job=False)

        list_all = client.get("/api/v1/violations", headers=headers)
        assert list_all.status_code == 200
        assert list_all.json()["total_count"] == 2

        list_filtered = client.get(
            "/api/v1/violations",
            params={"rule_type": "NO_PARKING", "severity": "LOW"},
            headers=headers,
        )
        assert list_filtered.status_code == 200
        assert list_filtered.json()["total_count"] == 1
        assert list_filtered.json()["items"][0]["violation_id"] == ev_parking.violation_id

        # Review transition: PENDING_REVIEW -> UNDER_INVESTIGATION -> CONFIRMED
        r1 = client.patch(
            f"/api/v1/violations/{ev_restricted.violation_id}/review",
            json={"review_status": "UNDER_INVESTIGATION", "review_notes": "Checking entry log."},
            headers=headers,
        )
        assert r1.status_code == 200
        assert r1.json()["review_status"] == "UNDER_INVESTIGATION"
        assert len(r1.json()["audit_history"]) == 1

        r2 = client.patch(
            f"/api/v1/violations/{ev_restricted.violation_id}/review",
            json={"review_status": "CONFIRMED", "review_notes": "Verified unauthorized entry."},
            headers=headers,
        )
        assert r2.status_code == 200
        body = r2.json()
        assert body["review_status"] == "CONFIRMED"
        assert len(body["audit_history"]) == 2
        assert body["audit_history"][0]["previous_status"] == "PENDING_REVIEW"
        assert body["audit_history"][1]["previous_status"] == "UNDER_INVESTIGATION"
        assert body["audit_history"][1]["new_status"] == "CONFIRMED"
        assert body["audit_history"][1]["reviewer_username"] == "admin"

        # Terminal CONFIRMED status cannot transition again
        r_bad = client.patch(
            f"/api/v1/violations/{ev_restricted.violation_id}/review",
            json={"review_status": "DISMISSED", "review_notes": "Attempt invalid overwrite."},
            headers=headers,
        )
        assert r_bad.status_code == 400
        assert r_bad.json()["error_code"] == "INVALID_STATUS_TRANSITION"

        stats = client.get("/api/v1/statistics/overview", headers=headers)
        assert stats.status_code == 200
        s = stats.json()
        assert s["total_violations_recorded"] == 2
        assert s["confirmed_count"] == 1
        assert s["pending_review_count"] == 1
        assert s["violations_by_rule_type"]["RESTRICTED_AREA"] == 1
        assert s["violations_by_rule_type"]["NO_PARKING"] == 1


def test_direct_ffmpeg_clip_generation_and_http_206_range(tmp_path: pathlib.Path) -> None:
    video_path = tmp_path / "source_clip.mp4"
    writer = cv2.VideoWriter(
        str(video_path),
        cv2.VideoWriter_fourcc(*"mp4v"),
        10.0,
        (320, 240),
    )
    assert writer.isOpened()
    for idx in range(60):  # 6.0s video
        img = np.full((240, 320, 3), (idx * 4) % 255, dtype=np.uint8)
        writer.write(img)
    writer.release()

    app = create_app(_make_test_settings(tmp_path))
    with TestClient(app) as client:
        headers = _login_headers(client)
        trigger_frame = np.full((240, 320, 3), 120, dtype=np.uint8)
        ev = mock_event(rule_type="RESTRICTED_AREA", primary_track_id=55)
        ev = ev.model_copy(update={"trigger_frame_index": 30, "trigger_pts_ms": 3000.0})

        violation, clip_future = app.state.ingestor.ingest_one(
            QueuedViolation(
                event=ev,
                trigger_frame=trigger_frame,
                source_video_path=video_path,
            ),
            dispatch_clip_job=True,
        )
        assert violation is not None
        assert clip_future is not None
        clip_future.result(timeout=30)

        detail = client.get(f"/api/v1/violations/{ev.violation_id}", headers=headers)
        assert detail.status_code == 200
        ev_meta = detail.json()["evidence"]
        assert ev_meta["clip_status"] == "READY"
        clip_url = ev_meta["clip_url"]
        assert clip_url is not None

        # HTTP 206 Partial Content byte-range request
        range_resp = client.get(
            clip_url,
            headers={**headers, "Range": "bytes=0-1023"},
        )
        assert range_resp.status_code == 206
        assert range_resp.headers["accept-ranges"] == "bytes"
        assert range_resp.headers["content-range"].startswith("bytes 0-")
        assert len(range_resp.content) <= 1024
        assert len(range_resp.content) > 0

        # Invalid out-of-bounds range returns 416
        bad_range = client.get(
            clip_url,
            headers={**headers, "Range": "bytes=999999999-"},
        )
        assert bad_range.status_code == 416


def test_missing_video_marks_clip_failed_and_keeps_keyframe(tmp_path: pathlib.Path) -> None:
    app = create_app(_make_test_settings(tmp_path))
    with TestClient(app) as client:
        headers = _login_headers(client)
        ev = mock_event(rule_type="RESTRICTED_AREA", primary_track_id=77)
        _, clip_future = app.state.ingestor.ingest_one(
            QueuedViolation(
                event=ev,
                trigger_frame=np.zeros((240, 320, 3), dtype=np.uint8),
                source_video_path=tmp_path / "does_not_exist.mp4",
            ),
            dispatch_clip_job=True,
        )
        assert clip_future is not None
        clip_future.result(timeout=10)

        detail = client.get(f"/api/v1/violations/{ev.violation_id}", headers=headers)
        assert detail.status_code == 200
        ev_meta = detail.json()["evidence"]
        assert ev_meta["clip_status"] == "FAILED"
        kf_resp = client.get(ev_meta["keyframe_url"], headers=headers)
        assert kf_resp.status_code == 200
