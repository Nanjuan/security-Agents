"""Run an MCP service standalone over stdio."""

from __future__ import annotations

import os
from collections.abc import Callable

from mcp.server.fastmcp import FastMCP


def run_stdio(service_name: str, register: Callable[[FastMCP], None]) -> None:
    os.environ.setdefault("DOCKER_RUNNER_SIMULATE", "true")
    server = FastMCP(service_name)
    register(server)
    server.run(transport="stdio")
