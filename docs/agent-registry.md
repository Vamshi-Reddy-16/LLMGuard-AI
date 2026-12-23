# Agent registry

Agents are tenant-scoped application identities. Their status, project,
policy profile and trust classification are metadata; none of those fields
grant permission. Agent credentials are SHA-256 hashes of one-time secrets,
bound to one organization/project/agent and limited to explicit scopes.

The registry currently exposes `POST/GET /api/v1/agents`,
`GET/PATCH /api/v1/agents/{agent_id}`, `POST /disable`, and one-time credential
creation at `/credentials`. Human organization permissions are checked for
administration, while an agent bearer credential can only authenticate itself
for the later tool gateway.
