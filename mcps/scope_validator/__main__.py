"""Run scope-validator MCP server standalone (stdio)."""
from mcps.shared.runner import run_stdio
from mcps.scope_validator.server import register

if __name__ == "__main__":
    run_stdio("scope-validator", register)
