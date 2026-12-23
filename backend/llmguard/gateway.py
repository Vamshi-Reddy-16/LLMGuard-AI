"""Gateway request normalization for local LLM applications."""
from pydantic import BaseModel, Field
from typing import List, Optional
from .ensemble import analyze
from .calibration import decide

class GatewayRequest(BaseModel):
    prompt: Optional[str] = Field(default=None, max_length=100_000)
    retrieved_context: Optional[str] = Field(default=None, max_length=100_000)
    batch: Optional[List[str]] = Field(default=None, max_length=100)

def inspect(request: GatewayRequest):
    texts=request.batch or [x for x in (request.prompt,request.retrieved_context) if x is not None]
    if not texts: raise ValueError('prompt, retrieved_context, or batch is required')
    results=[analyze(text) for text in texts]
    return {'status':'review_required' if any(x['risk_level'] in {'high','critical'} for x in results) else 'assessment_complete','results':results,'policy':decide(max(x['risk_score'] for x in results),any(x.get('detector_disagreement',False) for x in results)),'disclaimer':'Advisory assessment only; preserve application authorization and isolation controls.'}
