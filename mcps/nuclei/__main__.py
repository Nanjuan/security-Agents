"""Run nuclei MCP server standalone (stdio)."""
from mcps.shared.runner import run_stdio
from mcps.nuclei.server import register

if __name__ == "__main__":
    run_stdio("nuclei", register)
