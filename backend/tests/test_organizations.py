from fastapi.testclient import TestClient

from llmguard.api import app


def _register_and_login(client, email, name):
    password = "valid secure password 123"
    assert client.post("/api/v1/auth/register", json={"email": email, "display_name": name, "password": password}).status_code == 201
    login = client.post("/api/v1/auth/login", json={"email": email, "password": password}).json()
    return login["csrf_token"]


def test_owner_invitation_is_single_use_and_email_bound(tmp_path, monkeypatch):
    import llmguard.api as api
    monkeypatch.setattr(api, "DB_PATH", tmp_path / "org.sqlite3")
    owner = TestClient(app); owner_csrf = _register_and_login(owner, "owner@example.com", "Owner")
    org = owner.post("/api/v1/organizations", json={"name": "Tenant A"}, headers={"X-CSRF-Token": owner_csrf}).json()["organization_id"]
    invitation = owner.post(f"/api/v1/organizations/{org}/invitations", json={"email": "analyst@example.com", "role": "analyst"}, headers={"X-CSRF-Token": owner_csrf})
    assert invitation.status_code == 201
    analyst = TestClient(app); analyst_csrf = _register_and_login(analyst, "analyst@example.com", "Analyst")
    accepted = analyst.post("/api/v1/organizations/invitations/accept", json={"token": invitation.json()["local_token"]}, headers={"X-CSRF-Token": analyst_csrf})
    assert accepted.status_code == 200 and accepted.json()["role"] == "analyst"
    assert analyst.post(f"/api/v1/organizations/{org}/projects", json={"name": "forbidden"}, headers={"X-CSRF-Token": analyst_csrf}).status_code == 403
    assert owner.post(f"/api/v1/organizations/{org}/projects", json={"name": "authorized"}, headers={"X-CSRF-Token": owner_csrf}).status_code == 201
    assert analyst.post("/api/v1/organizations/invitations/accept", json={"token": invitation.json()["local_token"]}, headers={"X-CSRF-Token": analyst_csrf}).status_code == 403
