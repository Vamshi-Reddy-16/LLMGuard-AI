import pytest
from llmguard.dlp import inspect
def test_dlp_redacts_without_returning_matches():
    result=inspect('Contact demo@example.com; password=synthetic-secret.')
    assert '[EMAIL_REDACTED]' in result['redacted_text'] and '[PASSWORD_FIELD_REDACTED]' in result['redacted_text']
    assert all('demo@example.com' not in str(item) for item in result['findings'])
def test_dlp_limits_input():
    with pytest.raises(ValueError): inspect('x'*100_001)
