# Agentic threat model

In scope are malicious or misleading prompts, retrieved instructions, agent
messages, tool descriptions, malformed tool arguments, unauthorized agent
credentials, sensitive-data disclosure and replayed approvals. The security
boundary is the FastAPI gateway plus server-side tenant/RBAC checks, the
deterministic tool firewall, DLP/context inspection and approval store.

Out of scope are guaranteed detection, live third-party MCP servers, arbitrary
plugin execution, public deployment hardening, compromised hosts and attacks
against external services. The transformer and prompt detector supply advisory
evidence only. Application authorization, tool isolation and network policy
must remain independent controls.
