# MCP integration

Phase 18 adds an optional real local MCP protocol fixture using the official
Python SDK. The server runs over stdio, exposes only synthetic `calculator` and
`search_demo_documents` tools, and the client performs initialization,
capability/tool discovery and a typed tool call. The test rejects an unknown
tool before invocation.

The application’s deterministic firewall remains the authorization boundary;
MCP metadata is untrusted and discovery never grants permission. Human approval,
DLP inspection and audit integration are still application-level steps that must
wrap an allowed call before side effects. This fixture performs no external I/O
and is not a claim of complete MCP feature or security compliance.

The official SDK currently documents Python 3.11+ and stdio/Streamable HTTP
transports. The repository’s Python 3.9 offline environment skips this optional
test; CI executes it on Python 3.12. See the [official MCP Python SDK](https://py.sdk.modelcontextprotocol.io/).
