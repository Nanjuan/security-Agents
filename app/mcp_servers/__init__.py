"""Backward-compatible MCP server shims — implementations in mcps/."""


def register_all_tools(mcp):
    """Lazy import to avoid circular dependency with mcps.orchestrator."""
    from mcps.registry import register_all_tools as _register

    return _register(mcp)
