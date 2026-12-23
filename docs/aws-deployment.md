# AWS deployment plan

No AWS resources have been provisioned. This is a reviewed deployment path only.

## Lowest-cost demonstration

Run the existing Compose topology on one private EC2 host, expose only an HTTPS
reverse proxy through a tightly scoped security group, keep PostgreSQL and Redis
on the private network, use encrypted EBS, and ship sanitized logs to
CloudWatch. Stop the host when not demonstrating it. This keeps the architecture
small but leaves availability, patching, backups and host operations with the
operator.

## Managed alternative

Use ECR/ECS for images, RDS PostgreSQL for durable state, ElastiCache/Valkey for
coordination, S3 for explicitly approved artifacts, Secrets Manager for runtime
secrets, and CloudWatch for logs/alarms. This improves operations but introduces
separate recurring service costs and should not be enabled without a budget and
an approved IAM design.

## Authorized startup sequence

1. Confirm account, region, budget alert and deletion owner.
2. Review `terraform plan` with an isolated state backend.
3. Apply only after explicit approval; this repository never runs apply.
4. Inject secrets through the selected runtime secret manager.
5. Run migrations against a backup copy, then health/readiness checks.
6. Verify authentication enforcement, HTTPS cookies, backups and alarms.
7. Record resource IDs and a cleanup owner outside the repository.
