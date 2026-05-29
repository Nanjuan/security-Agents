"""TestSSL MCP — TLS scanning via Docker."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

import mcps.result_normalizer.server as result_normalizer_mcp
import mcps.shared.tool_helpers as tool_helpers
from mcps.shared.docker_runner import build_command_from_template
import mcps.tool_registry.server as tool_registry_mcp


def _scan(target: str, project_id: str, scope: dict, profile_name: str, action: str, auto_approve: bool = False) -> dict:
    profile = tool_registry_mcp.get_command_profile(profile_name)
    command = build_command_from_template(profile["command_template"], project_id=project_id, target=target)
    gates = tool_helpers.enforce_tool_gates(
        "web_scan_agent", "testssl.scan", project_id,
        {"domains": [], "ips": [], "urls": [target]}, scope,
        profile_name, action, command, auto_approve=auto_approve,
    )
    if gates["status"] != "allowed":
        return gates
    result = tool_helpers.execute_profile(project_id, profile_name, target, "web_scan_agent", "testssl_mcp", action)
    suffix = "" if profile_name == "testssl_safe" else "-full"
    artifact = f"storage/artifacts/{project_id}/testssl/{target}{suffix}.json"
    normalized = result_normalizer_mcp.normalize_testssl_result(project_id, target, artifact)
    return {"execution": result, "normalized": normalized}


def safe_tls_scan(target: str, project_id: str, scope: dict) -> dict:
    return _scan(target, project_id, scope, "testssl_safe", "safe_tls_scan")


def full_tls_scan(target: str, project_id: str, scope: dict, auto_approve: bool = False) -> dict:
    return _scan(target, project_id, scope, "testssl_full", "testssl_full_scan", auto_approve=auto_approve)


def parse_results(project_id: str, target: str, artifact_path: str = "") -> dict:
    path = artifact_path or f"storage/artifacts/{project_id}/testssl/{target}.json"
    return result_normalizer_mcp.normalize_testssl_result(project_id, target, path)


def register(mcp: FastMCP) -> None:
    @mcp.tool(name="testssl_safe_tls_scan")
    def safe_tls_scan_tool(target: str, project_id: str, scope: dict) -> dict:
        return safe_tls_scan(target, project_id, scope)

    @mcp.tool(name="testssl_full_tls_scan")
    def full_tls_scan_tool(target: str, project_id: str, scope: dict) -> dict:
        return full_tls_scan(target, project_id, scope)

    @mcp.tool(name="testssl_parse_results")
    def parse_results_tool(project_id: str, target: str, artifact_path: str = "") -> dict:
        return parse_results(project_id, target, artifact_path)
