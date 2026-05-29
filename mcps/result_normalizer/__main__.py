"""Run result-normalizer MCP server standalone (stdio)."""
from mcps.shared.runner import run_stdio
from mcps.result_normalizer.server import register

if __name__ == "__main__":
    run_stdio("result-normalizer", register)
