# Phase 13A architecture audit

Audited the FastAPI routes, session middleware, project credentials, organization membership checks, scan persistence, review access and monitoring/playground routes.

## Findings and remediations

- Session cookies are resolved server-side and state-changing browser requests require the stored CSRF token.
- Project-scoped organization routes already use centralized membership permissions.
- Legacy project, scan, review, monitoring and playground reads now apply project membership filters when a session identity is present.
- Project credential management now checks the authenticated project organization before listing, creating or revoking keys.
- Authenticated scan and review access is filtered by active memberships rather than a frontend-supplied project header.
- `LLMGUARD_REQUIRE_AUTH=true` blocks the legacy application API unless a valid session or project credential is present.

## Known boundary

The default compatibility mode remains intentionally available for local offline tests and existing SDK examples. It is not an internet-facing security boundary. A deployment that enables authenticated access must also use the organization-scoped APIs, restrict CORS, place the service behind HTTPS and review retention and operational controls. Public benchmark/model metadata is not private tenant data; scans, reviews, credentials and project monitoring are tenant-scoped.

## Review method

The route inventory was checked against `backend/llmguard/api.py`, `auth.py`, `workspaces.py`, and the existing authorization and tenant-isolation regression tests. Future routes must use `require_identity`, `require_org_permission`, or `authorize_project_request` rather than trusting request fields.
