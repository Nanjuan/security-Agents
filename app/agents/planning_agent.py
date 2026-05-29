"""Planning agent — builds execution plan from registry and constraints."""

from __future__ import annotations

from typing import Any


def build_plan(
    targets: dict[str, list[str]],
    registry_tools: list[dict[str, Any]],
    allowed_tool_names: set[str],
) -> list[dict[str, Any]]:
    plan: list[dict[str, Any]] = []

    for domain in targets.get("domains", []):
        plan.append({"phase": "recon", "tool": "recon.dns", "target": domain, "agent": "recon_agent"})
        plan.append({"phase": "recon", "tool": "recon.whois", "target": domain, "agent": "recon_agent"})

    if "nmap" in allowed_tool_names:
        for ip in targets.get("ips", []):
            plan.append({"phase": "scanning", "tool": "nmap.scan", "target": ip, "agent": "nmap_agent", "profile": "safe"})

    if "httpx" in allowed_tool_names:
        for url in targets.get("urls", []):
            plan.append({"phase": "scanning", "tool": "httpx.probe", "target": url, "agent": "web_scan_agent"})

    if "testssl" in allowed_tool_names:
        for url in targets.get("urls", []):
            plan.append({"phase": "scanning", "tool": "testssl.scan", "target": url, "agent": "web_scan_agent"})

    if "nuclei" in allowed_tool_names:
        for url in targets.get("urls", []):
            plan.append({"phase": "scanning", "tool": "nuclei.scan", "target": url, "agent": "web_scan_agent"})

    _ = registry_tools  # used for future dynamic discovery
    return plan
