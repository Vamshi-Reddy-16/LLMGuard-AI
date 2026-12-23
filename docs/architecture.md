# Architecture

The offline core normalizes text, applies explainable rules, and optionally scores a local TF-IDF model. The FastAPI layer treats prompts and retrieved documents as data, writes scan results to SQLite, and exposes JSON endpoints. The React client calls the API and never receives provider credentials.

```text
React/Vite UI -> FastAPI/Pydantic -> ensemble -> rules + classical model
                                      |-> SQLite scan history
untrusted TXT/PDF --------------------+
```
