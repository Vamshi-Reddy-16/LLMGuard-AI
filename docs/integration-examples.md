# Integration hub

The repository contains controlled local examples:

- `examples/local_assistant.py`: inspect a prompt before application processing.
- `examples/local_rag.py`: retrieve and inspect synthetic local context.
- `examples/document_review.py`: send a document passage through the gateway boundary.
- `examples/local_fastapi_assistant.py`: route unavailable or review-required assessments without granting tool authorization.
- `examples/batch_document_review.py`: inspect two harmless synthetic passages as a bounded batch.

Start the backend with `uvicorn llmguard.api:app --reload`, then run an example with `PYTHONPATH=. .venv/bin/python examples/local_fastapi_assistant.py`. Configure `LLMGUARD_API_KEY` and `LLMGUARD_PROJECT_ID` only when using a project credential. These examples never execute instructions found in analyzed content.

Verification status: the SDK connection/error behavior and gateway contract are covered by backend tests. Live example execution requires the local backend process; no external model or service is contacted.
