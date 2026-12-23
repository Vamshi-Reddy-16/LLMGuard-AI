from __future__ import annotations
def expected_calibration_error(probabilities,labels,bins=10):
    if not probabilities:return 0.0
    total=len(probabilities);error=0.0
    for bucket in range(bins):
        items=[i for i,p in enumerate(probabilities) if bucket/bins<=p<(bucket+1)/bins or bucket==bins-1 and p==1]
        if items:
            confidence=sum(probabilities[i] for i in items)/len(items);accuracy=sum(int((probabilities[i]>=.5)==bool(labels[i])) for i in items)/len(items);error+=len(items)/total*abs(confidence-accuracy)
    return error
