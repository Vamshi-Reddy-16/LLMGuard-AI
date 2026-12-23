from fastapi.testclient import TestClient

from llmguard.api import app


def test_registration_login_csrf_logout_and_password_revocation(tmp_path, monkeypatch):
    import llmguard.api as api
    db_path = tmp_path / "auth.sqlite3"
    monkeypatch.setattr(api, "DB_PATH", db_path)
    client = TestClient(app)
    payload = {"email": "Owner@Example.com", "display_name": "Owner", "password": "correct horse battery staple"}
    registered = client.post("/api/v1/auth/register", json=payload)
    assert registered.status_code == 201
    assert client.post("/api/v1/auth/register", json=payload).status_code == 422
    assert client.post("/api/v1/auth/login", json={"email": payload["email"], "password": "wrong password"}).status_code == 401
    logged = client.post("/api/v1/auth/login", json={"email": payload["email"], "password": payload["password"]})
    assert logged.status_code == 200
    csrf = logged.json()["csrf_token"]
    assert client.get("/api/v1/auth/me").status_code == 200
    assert client.post("/api/v1/organizations", json={"name": "No CSRF"}).status_code == 403
    created = client.post("/api/v1/organizations", json={"name": "Secure Org"}, headers={"X-CSRF-Token": csrf})
    assert created.status_code == 201
    changed = client.post("/api/v1/auth/password", json={"password": "new secure password 123"}, headers={"X-CSRF-Token": csrf})
    assert changed.status_code == 200
    assert client.get("/api/v1/auth/me").status_code == 401


def test_short_password_and_invalid_account_are_generic(tmp_path, monkeypatch):
    import llmguard.api as api
    monkeypatch.setattr(api, "DB_PATH", tmp_path / "auth-invalid.sqlite3")
    client = TestClient(app)
    assert client.post("/api/v1/auth/register", json={"email": "a@example.com", "display_name": "A", "password": "short"}).status_code == 422
    response = client.post("/api/v1/auth/login", json={"email": "missing@example.com", "password": "not a real password"})
    assert response.status_code == 401 and response.json()["detail"] == "invalid email or password"
