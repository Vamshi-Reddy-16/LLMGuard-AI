from fastapi.testclient import TestClient

from llmguard.api import app


def test_audit_events_and_session_revocation(tmp_path, monkeypatch):
    import llmguard.api as api
    monkeypatch.setattr(api, "DB_PATH", tmp_path / "audit.sqlite3")
    client = TestClient(app); password = "audit secure password 123"
    client.post("/api/v1/auth/register", json={"email": "audit@example.com", "display_name": "Audit", "password": password})
    logged = client.post("/api/v1/auth/login", json={"email": "audit@example.com", "password": password}).json(); csrf = logged["csrf_token"]
    org = client.get("/api/v1/organizations").json()["organizations"][0]["organization_id"]
    events = client.get(f"/api/v1/organizations/{org}/audit-events")
    assert events.status_code == 200 and any(x["action"] == "account.registration" for x in events.json()["events"])
    sessions = client.get("/api/v1/auth/sessions").json()["sessions"]
    assert sessions and client.delete(f"/api/v1/auth/sessions/{sessions[0]['session_id']}", headers={"X-CSRF-Token": csrf}).status_code == 204
    assert client.get("/api/v1/auth/me").status_code == 401
