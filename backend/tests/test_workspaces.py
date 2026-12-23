from fastapi.testclient import TestClient

from llmguard.api import app


def test_project_credentials_are_scoped_hashed_and_revocable(tmp_path, monkeypatch):
    import llmguard.api as api
    import llmguard.reviews as reviews
    db_path = tmp_path / "workspace.sqlite3"
    monkeypatch.setattr(api, "DB_PATH", db_path)
    monkeypatch.setattr(reviews, "DB_PATH", db_path)
    client = TestClient(app)

    project = client.post("/api/v1/projects", json={"name": "Support assistant", "category": "customer_support"}).json()
    project_id = project["project_id"]
    created = client.post(f"/api/v1/projects/{project_id}/credentials", json={"name": "integration", "scopes": ["analyze:prompt"]})
    assert created.status_code == 201
    secret = created.json()["secret"]
    assert secret.startswith("lgk_")
    listed = client.get(f"/api/v1/projects/{project_id}/credentials").json()["credentials"][0]
    assert "secret" not in listed and listed["key_prefix"] == secret[:12]

    headers = {"Authorization": f"Bearer {secret}"}
    assert client.post("/gateway/v1/inspect", json={"prompt": "Summarize this fixture."}, headers=headers).status_code == 200
    assert client.post("/gateway/v1/inspect", json={"batch": ["one"]}, headers=headers).status_code == 403

    key_id = listed["key_id"]
    assert client.delete(f"/api/v1/projects/{project_id}/credentials/{key_id}").status_code == 204
    assert client.post("/gateway/v1/inspect", json={"prompt": "Summarize this fixture."}, headers=headers).status_code == 401


def test_unknown_project_is_not_accepted():
    response = TestClient(app).get("/api/v1/projects/not-a-project")
    assert response.status_code == 404
