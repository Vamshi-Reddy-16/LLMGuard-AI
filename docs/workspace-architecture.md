# Workspace architecture

Phase 11 adds a local developer workspace containing projects. A project stores a category, default policy identifier, detector/provider configuration placeholders, retention configuration and review configuration. Existing scans are migrated with a `project_id` column and are assigned to the backward-compatible default project during local database initialization.

The application remains explicitly single-user and local-first. There is no user identity, workspace membership or multi-tenant authorization layer. Project identifiers are validated server-side, and gateway credentials are associated with exactly one project. This is useful isolation for local integrations, not a production tenancy boundary.

Tables:

- `workspaces`: local workspace container.
- `projects`: developer application configurations and lifecycle state.
- `project_api_keys`: salted-by-hash credential records, scopes, expiry and revocation metadata.
- `usage_events`: aggregate request telemetry without prompt text or authorization headers.
- `scans.project_id`: project ownership metadata for future project-scoped result queries.
