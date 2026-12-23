# Deployment

Local Docker deployment is defined by `docker compose up --build`. Docker execution was not available on the development machine, so that command is documented but not claimed as locally verified. For development, run the FastAPI command in the README and `npm run dev` from `frontend/`. Set external-provider variables only in a private environment and obtain explicit consent before transmitting content.

For local transformer experiments, install `requirements-transformer.txt`, run `python scripts/setup_transformer.py`, and keep the Hugging Face cache outside the repository. CI does not download model weights.

Run `make health` for dependency, cache, provider-configuration, backend, frontend, database, and Docker diagnostics. A Gemini key is reported only as configured/not configured; its value is never printed.

The verified Phase 8 local runtime uses CPU for the transformer. MPS was detected but failed on this model with `Placeholder storage has not been allocated on MPS device`; set no MPS override unless that device/model issue has been independently resolved.

For authenticated local development, install `argon2-cffi`, start the backend, and set `LLMGUARD_REQUIRE_AUTH=true`. Set `LLMGUARD_COOKIE_SECURE=true` only when HTTPS is actually terminated. The service remains local by default; public deployment requires an identity provider, HTTPS, rate limiting, secure secret management and a reviewed migration/backup strategy.
## Runtime diagnostics

Use `make health` for dependency, cache, provider and local service diagnostics. Use `make performance` to record cold and warm offline detector timing in `evaluation/phase6_latency.json`. The transformer is lazy-loaded, reused after initialization, and does not download weights when the API receives its first request. Run `scripts/setup_transformer.py` explicitly when model acquisition is authorized.

The validated local CPU measurement on the release workstation was cold initialization `1899.4 ms`, warm mean `29.5 ms`, median `29.4 ms`, p95 `30.9 ms` over 20 prompts. Hardware, Python, model cache and workload differences will change these values.
