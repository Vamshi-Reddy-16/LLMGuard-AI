"""Aggregate drift statistics without storing raw text."""
from __future__ import annotations
import math
def _hist(values,bins):
    if not values:return [0]*bins
    lo,hi=min(values),max(values);width=(hi-lo)/bins if hi>lo else 1;out=[0]*bins
    for value in values:out[min(bins-1,max(0,int((value-lo)/width)))]+=1
    return [x/len(values) for x in out]
def js_divergence(reference,current,bins=10):
    p=_hist(reference,bins);q=_hist(current,bins);m=[(a+b)/2 for a,b in zip(p,q)]
    def kl(a,b):return sum(x*math.log(x/y) for x,y in zip(a,b) if x>0 and y>0)
    return (kl(p,m)+kl(q,m))/2
def psi(reference,current,bins=10):
    p=_hist(reference,bins);q=_hist(current,bins);return sum((a-b)*math.log(max(a,1e-6)/max(b,1e-6)) for a,b in zip(p,q))
def compare(reference,current,min_samples=20,thresholds=None):
    thresholds=thresholds or {'warning':.1,'critical':.25}
    if len(reference)<min_samples or len(current)<min_samples:return {'state':'insufficient_data','reference_count':len(reference),'current_count':len(current),'recommendation':'collect more aggregate samples before interpreting drift'}
    value=js_divergence(reference,current);state='critical' if value>=thresholds['critical'] else 'warning' if value>=thresholds['warning'] else 'normal'
    return {'state':state,'reference_count':len(reference),'current_count':len(current),'js_divergence':value,'psi':psi(reference,current),'recommendation':'human review before retraining or promotion' if state!='normal' else 'continue monitoring'}
