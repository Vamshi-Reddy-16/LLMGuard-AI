# Authentication and sessions

LLMGuard uses Argon2id through `argon2-cffi` for password hashing. Passwords are validated at 12–256 characters, never returned or logged, and are rehashed when Argon2 parameters require it. Login errors are intentionally generic.

Successful login creates a random server-side session identifier. SQLite stores only its SHA-256 hash, expiry and revocation state. The raw identifier is delivered in an HttpOnly, SameSite=Lax cookie; it is not stored in browser localStorage. Cookie-backed POST/PATCH/DELETE requests require the one-time-in-memory `X-CSRF-Token` returned by login. Secure cookies can be enabled with `LLMGUARD_COOKIE_SECURE=true` behind HTTPS.

The authentication endpoints are `/api/v1/auth/register`, `/login`, `/logout`, `/me` and `/password`. The application remains local by default; set `LLMGUARD_REQUIRE_AUTH=true` for deployments that should reject legacy unauthenticated application routes after integrating the authenticated frontend.
