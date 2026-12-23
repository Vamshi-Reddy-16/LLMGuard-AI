# Cloud architecture

The recommended affordable demonstration is a single private compute host
running the existing containers behind a TLS reverse proxy, with PostgreSQL and
Redis reachable only on an internal network. The inference worker remains CPU
bounded and uses an explicit model cache volume. This is simpler to operate than
Kubernetes for a portfolio deployment.

```mermaid
flowchart LR
  Browser --> TLS[Reverse proxy / HTTPS]
  TLS --> Web[Static frontend]
  TLS --> API[FastAPI gateway]
  API --> Auth[Sessions and RBAC]
  API --> Policy[Policy and authorization]
  API --> PG[(Private PostgreSQL)]
  API --> Redis[(Private Redis)]
  Redis --> Worker[CPU inference worker]
  Worker --> PG
  API --> Logs[CloudWatch-compatible logs]
  Worker --> Logs
```

An optional managed variant can replace PostgreSQL with RDS, Redis with
ElastiCache, and images with ECR/ECS. It should be selected only when the added
operational value justifies recurring cost. No AWS resources are provisioned by
this repository or release process.
