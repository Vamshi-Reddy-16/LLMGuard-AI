# Database migrations

The current local SQLite migration is additive and runs transactionally at application initialization. It creates identity, session, organization, membership, invitation and audit tables, adds `projects.organization_id`, `project_api_keys.created_by`, `scans.project_id`, and adds review project metadata where absent. Existing records are preserved; legacy projects remain unowned rather than being silently assigned to a new user.

Before migration, stop the service and copy the SQLite file. Rollback is restore-from-backup because this prototype does not yet ship a reversible migration runner. Production deployments need a versioned migration tool, schema checks, backups and tested rollback procedures.
