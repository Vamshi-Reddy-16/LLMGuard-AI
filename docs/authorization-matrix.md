# Authorization matrix

LLMGuard has two explicit local operating modes:

| Surface | Default development mode | Authenticated mode (`LLMGUARD_REQUIRE_AUTH=true`) | Tenant boundary |
|---|---|---|---|
| `/api/health` | Public liveness | Public liveness | None; no private data |
| `/api/v1/auth/*` | Registration/login and session actions | Same | User/session only |
| Organization routes | Session required | Session + organization permission | Organization membership |
| Organization project routes | Session + role permission | Session + role permission | Organization and project |
| Legacy `/api/v1/*` analysis routes | Local compatibility surface | Session or project credential required | Use project-scoped routes for tenant isolation |
| `/gateway/v1/inspect` | Local compatibility surface or project credential | Session or project credential required | Project credential is scope checked |
| Project, scan, review and monitoring routes | Local compatibility surface | Session membership and project authorization | Active organization membership |

The browser session is authenticated with a server-side, hashed session token and CSRF token. Project API credentials are separate from browser sessions and only grant their declared integration scopes. Detector output is advisory and never grants permission.

The legacy compatibility surface is intended for loopback development. Operators should set `LLMGUARD_REQUIRE_AUTH=true` and use the organization/project routes for authenticated deployments. The application does not claim public multi-tenant hardening until a deployment supplies HTTPS, a hardened session configuration and external operational controls.

Expected failures are `401` for missing/invalid authentication, `403` for an authenticated principal without the required permission or tenant membership, and `404` where resource existence should not be disclosed.
