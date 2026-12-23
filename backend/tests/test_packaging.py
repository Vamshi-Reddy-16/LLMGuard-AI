def test_sdk_is_importable_as_installed_public_package():
    from sdk import LLMGuardClient
    assert LLMGuardClient.__name__ == 'LLMGuardClient'
