"""Run nmap MCP server standalone (stdio)."""
from mcps.shared.runner import run_stdio
from mcps.nmap.server import register

if __name__ == "__main__":
    run_stdio("nmap", register)
