# Security model

LLMGuard is an advisory detector. Retrieved text is untrusted and must remain in a data-only boundary; findings do not authorize tool calls, secrets access, or model instruction changes. Raw uploaded document bytes are not retained by the API, but scan results may contain evidence text and local SQLite access must be protected. Rate limiting, authentication, authorization, sandboxing, and production monitoring remain deployment responsibilities.

Gemini assessment is opt-in per request, backend-only, length-limited, and advisory. The default path does not transmit content externally; provider status is visible and unavailable states are preserved.
