"""Nikto MCP — web vulnerability scanning via Docker."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

import mcps.result_normalizer.server as result_normalizer_mcp
import mcps.shared.tool_helpers as tool_helpers
from mcps.shared.docker_runner import build_command_from_template
import mcps.tool_registry.server as tool_registry_mcp


def safe_web_scan(target: str, project_id: str, scope: dict, auto_approve: bool = False) -> dict:
    profile_name = "nikto_safe"
    profile = tool_registry_mcp.get_command_profile(profile_name)
    command = build_command_from_template(profile["command_template"], project_id=project_id, target=target)
    gates = tool_helpers.enforce_tool_gates(
        "web_scan_agent", "nikto.scan", project_id,
        {"domains": [], "ips": [], "urls": [target]}, scope,
        profile_name, "nikto_scan", command, auto_approve=auto_approve,
    )
    if gates["status"] != "allowed":
        return gates
    result = tool_helpers.execute_profile(project_id, profile_name, target, "web_scan_agent", "nikto_mcp", "safe_web_scan")
    artifact = f"storage/artifacts/{project_id}/nikto/{target}.json"
    normalized = result_normalizer_mcp.normalize_nikto_result(project_id, target, artifact)
    return {"execution": result, "normalized": normalized}


def parse_results(project_id: str, target: str, artifact_path: str = "") -> dict:
    path = artifact_path or f"storage/artifacts/{project_id}/nikto/{target}.json"
    return result_normalizer_mcp.normalize_nikto_result(project_id, target, path)


def register(mcp: FastMCP) -> None:
    @mcp.tool(name="nikto_safe_web_scan")
    def safe_web_scan_tool(target: str, project_id: str, scope: dict) -> dict:
        return safe_web_scan(target, project_id, scope)

    @mcp.tool(name="nikto_parse_results")
    def parse_results_tool(project_id: str, target: str, artifact_path: str = "") -> dict:
        return parse_results(project_id, target, artifact_path)
