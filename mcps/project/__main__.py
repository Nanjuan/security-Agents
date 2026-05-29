"""Run project MCP server standalone (stdio)."""
from mcps.shared.runner import run_stdio
from mcps.project.server import register

if __name__ == "__main__":
    run_stdio("project", register)
