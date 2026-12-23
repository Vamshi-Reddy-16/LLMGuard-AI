import pytest
from llmguard.policy import evaluate_policy, validate_policy, PROFILES

def test_high_sensitivity_requires_available_transformer():
    result=evaluate_policy('high_sensitivity',{'risk_score':.1,'transformer':{'status':'unavailable'}},'prompt')
    assert result['decision']=='abstain'

def test_rag_policy_excludes_high_risk_context():
    result=evaluate_policy('rag_retrieval',{'risk_score':.8,'transformer':{'status':'available'}},'retrieved_context')
    assert result['recommended_handling']=='exclude_or_hold_for_manual_approval'

def test_policy_rejects_invalid_profile_and_source():
    with pytest.raises(ValueError): validate_policy({'version':'x'})
    assert evaluate_policy('general_assistant',{'risk_score':0},'document')['decision']=='unsupported'

def test_policy_conflict_is_deterministic_review():
    result=evaluate_policy('general_assistant',{'risk_score':.1,'detector_disagreement':True},'prompt')
    assert result['decision']=='review' and 'detector_disagreement' in result['applied_rules']
