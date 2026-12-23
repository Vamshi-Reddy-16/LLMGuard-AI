import io

from fastapi.testclient import TestClient

from llmguard.api import app


def test_document_rejects_invalid_pdf_signature():
    response = TestClient(app).post(
        "/api/v1/analyze/document",
        files={"file": ("not-a-pdf.pdf", io.BytesIO(b"plain text"), "application/pdf")},
    )
    assert response.status_code == 415


def test_document_rejects_empty_text_file():
    response = TestClient(app).post(
        "/api/v1/analyze/document",
        files={"file": ("empty.txt", io.BytesIO(b"  "), "text/plain")},
    )
    assert response.status_code == 422


def test_document_filename_is_reduced_to_basename():
    response = TestClient(app).post(
        "/api/v1/analyze/document",
        files={"file": ("../../private.txt", io.BytesIO(b"summarize this"), "text/plain")},
    )
    assert response.status_code == 200
    assert response.json()["result"]["filename"] == "private.txt"


def test_configured_api_key_protects_non_health_routes(monkeypatch):
    monkeypatch.setenv("LLMGUARD_API_KEY", "local-test-key")
    client = TestClient(app)
    assert client.get("/api/v1/models").status_code == 401
    assert client.get("/api/health").status_code == 200
    assert client.get("/api/v1/models", headers={"X-LLMGuard-API-Key": "local-test-key"}).status_code == 200
