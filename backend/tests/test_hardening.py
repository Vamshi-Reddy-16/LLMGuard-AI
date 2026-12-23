from fastapi.testclient import TestClient
from llmguard.api import app

def test_request_metadata_and_unicode():
    response=TestClient(app).post('/api/v1/analyze/prompt',json={'text':'Café — summarize safely.'})
    assert response.status_code==200 and response.headers['X-Request-ID'] and 'X-Process-Time-Ms' in response.headers

def test_oversized_and_malformed_requests():
    client=TestClient(app)
    assert client.post('/api/v1/analyze/prompt',json={'text':'x'*100001}).status_code==422
    assert client.post('/api/v1/analyze/batch',json={'texts':[]}).status_code==422

def test_user_controlled_scan_deletion():
    client=TestClient(app); created=client.post('/api/v1/analyze/prompt',json={'text':'hello'}).json()['scan_id']
    assert client.delete('/api/v1/scans/'+created).status_code==204
    assert client.get('/api/v1/scans/'+created).status_code==404
