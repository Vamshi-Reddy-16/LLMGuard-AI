from llmguard.providers import GeminiProvider

def test_gemini_requires_consent_before_external_use():
    assert GeminiProvider().assess("harmless fixture")["status"] == "consent_required"

def test_gemini_offline_status_is_explicit_and_bounded():
    result=GeminiProvider(max_chars=4).assess("too long", consent=True)
    assert result["status"] in {"rejected", "unavailable"}
