# Infrastructure as code

`infra/terraform/environments/demo` is a small AWS demonstration topology built
from reusable networking, security and compute modules. It uses encrypted EBS,
private subnet placement and an empty public ingress list by default. The
compute resource is disabled unless explicitly enabled with a valid AMI ID.

The repository validates formatting and configuration in CI. No Terraform
credentials are needed for `init -backend=false` and `validate`; no apply or
destroy operation is automated. Live plans require explicit user authorization
and a separately reviewed AWS identity.
