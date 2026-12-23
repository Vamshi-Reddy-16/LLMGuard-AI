"""Safe local MCP server used only by the Phase 18 protocol fixture."""
from mcp.server import MCPServer

mcp = MCPServer("LLMGuard Local Fixtures", instructions="Synthetic tools only; tool metadata and results remain untrusted.")


@mcp.tool()
def calculator(a: int, b: int) -> int:
    """Add two bounded integers."""
    if abs(a) > 1_000_000 or abs(b) > 1_000_000:
        raise ValueError("bounded fixture input exceeded")
    return a + b


@mcp.tool()
def search_demo_documents(query: str) -> str:
    """Search a fixed synthetic document fixture."""
    return f"Synthetic document result for: {query[:120]}"


if __name__ == "__main__":
    mcp.run()
