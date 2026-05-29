"""Nmap agent — network scanning phase."""

from __future__ import annotations

from typing import Any

from app.mcp_servers import nmap_mcp


def run_nmap_phase(
    project_id: str,
    targets: dict[str, list[str]],
    scope: dict[str, Any],
    auto_approve: bool = False,
) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for ip in targets.get("ips", []):
        result = nmap_mcp.safe_scan(ip, project_id, scope)
        results.append(result)
    return results
