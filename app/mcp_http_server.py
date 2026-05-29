"""MCP HTTP (streamable-http) transport — unified server."""

from __future__ import annotations

import os

from mcp.server.fastmcp import FastMCP

from mcps.registry import register_all_tools

mcp = FastMCP(
    "agentic-recon-http",
    host=os.environ.get("MCP_HTTP_HOST", "0.0.0.0"),
    port=int(os.environ.get("MCP_HTTP_PORT", "8080")),
)
register_all_tools(mcp)


def main() -> None:
    os.environ.setdefault("MCP_TRANSPORT", "streamable-http")
    os.environ.setdefault("DOCKER_RUNNER_SIMULATE", "true")
    mcp.run(transport="streamable-http")


if __name__ == "__main__":
    main()
