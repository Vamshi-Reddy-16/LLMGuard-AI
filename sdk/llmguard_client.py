"""Small typed client for a local LLMGuard gateway."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Dict, List, Optional
import os
import httpx

@dataclass
class LLMGuardClient:
    base_url: str='http://127.0.0.1:8000'
    timeout: float=10.0
    retries: int=1
    api_key: Optional[str]=None
    project_id: Optional[str]=None
    def __post_init__(self):
        self.api_key = self.api_key or os.getenv('LLMGUARD_API_KEY')
        self.project_id = self.project_id or os.getenv('LLMGUARD_PROJECT_ID')
        self.retries = max(0, min(int(self.retries), 3))
    def _headers(self)->Dict[str,str]:
        headers={}
        if self.api_key: headers['Authorization']='Bearer '+self.api_key
        if self.project_id: headers['X-LLMGuard-Project']=self.project_id
        return headers
    def _post(self,path: str,payload: Dict[str,Any])->Dict[str,Any]:
        try:
            response=httpx.post(self.base_url+path,json=payload,headers=self._headers(),timeout=self.timeout); response.raise_for_status(); return response.json()
        except httpx.HTTPError as exc: return {'status':'unavailable','error':type(exc).__name__}
    def analyze_prompt(self,text: str)->Dict[str,Any]: return self._post('/gateway/v1/inspect',{'prompt':text})
    def analyze_context(self,text: str)->Dict[str,Any]: return self._post('/gateway/v1/inspect',{'retrieved_context':text})
    def analyze_document(self,text: str)->Dict[str,Any]: return self.analyze_context(text)
    def analyze_batch(self,texts: List[str])->Dict[str,Any]: return self._post('/gateway/v1/inspect',{'batch':texts})
    def analyze_rag_context(self,query: str,context: str,top_k: int=3)->Dict[str,Any]: return self._post('/api/v1/analyze/rag-context',{'query':query,'retrieved_context':context})
    def evaluate_policy(self,policy_id: str,assessment: Dict[str,Any],source: str='prompt')->Dict[str,Any]: return self._post('/api/v1/policies/'+policy_id+'/evaluate',{**assessment,'source':source})
    def get_review(self,review_id: str)->Dict[str,Any]:
        try:
            response=httpx.get(self.base_url+'/api/v1/reviews/'+review_id,headers=self._headers(),timeout=self.timeout); response.raise_for_status(); return response.json()
        except httpx.HTTPError as exc: return {'status':'unavailable','error':type(exc).__name__}
    def health(self)->Dict[str,Any]:
        try:
            response=httpx.get(self.base_url+'/api/health',headers=self._headers(),timeout=self.timeout); response.raise_for_status(); return response.json()
        except httpx.HTTPError as exc: return {'status':'unavailable','error':type(exc).__name__}
    def get_model_status(self)->Dict[str,Any]:
        try:
            response=httpx.get(self.base_url+'/api/v1/models',headers=self._headers(),timeout=self.timeout); response.raise_for_status(); return response.json()
        except httpx.HTTPError as exc: return {'status':'unavailable','error':type(exc).__name__}
    def __enter__(self): return self
    def __exit__(self,*exc): return False
