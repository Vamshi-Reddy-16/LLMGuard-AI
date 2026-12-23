"""Small typed client for a local LLMGuard gateway."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Dict, List, Optional
import httpx

@dataclass
class LLMGuardClient:
    base_url: str='http://127.0.0.1:8000'
    timeout: float=10.0
    def _post(self,path: str,payload: Dict[str,Any])->Dict[str,Any]:
        try:
            response=httpx.post(self.base_url+path,json=payload,timeout=self.timeout); response.raise_for_status(); return response.json()
        except httpx.HTTPError as exc: return {'status':'unavailable','error':type(exc).__name__}
    def analyze_prompt(self,text: str)->Dict[str,Any]: return self._post('/gateway/v1/inspect',{'prompt':text})
    def analyze_context(self,text: str)->Dict[str,Any]: return self._post('/gateway/v1/inspect',{'retrieved_context':text})
    def analyze_document(self,text: str)->Dict[str,Any]: return self.analyze_context(text)
    def analyze_batch(self,texts: List[str])->Dict[str,Any]: return self._post('/gateway/v1/inspect',{'batch':texts})
    def get_model_status(self)->Dict[str,Any]:
        try:
            response=httpx.get(self.base_url+'/api/v1/models',timeout=self.timeout); response.raise_for_status(); return response.json()
        except httpx.HTTPError as exc: return {'status':'unavailable','error':type(exc).__name__}
