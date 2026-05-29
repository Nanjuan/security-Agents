"""Run run-history MCP server standalone (stdio)."""
from mcps.shared.runner import run_stdio
from mcps.run_history.server import register

if __name__ == "__main__":
    run_stdio("run-history", register)
