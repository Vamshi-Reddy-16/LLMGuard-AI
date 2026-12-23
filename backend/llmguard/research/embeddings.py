from __future__ import annotations
import importlib.util,os
class EmbeddingProvider:
    def __init__(self,model_id=None,revision='1110a243fdf4706b3f48f1d95db1a4f5529b4d41',allow_download=False):self.model_id=model_id or 'sentence-transformers/all-MiniLM-L6-v2';self.revision=revision;self.allow_download=allow_download;self.model=None
    def status(self):
        available=bool(importlib.util.find_spec('sentence_transformers')) and self.model is not None
        return {'available':available,'model_id':self.model_id,'revision':self.revision,'device':'cpu','reason':'model not loaded; call explicit setup' if not available else 'model loaded'}
    def encode(self,texts):
        if not importlib.util.find_spec('sentence_transformers'):raise RuntimeError('sentence-transformers dependency is unavailable')
        from sentence_transformers import SentenceTransformer
        if self.model is None:self.model=SentenceTransformer(self.model_id,revision=self.revision,device='cpu')
        return self.model.encode(texts,normalize_embeddings=True,show_progress_bar=False,batch_size=min(16,max(1,len(texts))))
