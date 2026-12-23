from fastapi.testclient import TestClient

from llmguard.api import app


def test_model_registry_reports_actual_transformer_revision():
    response = TestClient(app).get("/api/v1/model-registry")
    assert response.status_code == 200
    transformer = next(item for item in response.json()["models"] if item["type"] == "pretrained_transformer")
    assert transformer["revision"] == "90c9989b1a342275dd0d1a95aad283c04e075671"
    assert transformer["availability"] in {"available", "unavailable"}
