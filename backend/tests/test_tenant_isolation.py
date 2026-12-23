from fastapi.testclient import TestClient

from llmguard.api import app


def _account(client, email):
    password = "tenant secure password 123"
    client.post("/api/v1/auth/register", json={"email": email, "display_name": email.split("@")[0], "password": password})
    result = client.post("/api/v1/auth/login", json={"email": email, "password": password}).json()
    return result["csrf_token"]


def test_organization_project_scans_are_not_cross_tenant(tmp_path, monkeypatch):
    import llmguard.api as api
    monkeypatch.setattr(api, "DB_PATH", tmp_path / "tenant.sqlite3")
    a, b = TestClient(app), TestClient(app)
    csrf_a = _account(a, "a@example.com"); csrf_b = _account(b, "b@example.com")
    org_a = a.get("/api/v1/organizations").json()["organizations"][0]["organization_id"]
    org_b = b.get("/api/v1/organizations").json()["organizations"][0]["organization_id"]
    project = a.post(f"/api/v1/organizations/{org_a}/projects", json={"name": "A project"}, headers={"X-CSRF-Token": csrf_a}).json()
    pid = project["project_id"]
    assert a.post(f"/api/v1/organizations/{org_a}/projects/{pid}/analyze/prompt", json={"text": "local fixture"}, headers={"X-CSRF-Token": csrf_a}).status_code == 200
    assert b.get(f"/api/v1/organizations/{org_a}/projects/{pid}/scans").status_code == 403
    assert a.get(f"/api/v1/organizations/{org_b}/projects/{pid}/scans").status_code == 403
