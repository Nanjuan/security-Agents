"""Run tool-registry MCP server standalone (stdio)."""
from mcps.shared.runner import run_stdio
from mcps.tool_registry.server import register

if __name__ == "__main__":
    run_stdio("tool-registry", register)
