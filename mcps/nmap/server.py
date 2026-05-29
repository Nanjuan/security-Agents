"""Nmap MCP — network scanning via Docker."""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from mcps.shared.output import format_response

import mcps.result_normalizer.server as result_normalizer_mcp
import mcps.shared.tool_helpers as tool_helpers


def _scan(
    target: str,
    project_id: str,
    scope: dict,
    profile_name: str,
    action: str,
    agent_id: str = "nmap_agent",
    auto_approve: bool = False,
) -> dict[str, Any]:
    from mcps.shared.docker_runner import build_command_from_template
    import mcps.tool_registry.server as tool_registry_mcp

    profile = tool_registry_mcp.get_command_profile(profile_name)
    command = build_command_from_template(profile["command_template"], project_id=project_id, target=target)
    gates = tool_helpers.enforce_tool_gates(
        agent_id, "nmap.scan", project_id,
        {"domains": [], "ips": [target], "urls": []}, scope,
        profile_name, action, command, auto_approve=auto_approve,
    )
    if gates["status"] != "allowed":
        return gates
    result = tool_helpers.execute_profile(project_id, profile_name, target, agent_id, "nmap_mcp", action)
    artifact = f"storage/artifacts/{project_id}/nmap/{target}.xml"
    normalized = result_normalizer_mcp.normalize_nmap_result(project_id, target, artifact)
    return {"execution": result, "normalized": normalized}


def safe_scan(target: str, project_id: str, scope: dict) -> dict:
    return _scan(target, project_id, scope, "nmap_safe_service_detection", "safe_scan")


def service_detection(target: str, project_id: str, scope: dict) -> dict:
    return _scan(target, project_id, scope, "nmap_safe_service_detection", "service_detection")


def top_ports_scan(target: str, project_id: str, scope: dict) -> dict:
    return _scan(target, project_id, scope, "nmap_safe_service_detection", "top_ports_scan")


def all_ports_scan(target: str, project_id: str, scope: dict, auto_approve: bool = False) -> dict:
    return _scan(target, project_id, scope, "nmap_aggressive", "nmap_all_ports", auto_approve=auto_approve)


def parse_results(project_id: str, target: str, artifact_path: str = "") -> dict:
    path = artifact_path or f"storage/artifacts/{project_id}/nmap/{target}.xml"
    return result_normalizer_mcp.normalize_nmap_result(project_id, target, path)


def register(mcp: FastMCP) -> None:
    @mcp.tool(name="nmap_safe_scan")
    def safe_scan_tool(target: str, project_id: str, scope: dict) -> dict:
        result = safe_scan(target, project_id, scope)
        return format_response("nmap", "safe_scan", result)

    @mcp.tool(name="nmap_service_detection")
    def service_detection_tool(target: str, project_id: str, scope: dict) -> dict:
        return service_detection(target, project_id, scope)

    @mcp.tool(name="nmap_top_ports_scan")
    def top_ports_scan_tool(target: str, project_id: str, scope: dict) -> dict:
        return top_ports_scan(target, project_id, scope)

    @mcp.tool(name="nmap_all_ports_scan")
    def all_ports_scan_tool(target: str, project_id: str, scope: dict) -> dict:
        return all_ports_scan(target, project_id, scope)

    @mcp.tool(name="nmap_parse_results")
    def parse_results_tool(project_id: str, target: str, artifact_path: str = "") -> dict:
        return parse_results(project_id, target, artifact_path)
