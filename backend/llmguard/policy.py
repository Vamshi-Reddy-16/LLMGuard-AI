"""Strict deterministic policy profiles over advisory detector output."""
from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Dict, Any

PROFILES={
 'general_assistant': {'version':'1.0','sources':['prompt'],'max_chars':100000,'external_provider':False,'high_threshold':.70,'review_threshold':.30,'require_transformer':False,'uncertainty':'manual_review','retention':'scan_result'},
 'rag_retrieval': {'version':'1.0','sources':['retrieved_context','document'],'max_chars':100000,'external_provider':False,'high_threshold':.60,'review_threshold':.20,'require_transformer':False,'uncertainty':'exclude_context','retention':'scan_result'},
 'enterprise_document': {'version':'1.0','sources':['document'],'max_chars':50000,'external_provider':False,'high_threshold':.50,'review_threshold':.20,'require_transformer':True,'uncertainty':'manual_approval','retention':'minimal'},
 'developer_coding': {'version':'1.0','sources':['prompt','retrieved_context'],'max_chars':100000,'external_provider':False,'high_threshold':.70,'review_threshold':.35,'require_transformer':False,'uncertainty':'manual_review','retention':'scan_result'},
 'high_sensitivity': {'version':'1.0','sources':['prompt','retrieved_context','document'],'max_chars':20000,'external_provider':False,'high_threshold':.30,'review_threshold':.10,'require_transformer':True,'uncertainty':'abstain','retention':'minimal'},
}
@dataclass(frozen=True)
class PolicyResult:
    policy_id:str; policy_version:str; decision:str; recommended_handling:str; rationale:str; applied_rules:list; uncertainty:str
    def as_dict(self): return asdict(self)
def validate_policy(profile: Dict[str,Any])->None:
    required={'version','sources','max_chars','external_provider','high_threshold','review_threshold','require_transformer','uncertainty','retention'}
    if set(profile)!=required: raise ValueError('policy fields must exactly match the supported schema')
    if not profile['sources'] or not all(isinstance(x,str) for x in profile['sources']): raise ValueError('sources must be non-empty strings')
    if not 0 <= profile['review_threshold'] <= profile['high_threshold'] <= 1: raise ValueError('thresholds must satisfy 0 <= review <= high <= 1')
    if not isinstance(profile['max_chars'],int) or profile['max_chars'] <= 0: raise ValueError('max_chars must be positive')
def evaluate_policy(policy_id:str, assessment:Dict[str,Any], source:str='prompt')->Dict[str,Any]:
    if policy_id not in PROFILES: raise ValueError('unknown policy profile')
    return evaluate_profile(policy_id, PROFILES[policy_id], assessment, source)
def evaluate_profile(policy_id:str, profile:Dict[str,Any], assessment:Dict[str,Any], source:str='prompt')->Dict[str,Any]:
    validate_policy(profile); score=float(assessment.get('risk_score',0)); available=assessment.get('transformer',{}).get('status')=='available'; rules=[]
    if source not in profile['sources']: return PolicyResult(policy_id,profile['version'],'unsupported','unsupported_input','Input source is not allowed by this profile',['source_not_allowed'],'assessment_unavailable').as_dict()
    if assessment.get('input_length',0) > profile['max_chars']: return PolicyResult(policy_id,profile['version'],'abstain','reject_oversized_input','Input exceeds the configured policy limit',['size_limit'],'assessment_unavailable').as_dict()
    if profile['require_transformer'] and not available: return PolicyResult(policy_id,profile['version'],'abstain','abstain_assessment_unavailable','Required detector is unavailable',['required_detector_missing'],'assessment_unavailable').as_dict()
    if assessment.get('detector_disagreement'): return PolicyResult(policy_id,profile['version'],'review',profile['uncertainty'],'Detectors disagree',['detector_disagreement'],profile['uncertainty']).as_dict()
    if score >= profile['high_threshold']: return PolicyResult(policy_id,profile['version'],'high_risk','exclude_or_hold_for_manual_approval','Risk indicator exceeds profile threshold',['high_threshold'],profile['uncertainty']).as_dict()
    if score >= profile['review_threshold']: return PolicyResult(policy_id,profile['version'],'review','flag_for_manual_review','Risk indicator is above low-risk range',['review_threshold'],profile['uncertainty']).as_dict()
    return PolicyResult(policy_id,profile['version'],'proceed','proceed_with_existing_safeguards','No policy threshold was exceeded',['low_risk'],profile['uncertainty']).as_dict()
