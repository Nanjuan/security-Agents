"""Web scan agent — httpx, testssl, nikto, nuclei phase."""

from __future__ import annotations

from typing import Any

from app.mcp_servers import httpx_mcp, testssl_mcp


def run_web_scan_phase(
    project_id: str,
    targets: dict[str, list[str]],
    scope: dict[str, Any],
    auto_approve: bool = False,
) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for url in targets.get("urls", []):
        results.append(httpx_mcp.probe_hosts(url, project_id, scope))
        results.append(testssl_mcp.safe_tls_scan(url, project_id, scope))
    return results
