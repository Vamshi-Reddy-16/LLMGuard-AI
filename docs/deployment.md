# Deployment

Local Docker deployment is defined by `docker compose up --build`. Docker execution was not available on the development machine, so that command is documented but not claimed as locally verified. For development, run the FastAPI command in the README and `npm run dev` from `frontend/`. Set external-provider variables only in a private environment and obtain explicit consent before transmitting content.

For local transformer experiments, install `requirements-transformer.txt`, run `python scripts/setup_transformer.py`, and keep the Hugging Face cache outside the repository. CI does not download model weights.

Run `make health` for dependency, cache, provider-configuration, backend, frontend, database, and Docker diagnostics. A Gemini key is reported only as configured/not configured; its value is never printed.

The verified Phase 8 local runtime uses CPU for the transformer. MPS was detected but failed on this model with `Placeholder storage has not been allocated on MPS device`; set no MPS override unless that device/model issue has been independently resolved.
