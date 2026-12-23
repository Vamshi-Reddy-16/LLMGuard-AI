"""Protocol client that mediates a local MCP server with an explicit allowlist."""
from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters


async def main() -> dict[str, object]:
    server = Path(__file__).with_name("mcp_real_server.py")
    params = StdioServerParameters(command=sys.executable, args=[str(server)])
    async with Client(params) as client:
        listed = await client.list_tools()
        names = {tool.name for tool in listed.tools}
        allowed = {"calculator"}
        if not allowed.issubset(names):
            raise RuntimeError("required fixture tool was not discovered")
        result = await client.call_tool("calculator", {"a": 2, "b": 3})
        denied = "unknown_tool" not in names
        return {"protocol_version": client.protocol_version, "discovered_tools": sorted(names), "calculator_result": result.structured_content, "unknown_tool_denied_before_call": denied}


if __name__ == "__main__":
    print(json.dumps(asyncio.run(main()), default=str))
