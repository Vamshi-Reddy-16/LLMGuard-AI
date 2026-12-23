# Secure RAG demonstration

`POST /api/v1/rag/demo` runs query → local TF-IDF retrieval → LLMGuard inspection → deterministic policy evaluation → reviewed context selection. The corpus is synthetic technical documentation with one harmless controlled injection fixture. Suspicious passages are excluded from the reviewed context; no passage instructions are executed. Relevance is not security, and reviewed context is not guaranteed safe.
