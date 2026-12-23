# AWS cost estimates

These are planning estimates, not a quote or a Free Tier guarantee. Prices vary
by Region, account age, operating system, storage, data transfer, public IPv4,
logging and usage. Confirm every plan with the [AWS Pricing
Calculator](https://calculator.aws/) and the linked service pricing pages.

For a `us-east-1` Linux example, AWS currently lists EC2 `t3.small` at `$0.0208`
per hour, which is approximately `$15.18` for 730 hours before EBS, public IPv4,
data transfer and logs. See [EC2 T3 pricing](https://aws.amazon.com/ec2/instance-types/t3/)
and [EC2 On-Demand pricing](https://aws.amazon.com/ec2/pricing/on-demand/).

| Component | Planning treatment |
|---|---|
| EC2 demo host | Use the current regional on-demand rate; stop when idle |
| EBS gp3 | Pay for provisioned GB and I/O; choose the smallest encrypted volume |
| RDS PostgreSQL | Instance hours, storage, I/O and backups; use the [official RDS pricing page](https://aws.amazon.com/rds/postgresql/pricing/) |
| ElastiCache/Valkey | Node hours or serverless metering; consult [ElastiCache pricing](https://aws.amazon.com/elasticache/pricing/) |
| S3 | Storage, requests, retrieval and transfer; consult [S3 pricing](https://aws.amazon.com/s3/pricing/) |
| Public IPv4 | Separate hourly charge where applicable; avoid unused addresses |
| CloudWatch | Log ingestion, retention, metrics and alarms |
| ECR | Image storage and transfer |
| Secrets Manager | Secret storage and API calls |
| Data transfer | Internet egress and cross-AZ transfer can dominate small workloads |

The repository does not claim Free Tier, student-credit coverage, or a hard
spending limit. Billing alerts notify; they do not automatically stop every
resource. A portfolio demo should budget for zero when shut down and explicitly
delete or stop every resource after use.
