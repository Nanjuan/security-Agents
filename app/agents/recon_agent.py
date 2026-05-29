"""Recon agent — DNS and WHOIS reconnaissance phase."""

from __future__ import annotations

from typing import Any

from app.mcp_servers import recon_mcp


def run_recon_phase(
    project_id: str,
    targets: dict[str, list[str]],
    scope: dict[str, Any],
    auto_approve: bool = False,
) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for domain in targets.get("domains", []):
        for fn in (recon_mcp.domain_lookup, recon_mcp.whois_lookup):
            result = fn(domain, project_id, scope)
            results.append(result)
    for ip in targets.get("ips", []):
        results.append(recon_mcp.reverse_dns_lookup(ip, project_id, scope))
    return results
