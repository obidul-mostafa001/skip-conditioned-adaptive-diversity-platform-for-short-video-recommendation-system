"""
End-to-end FastAPI integration tests covering:
- User registration, login, JWT authentication, and persistent profile
- Video catalog retrieval
- Interaction ingestion, skip detection, and idempotency
- Adaptive recommendation updates across user interactions
- Researcher dashboard endpoints (signals, controller, explanations, comparison, offline metrics)
"""

import os
import tempfile
import pytest
from fastapi.testclient import TestClient

# Use isolated temporary SQLite DB for tests before importing app
_tmp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_tmp_db.close()
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp_db.name}"

from app.main import app  # noqa: E402


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_full_research_workflow(client: TestClient):
    # 1. Health & offline metrics (public read-only)
    assert client.get("/health").status_code == 200
    offline = client.get("/api/researcher/offline-metrics")
    assert offline.status_code == 200
    assert offline.json()["artifact_type"] == "verified_offline_benchmark_results"

    # 2. Register & Login
    reg = client.post(
        "/api/auth/register",
        json={"username": "researcher1", "email": "researcher1@rmstu.edu", "password": "securepassword"},
    )
    assert reg.status_code == 201
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    login = client.post(
        "/api/auth/login",
        json={"email": "researcher1@rmstu.edu", "password": "securepassword"},
    )
    assert login.status_code == 200
    assert client.get("/api/auth/me", headers=headers).json()["username"] == "researcher1"

    # 3. Videos seeded
    vids = client.get("/api/videos").json()
    assert len(vids) >= 20

    # 4. Initial cold-start recommendations
    rec0 = client.get("/api/recommendations", headers=headers)
    assert rec0.status_code == 200
    d0 = rec0.json()
    assert len(d0["items"]) == 5
    assert d0["signals"]["is_cold_start"] is True
    assert d0["signals"]["q_value"] == 0.5
    assert d0["signals"]["h_value"] == 0.5

    # 5. Record repeated skips on same category (381) + verify idempotency
    cat_381_videos = [v for v in vids if v["category_id"] == 381][:3]
    for idx, v in enumerate(cat_381_videos):
        evt_payload = {
            "video_id": v["id"],
            "event_type": "skipped",
            "playing_time_ms": 1200,
            "duration_ms": v["duration_ms"],
            "playback_started": True,
            "explicit_skip": True,
            "client_event_id": f"evt-skip-{idx}",
        }
        r1 = client.post("/api/interactions", json=evt_payload, headers=headers)
        assert r1.status_code == 201
        assert r1.json()["deduplicated"] is False
        # Duplicate click with same client_event_id must deduplicate
        r2 = client.post("/api/interactions", json=evt_payload, headers=headers)
        assert r2.status_code == 201
        assert r2.json()["deduplicated"] is True

    # 6. Verify Q(u), H(u), and gamma increased dynamically
    rec1 = client.post("/api/recommendations/next", json={"controller_type": "multiplicative"}, headers=headers)
    assert rec1.status_code == 200
    d1 = rec1.json()
    assert d1["signals"]["q_value"] > 0.8
    assert d1["signals"]["h_value"] == 1.0
    assert d1["controller"]["gamma"] > d0["controller"]["gamma"]

    # 7. Researcher dashboard endpoints
    sig_res = client.get("/api/researcher/user-signals", headers=headers)
    assert sig_res.status_code == 200
    assert sig_res.json()["total_skips"] == 3

    ctrl_res = client.get("/api/researcher/controller?controller_type=additive", headers=headers)
    assert ctrl_res.status_code == 200
    assert ctrl_res.json()["controller_type"] == "additive"

    exp_res = client.get("/api/researcher/explanations", headers=headers)
    assert exp_res.status_code == 200
    assert len(exp_res.json()["items"]) == 5

    comp_res = client.get("/api/researcher/comparison", headers=headers)
    assert comp_res.status_code == 200
    assert len(comp_res.json()["methods"]) == 4
