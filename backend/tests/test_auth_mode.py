from fastapi.testclient import TestClient

from llmguard.api import app


def test_require_auth_switch_blocks_legacy_api_routes(monkeypatch):
    monkeypatch.setenv("LLMGUARD_REQUIRE_AUTH", "true")
    client = TestClient(app)
    assert client.get("/api/health").status_code == 200
    assert client.get("/api/v1/models").status_code == 401
