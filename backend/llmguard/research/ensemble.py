from __future__ import annotations
def weighted_score(scores,weights=None):
    if not scores:return 0.0
    weights=weights or {key:1 for key in scores};total=sum(weights.get(k,0) for k in scores);return sum(float(v)*weights.get(k,0) for k,v in scores.items())/max(total,1)
def selective(score,low=.35,high=.65):
    if score<low:return {'class':'low','abstain':False}
    if score>high:return {'class':'elevated','abstain':False}
    return {'class':'uncertain','abstain':True,'manual_review':True}
