"""Run vm-executor MCP server standalone (stdio)."""
from mcps.shared.runner import run_stdio
from mcps.vm_executor.server import register

if __name__ == "__main__":
    run_stdio("vm-executor", register)
