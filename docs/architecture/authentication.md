# Authentication and organization isolation

```mermaid
flowchart TD
  REG[Registration/login] --> SES[Hashed server session]
  SES --> MEM[Active organization membership]
  MEM --> RBAC[Deny-by-default permission check]
  RBAC --> RES[Organization and project resource]
  KEY[Scoped project/agent credential] --> RES
```

Browser sessions and project credentials are separate authentication modes.
Frontend visibility is not an authorization boundary.
