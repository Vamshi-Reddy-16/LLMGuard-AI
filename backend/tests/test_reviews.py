from fastapi.testclient import TestClient
from llmguard.api import app

def test_review_state_history_and_invalid_transition():
    c=TestClient(app); scan=c.post('/api/v1/analyze/prompt',json={'text':'hello'}).json()['scan_id']; review=c.post('/api/v1/scans/'+scan+'/reviews',json={'notes':'initial'}).json(); rid=review['review_id']
    assert c.patch('/api/v1/reviews/'+rid,json={'status':'reviewed_benign','rationale':'evidence reviewed'}).status_code==200
    body=c.get('/api/v1/reviews/'+rid).json(); assert len(body['events'])==2
    assert c.patch('/api/v1/reviews/'+rid,json={'status':'pending'}).status_code==422

def test_review_deleted_with_scan():
    c=TestClient(app); scan=c.post('/api/v1/analyze/prompt',json={'text':'hello'}).json()['scan_id']; rid=c.post('/api/v1/scans/'+scan+'/reviews',json={}).json()['review_id']; assert c.delete('/api/v1/scans/'+scan).status_code==204; assert c.get('/api/v1/reviews/'+rid).status_code==404
