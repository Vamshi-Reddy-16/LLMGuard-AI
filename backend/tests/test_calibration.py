from llmguard.calibration import decide, ece

def test_policy_abstains_on_disagreement():
    assert decide(.2,True)['decision']=='abstain'

def test_policy_has_explicit_risk_routes():
    assert decide(.8)['recommendation']=='hold_for_policy_check'
    assert decide(.1)['decision']=='low_indicator'

def test_ece_is_bounded():
    assert 0 <= ece([0,1],[.1,.9]) <= 1
