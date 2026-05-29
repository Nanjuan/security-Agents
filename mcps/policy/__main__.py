"""Run policy MCP server standalone (stdio)."""
from mcps.shared.runner import run_stdio
from mcps.policy.server import register

if __name__ == "__main__":
    run_stdio("policy", register)
