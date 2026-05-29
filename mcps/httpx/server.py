"""Httpx MCP — HTTP probing via Docker."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

import mcps.result_normalizer.server as result_normalizer_mcp
import mcps.shared.tool_helpers as tool_helpers
from mcps.shared.docker_runner import build_command_from_template
import mcps.tool_registry.server as tool_registry_mcp


def _probe(target: str, project_id: str, scope: dict, tool_name: str) -> dict:
    profile_name = "httpx_probe"
    profile = tool_registry_mcp.get_command_profile(profile_name)
    command = build_command_from_template(profile["command_template"], project_id=project_id, target=target)
    gates = tool_helpers.enforce_tool_gates(
        "web_scan_agent", "httpx.probe", project_id,
        {"domains": [], "ips": [], "urls": [target]}, scope,
        profile_name, tool_name, command,
    )
    if gates["status"] != "allowed":
        return gates
    result = tool_helpers.execute_profile(project_id, profile_name, target, "web_scan_agent", "httpx_mcp", tool_name)
    artifact = f"storage/artifacts/{project_id}/httpx/{target}.json"
    normalized = result_normalizer_mcp.normalize_httpx_result(project_id, target, artifact)
    return {"execution": result, "normalized": normalized}


def probe_hosts(target: str, project_id: str, scope: dict) -> dict:
    return _probe(target, project_id, scope, "probe_hosts")


def title_status_probe(target: str, project_id: str, scope: dict) -> dict:
    return _probe(target, project_id, scope, "title_status_probe")


def tech_detect(target: str, project_id: str, scope: dict) -> dict:
    return _probe(target, project_id, scope, "tech_detect")


def parse_results(project_id: str, target: str, artifact_path: str = "") -> dict:
    path = artifact_path or f"storage/artifacts/{project_id}/httpx/{target}.json"
    return result_normalizer_mcp.normalize_httpx_result(project_id, target, path)


def register(mcp: FastMCP) -> None:
    @mcp.tool(name="httpx_probe_hosts")
    def probe_hosts_tool(target: str, project_id: str, scope: dict) -> dict:
        return probe_hosts(target, project_id, scope)

    @mcp.tool(name="httpx_title_status_probe")
    def title_status_probe_tool(target: str, project_id: str, scope: dict) -> dict:
        return title_status_probe(target, project_id, scope)

    @mcp.tool(name="httpx_tech_detect")
    def tech_detect_tool(target: str, project_id: str, scope: dict) -> dict:
        return tech_detect(target, project_id, scope)

    @mcp.tool(name="httpx_parse_results")
    def parse_results_tool(project_id: str, target: str, artifact_path: str = "") -> dict:
        return parse_results(project_id, target, artifact_path)
