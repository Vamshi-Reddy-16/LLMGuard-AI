# Multi-agent security demonstration

`SecureWorkflow` is a deterministic local demonstration with coordinator,
retrieval, research, privacy-review and response-generation stages. Every
message carries task/correlation identity and a security decision. It enforces
bounded steps/messages and routes suspicious context or DLP matches to review.

It is not a general-purpose agent framework and does not call external LLMs or
execute tools. The scenarios are controlled fixtures illustrating how identity,
context provenance, privacy findings and policy decisions can be traced.
