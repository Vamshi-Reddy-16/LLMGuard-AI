from fastapi.testclient import TestClient

from llmguard.api import app


def test_policy_draft_simulation_and_immutable_publish(tmp_path, monkeypatch):
    import llmguard.api as api
    import llmguard.reviews as reviews
    db_path = tmp_path / "policy.sqlite3"
    monkeypatch.setattr(api, "DB_PATH", db_path)
    monkeypatch.setattr(reviews, "DB_PATH", db_path)
    client = TestClient(app)
    project = client.post("/api/v1/projects", json={"name": "Policy project"}).json()
    pid = project["project_id"]
    config = {"version": "1.1", "sources": ["prompt"], "max_chars": 1000, "external_provider": False, "high_threshold": .6, "review_threshold": .2, "require_transformer": False, "uncertainty": "manual_review", "retention": "minimal"}
    created = client.post(f"/api/v1/projects/{pid}/policy-versions", json={"policy_id": "general_assistant", "config": config})
    assert created.status_code == 201
    vid = created.json()["version_id"]
    simulation = client.post(f"/api/v1/policy-versions/{vid}/simulate", json={"assessments": [{"risk_score": .3}]})
    assert simulation.status_code == 200 and simulation.json()["mutated_live_policy"] is False
    assert client.post(f"/api/v1/policy-versions/{vid}/publish").status_code == 200
    assert client.post(f"/api/v1/policy-versions/{vid}/publish").status_code == 409


def test_invalid_policy_draft_is_rejected(tmp_path, monkeypatch):
    import llmguard.api as api
    db_path = tmp_path / "invalid-policy.sqlite3"
    monkeypatch.setattr(api, "DB_PATH", db_path)
    client = TestClient(app)
    pid = client.post("/api/v1/projects", json={"name": "Invalid policy project"}).json()["project_id"]
    response = client.post(f"/api/v1/projects/{pid}/policy-versions", json={"policy_id": "general_assistant", "config": {"high_threshold": 2}})
    assert response.status_code == 422
