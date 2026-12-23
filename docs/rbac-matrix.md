# RBAC matrix

Permissions are deny-by-default and evaluated server-side from active organization membership. Detector output never affects permissions.

| Capability | Owner | Admin | Developer | Analyst | Viewer |
|---|---:|---:|---:|---:|---:|
| Organization administration | yes | limited | no | no | no |
| Membership and invitations | yes | yes | no | no | no |
| Project creation/configuration | yes | yes | manage assigned project | no | no |
| Credential management | yes | yes | no | no | no |
| Policy edit/publish | yes | yes | no | no | no |
| Run scans | yes | yes | yes | no | no |
| Read scans/analytics | yes | yes | yes | yes | yes |
| Review decisions | yes | yes | no | yes | no |
| Export | yes | yes | no | yes | no |

The current implementation has the centralized role/permission map and protected organization membership endpoints. Full resource ownership enforcement is being extended incrementally; keep `LLMGUARD_REQUIRE_AUTH=true` and the service on loopback until all legacy routes are migrated to authenticated dependencies.
