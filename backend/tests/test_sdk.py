from sdk.llmguard_client import LLMGuardClient

def test_sdk_is_configurable_and_has_public_methods():
    client=LLMGuardClient(base_url='http://127.0.0.1:9',timeout=.01)
    assert client.health()['status']=='unavailable'
    assert client.analyze_batch(['hello'])['status']=='unavailable'

def test_sdk_reads_project_credentials_without_exposing_them(monkeypatch):
    monkeypatch.setenv('LLMGUARD_API_KEY', 'lgk_local-test')
    monkeypatch.setenv('LLMGUARD_PROJECT_ID', 'project-1')
    client = LLMGuardClient()
    assert client.api_key == 'lgk_local-test'
    assert client.project_id == 'project-1'
    headers = client._headers()
    assert headers['Authorization'] == 'Bearer lgk_local-test'
    assert headers['X-LLMGuard-Project'] == 'project-1'
    assert headers['X-Request-ID']
    assert 'lgk_local-test' not in repr(client)

def test_sdk_reads_base_url_and_closes_client(monkeypatch):
    monkeypatch.setenv('LLMGUARD_BASE_URL', 'http://127.0.0.1:9')
    client = LLMGuardClient()
    assert client.base_url == 'http://127.0.0.1:9'
    client.close()
