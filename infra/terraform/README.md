# Terraform infrastructure

This is a no-apply demonstration configuration for AWS. It defines a VPC with
private application placement, an internal-only security group by default, and
an optional encrypted EC2 instance. Compute is disabled by default and no AWS
account IDs, credentials or backend state are stored in Git.

```bash
cd infra/terraform/environments/demo
terraform fmt -check -recursive ../.. 
terraform init -backend=false
terraform validate
terraform plan -var='enable_compute=false'
```

`terraform apply` is intentionally not run by the project workflow. Before any
authorized apply, configure an isolated state backend, review the plan and IAM
permissions, add HTTPS termination, secret injection, backups, cost alerts and
resource deletion procedures. The default ingress list is empty; database,
Redis and MLflow services are not public resources in this module.
