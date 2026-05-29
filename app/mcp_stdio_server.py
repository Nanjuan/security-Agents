"""MCP stdio transport — unified server exposing all services."""

from __future__ import annotations

import os

from mcp.server.fastmcp import FastMCP

from mcps.registry import register_all_tools

mcp = FastMCP("agentic-recon")
register_all_tools(mcp)


def main() -> None:
    os.environ.setdefault("MCP_TRANSPORT", "stdio")
    os.environ.setdefault("DOCKER_RUNNER_SIMULATE", "true")
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
