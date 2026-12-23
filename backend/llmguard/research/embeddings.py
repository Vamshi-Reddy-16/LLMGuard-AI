from __future__ import annotations
import importlib.util,os
class EmbeddingProvider:
    def __init__(self,model_id=None):self.model_id=model_id or 'sentence-transformers/all-MiniLM-L6-v2';self.model=None
    def status(self):
        available=bool(importlib.util.find_spec('sentence_transformers'))
        return {'available':available,'model_id':self.model_id,'device':'cpu','reason':'dependency unavailable or weights not explicitly acquired' if not available else 'dependency available; explicit research setup required'}
    def encode(self,texts):
        if not self.status()['available']:raise RuntimeError(self.status()['reason'])
        from sentence_transformers import SentenceTransformer
        if self.model is None:self.model=SentenceTransformer(self.model_id,device='cpu')
        return self.model.encode(texts,normalize_embeddings=True,show_progress_bar=False)
