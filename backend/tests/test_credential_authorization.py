from fastapi.testclient import TestClient

from llmguard.api import app


def test_org_project_credentials_require_membership_permission(tmp_path, monkeypatch):
    import llmguard.api as api
    monkeypatch.setattr(api, "DB_PATH", tmp_path / "credentials-org.sqlite3")
    client = TestClient(app); password = "credential secure password 123"
    client.post("/api/v1/auth/register", json={"email": "owner@cred.test", "display_name": "Owner", "password": password})
    csrf = client.post("/api/v1/auth/login", json={"email": "owner@cred.test", "password": password}).json()["csrf_token"]
    org = client.get("/api/v1/organizations").json()["organizations"][0]["organization_id"]
    project = client.post(f"/api/v1/organizations/{org}/projects", json={"name": "Owned"}, headers={"X-CSRF-Token": csrf}).json()
    created = client.post(f"/api/v1/projects/{project['project_id']}/credentials", json={"name": "owned", "scopes": ["analyze:prompt"]}, headers={"X-CSRF-Token": csrf})
    assert created.status_code == 201 and created.json()["credential"]["created_by"]
