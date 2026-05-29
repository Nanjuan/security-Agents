"""Run orchestrator MCP server standalone (stdio)."""
from mcps.shared.runner import run_stdio
from mcps.orchestrator.server import register

if __name__ == "__main__":
    run_stdio("orchestrator", register)
