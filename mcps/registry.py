"""Register all MCP services on a single FastMCP instance."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

import mcps.approval.server as approval
import mcps.config.server as config
import mcps.httpx.server as httpx
import mcps.nikto.server as nikto
import mcps.nmap.server as nmap
import mcps.nuclei.server as nuclei
import mcps.orchestrator.server as orchestrator
import mcps.policy.server as policy
import mcps.project.server as project
import mcps.recon.server as recon
import mcps.result_normalizer.server as result_normalizer
import mcps.run_history.server as run_history
import mcps.scope_validator.server as scope_validator
import mcps.secrets.server as secrets
import mcps.testssl.server as testssl
import mcps.tool_registry.server as tool_registry
import mcps.vm_executor.server as vm_executor


def register_all_tools(mcp: FastMCP) -> None:
    config.register(mcp)
    secrets.register(mcp)
    scope_validator.register(mcp)
    policy.register(mcp)
    approval.register(mcp)
    tool_registry.register(mcp)
    run_history.register(mcp)
    result_normalizer.register(mcp)
    project.register(mcp)
    orchestrator.register(mcp)
    vm_executor.register(mcp)
    recon.register(mcp)
    nmap.register(mcp)
    testssl.register(mcp)
    nikto.register(mcp)
    httpx.register(mcp)
    nuclei.register(mcp)
