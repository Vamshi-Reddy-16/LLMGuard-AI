# Tenant isolation

Authenticated organization routes validate the current session, active membership, required permission and the organization id stored on the project. Organization-owned scan queries filter by `project_id` in SQL; they do not retrieve all scans for frontend filtering. Project-owned credential administration uses the project's organization membership and `credential:manage` permission. Cross-organization synthetic tests cover project creation, scan access and credential administration.

Legacy local routes and the backward-compatible default project may have nullable organization ownership. Set `LLMGUARD_REQUIRE_AUTH=true` and migrate all application traffic to organization-scoped routes before exposing the service beyond loopback. Nullable legacy records are not automatically exposed to newly registered users.
