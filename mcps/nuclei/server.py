"""Nuclei MCP — template-based vulnerability scanning via Docker."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

import mcps.result_normalizer.server as result_normalizer_mcp
import mcps.shared.tool_helpers as tool_helpers
from mcps.shared.docker_runner import build_command_from_template
import mcps.tool_registry.server as tool_registry_mcp


def safe_template_scan(target: str, project_id: str, scope: dict, auto_approve: bool = False) -> dict:
    profile_name = "nuclei_safe"
    profile = tool_registry_mcp.get_command_profile(profile_name)
    command = build_command_from_template(profile["command_template"], project_id=project_id, target=target)
    gates = tool_helpers.enforce_tool_gates(
        "web_scan_agent", "nuclei.scan", project_id,
        {"domains": [], "ips": [], "urls": [target]}, scope,
        profile_name, "nuclei_safe", command, auto_approve=auto_approve,
    )
    if gates["status"] != "allowed":
        return gates
    result = tool_helpers.execute_profile(
        project_id, profile_name, target, "web_scan_agent", "nuclei_mcp", "safe_template_scan"
    )
    artifact = f"storage/artifacts/{project_id}/nuclei/{target}.jsonl"
    normalized = result_normalizer_mcp.normalize_nuclei_result(project_id, target, artifact)
    return {"execution": result, "normalized": normalized}


def severity_limited_scan(target: str, project_id: str, scope: dict, auto_approve: bool = False) -> dict:
    return safe_template_scan(target, project_id, scope, auto_approve=auto_approve)


def parse_results(project_id: str, target: str, artifact_path: str = "") -> dict:
    path = artifact_path or f"storage/artifacts/{project_id}/nuclei/{target}.jsonl"
    return result_normalizer_mcp.normalize_nuclei_result(project_id, target, path)


def register(mcp: FastMCP) -> None:
    @mcp.tool(name="nuclei_safe_template_scan")
    def safe_template_scan_tool(target: str, project_id: str, scope: dict) -> dict:
        return safe_template_scan(target, project_id, scope)

    @mcp.tool(name="nuclei_severity_limited_scan")
    def severity_limited_scan_tool(target: str, project_id: str, scope: dict) -> dict:
        return severity_limited_scan(target, project_id, scope)

    @mcp.tool(name="nuclei_parse_results")
    def parse_results_tool(project_id: str, target: str, artifact_path: str = "") -> dict:
        return parse_results(project_id, target, artifact_path)
