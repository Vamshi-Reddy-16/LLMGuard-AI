# MCP security gateway

The current implementation is an explicitly labeled MCP-compatible local
simulation. It maintains registered server metadata, hashes discovered
capabilities/tool descriptions, checks approved tool names and delegates final
authorization to the deterministic tool firewall. It does not claim full MCP
protocol compliance, does not discover arbitrary remote servers and does not
execute newly discovered tools automatically.

Run the safe fixture:

```bash
PYTHONPATH=examples .venv/bin/python examples/mcp_demo_client.py
```

Only synthetic calculator/search/ticket fixtures are supported. External
inventory, weather, messaging and customer systems are out of scope.
