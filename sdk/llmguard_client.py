"""Small typed client for a local LLMGuard gateway."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, TypedDict
import os
import time
import uuid
import httpx

class SDKError(RuntimeError):
    """Structured SDK failure without request credentials or raw response content."""

    def __init__(self, message: str, status_code: int | None = None, request_id: str | None = None):
        super().__init__(message)
        self.status_code, self.request_id = status_code, request_id

class JobResult(TypedDict, total=False):
    job_id: str
    status: str
    result: Dict[str, Any]
    progress: int

@dataclass
class LLMGuardClient:
    base_url: str='http://127.0.0.1:8000'
    timeout: float=10.0
    retries: int=1
    api_key: Optional[str]=field(default=None, repr=False)
    project_id: Optional[str]=None
    def __post_init__(self):
        self.base_url = os.getenv('LLMGUARD_BASE_URL', self.base_url)
        self.api_key = self.api_key or os.getenv('LLMGUARD_API_KEY')
        self.project_id = self.project_id or os.getenv('LLMGUARD_PROJECT_ID')
        self.retries = max(0, min(int(self.retries), 3))
        self._http = httpx.Client(base_url=self.base_url.rstrip('/'), timeout=self.timeout)
    def _headers(self)->Dict[str,str]:
        headers={'X-Request-ID': str(uuid.uuid4())}
        if self.api_key: headers['Authorization']='Bearer '+self.api_key
        if self.project_id: headers['X-LLMGuard-Project']=self.project_id
        return headers
    def _request(self, method: str, path: str, payload: Dict[str,Any] | None = None, *, retryable: bool = False)->Dict[str,Any]:
        attempts = self.retries + 1 if retryable else 1
        try:
            for attempt in range(attempts):
                try:
                    response=self._http.request(method, path, json=payload, headers=self._headers())
                    response.raise_for_status()
                    return response.json()
                except httpx.HTTPStatusError as exc:
                    rid=exc.response.headers.get('X-Request-ID')
                    if attempt + 1 == attempts:
                        return {'status':'error','error':'http_error','status_code':exc.response.status_code,'request_id':rid}
                except httpx.RequestError as exc:
                    if attempt + 1 == attempts:
                        return {'status':'unavailable','error':type(exc).__name__}
            return {'status':'unavailable','error':'request_failed'}
        except Exception as exc:
            return {'status':'unavailable','error':type(exc).__name__}
    def _post(self,path: str,payload: Dict[str,Any])->Dict[str,Any]: return self._request('POST',path,payload)
    def _get(self,path: str)->Dict[str,Any]: return self._request('GET',path,retryable=True)
    def analyze_prompt(self,text: str)->Dict[str,Any]: return self._post('/gateway/v1/inspect',{'prompt':text})
    def analyze_context(self,text: str)->Dict[str,Any]: return self._post('/gateway/v1/inspect',{'retrieved_context':text})
    def analyze_document(self,text: str)->Dict[str,Any]: return self.analyze_context(text)
    def analyze_batch(self,texts: List[str])->Dict[str,Any]: return self._post('/gateway/v1/inspect',{'batch':texts})
    def analyze_rag_context(self,query: str,context: str,top_k: int=3)->Dict[str,Any]: return self._post('/api/v1/analyze/rag-context',{'query':query,'retrieved_context':context})
    def evaluate_policy(self,policy_id: str,assessment: Dict[str,Any],source: str='prompt')->Dict[str,Any]: return self._post('/api/v1/policies/'+policy_id+'/evaluate',{**assessment,'source':source})
    def get_review(self,review_id: str)->Dict[str,Any]:
        return self._get('/api/v1/reviews/'+review_id)
    def health(self)->Dict[str,Any]:
        return self._get('/api/health')
    def get_model_status(self)->Dict[str,Any]:
        return self._get('/api/v1/models')
    def submit_job(self, job_type: str, text: str, idempotency_key: str | None = None) -> JobResult:
        payload: Dict[str, Any] = {'job_type': job_type, 'text': text}
        if idempotency_key: payload['idempotency_key'] = idempotency_key
        return self._post('/api/v1/jobs', payload)  # type: ignore[return-value]
    def get_job(self, job_id: str) -> JobResult:
        return self._get('/api/v1/jobs/'+job_id)  # type: ignore[return-value]
    def wait_for_job(self, job_id: str, timeout: float = 30.0, poll_interval: float = .25) -> JobResult:
        deadline = time.monotonic() + max(.1, timeout)
        while time.monotonic() < deadline:
            item = self.get_job(job_id)
            if item.get('status') in {'completed','failed','cancelled'}: return item
            time.sleep(max(.05, poll_interval))
        return {'status':'timeout','job_id':job_id}
    def register_agent(self, name: str, category: str = 'general_assistant', description: str = '') -> Dict[str,Any]:
        return self._post('/api/v1/agents', {'name':name,'category':category,'description':description})
    def authorize_tool(self, agent_id: str, tool_id: str, arguments: Dict[str,Any]) -> Dict[str,Any]:
        return self._post('/api/v1/tools/authorize', {'agent_id':agent_id,'tool_id':tool_id,'arguments':arguments})
    def list_approvals(self) -> Dict[str,Any]: return self._get('/api/v1/approvals')
    def inspect_privacy(self, text: str) -> Dict[str,Any]: return self._post('/api/v1/privacy/inspect', {'text':text})
    def __enter__(self): return self
    def __exit__(self,*exc): self.close(); return False
    def close(self) -> None: self._http.close()
