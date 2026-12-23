from sdk.llmguard_client import LLMGuardClient

def test_sdk_is_configurable_and_has_public_methods():
    client=LLMGuardClient(base_url='http://127.0.0.1:9',timeout=.01)
    assert client.health()['status']=='unavailable'
    assert client.analyze_batch(['hello'])['status']=='unavailable'
