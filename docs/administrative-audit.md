# Administrative audit

Administrative events are append-only through the application API and contain event id, UTC timestamp, actor, organization, project when applicable, action, target, outcome and request correlation id. Passwords, session tokens, credentials and raw analyzed content are excluded. Organization owners/admins can read their organization event stream through `/api/v1/organizations/{organization_id}/audit-events`.

The SQLite event store is not cryptographically tamper-proof. Production deployments need protected database access, backup controls, retention policy and an external immutable audit sink if regulatory integrity is required.
