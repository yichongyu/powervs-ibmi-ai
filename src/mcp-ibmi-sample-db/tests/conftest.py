"""
pytest configuration for src/mcp-ibmi-sample-db/tests/.

1. Adds the parent directory to sys.path so `import server` resolves.
2. Stubs fastmcp and mapepire_python BEFORE any test file imports server,
   so that @mcp.tool() is a transparent no-op decorator and the tool
   functions remain plain callables throughout the test session.
   The integration tests rely on execute_query being real, not the MCP wrapper.
"""

import sys
from pathlib import Path
from unittest.mock import MagicMock

# 1 — make `import server` work from any working directory
sys.path.insert(0, str(Path(__file__).parent.parent))

# 2 — stub dependencies before server is imported by any test module


def _noop_decorator(*args, **kwargs):
    """Transparent decorator so @mcp.tool() leaves the function unchanged."""
    if len(args) == 1 and callable(args[0]) and not kwargs:
        return args[0]       # @mcp.tool  (no parentheses)
    def _wrap(fn):           # @mcp.tool() (with parentheses)
        return fn
    return _wrap


_mcp_instance = MagicMock()
_mcp_instance.tool = _noop_decorator

sys.modules["fastmcp"] = MagicMock(FastMCP=MagicMock(return_value=_mcp_instance))
sys.modules["mapepire_python"] = MagicMock()
sys.modules["mapepire_python.client"] = MagicMock()
sys.modules["mapepire_python.client.sql_job"] = MagicMock()
