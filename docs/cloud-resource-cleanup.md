# Cloud resource cleanup checklist

Before provisioning, assign an owner and record the region/account in a private
operations system. After a demonstration:

- stop or terminate compute;
- remove load balancers, public IPv4 addresses and unused elastic IPs;
- snapshot or export only approved data, then delete temporary databases;
- delete Redis/cache clusters and subnet groups created for the demo;
- remove ECR images and lifecycle leftovers;
- review S3 objects, versions and incomplete multipart uploads;
- remove CloudWatch log groups or set a short retention period;
- delete temporary Secrets Manager secrets after rotation/revocation;
- run a billing and resource inventory query;
- verify that no security group exposes PostgreSQL, Redis or management ports.

Never run `terraform destroy` against an existing user environment without an
explicit, reviewed authorization and a verified backup.
