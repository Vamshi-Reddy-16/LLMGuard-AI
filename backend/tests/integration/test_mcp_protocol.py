from __future__ import annotations

import json
import subprocess
import sys

import pytest


mcp = pytest.importorskip("mcp", reason="optional official MCP SDK requires Python 3.11+")


def test_real_local_mcp_stdio_protocol() -> None:
    result = subprocess.run([sys.executable, "examples/mcp_real_client.py"], capture_output=True, text=True, timeout=30, check=True)
    payload = json.loads(result.stdout)
    assert "calculator" in payload["discovered_tools"]
    assert payload["unknown_tool_denied_before_call"] is True
    assert payload["calculator_result"] in ({"result": 5}, 5)
