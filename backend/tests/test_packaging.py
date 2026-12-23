def test_sdk_is_importable_as_installed_public_package():
    from sdk.llmguard_client import LLMGuardClient
    assert LLMGuardClient.__name__ == 'LLMGuardClient'
