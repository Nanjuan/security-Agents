"""Recon MCP — DNS and WHOIS reconnaissance via Docker."""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

import mcps.result_normalizer.server as result_normalizer_mcp
import mcps.shared.tool_helpers as tool_helpers


def domain_lookup(domain: str, project_id: str, scope: dict, agent_id: str = "recon_agent") -> dict:
    gates = tool_helpers.enforce_tool_gates(
        agent_id, "recon.dns", project_id,
        {"domains": [domain], "ips": [], "urls": []}, scope,
        "dig_lookup", "domain_lookup", f"dig +short {domain}",
    )
    if gates["status"] != "allowed":
        return gates
    result = tool_helpers.execute_profile(project_id, "dig_lookup", domain, agent_id, "recon_mcp", "domain_lookup")
    normalized = result_normalizer_mcp.normalize_recon_result(
        project_id, domain, result["execution"].get("stdout", ""), "dig"
    )
    return {"execution": result, "normalized": normalized}


def subdomain_discovery(domain: str, project_id: str, scope: dict, agent_id: str = "recon_agent") -> dict:
    return domain_lookup(domain, project_id, scope, agent_id)


def reverse_dns_lookup(ip: str, project_id: str, scope: dict, agent_id: str = "recon_agent") -> dict:
    gates = tool_helpers.enforce_tool_gates(
        agent_id, "recon.dns", project_id,
        {"domains": [], "ips": [ip], "urls": []}, scope,
        "nslookup_lookup", "reverse_dns_lookup", f"nslookup {ip}",
    )
    if gates["status"] != "allowed":
        return gates
    result = tool_helpers.execute_profile(project_id, "nslookup_lookup", ip, agent_id, "recon_mcp", "reverse_dns_lookup")
    normalized = result_normalizer_mcp.normalize_recon_result(
        project_id, ip, result["execution"].get("stdout", ""), "nslookup"
    )
    return {"execution": result, "normalized": normalized}


def dns_records(domain: str, project_id: str, scope: dict, agent_id: str = "recon_agent") -> dict:
    return domain_lookup(domain, project_id, scope, agent_id)


def whois_lookup(domain: str, project_id: str, scope: dict, agent_id: str = "recon_agent") -> dict:
    gates = tool_helpers.enforce_tool_gates(
        agent_id, "recon.whois", project_id,
        {"domains": [domain], "ips": [], "urls": []}, scope,
        "whois_lookup", "whois_lookup", f"whois {domain}",
    )
    if gates["status"] != "allowed":
        return gates
    result = tool_helpers.execute_profile(project_id, "whois_lookup", domain, agent_id, "recon_mcp", "whois_lookup")
    normalized = result_normalizer_mcp.normalize_recon_result(
        project_id, domain, result["execution"].get("stdout", ""), "whois"
    )
    return {"execution": result, "normalized": normalized}


def register(mcp: FastMCP) -> None:
    @mcp.tool(name="recon_domain_lookup")
    def domain_lookup_tool(domain: str, project_id: str, scope: dict) -> dict:
        return domain_lookup(domain, project_id, scope)

    @mcp.tool(name="recon_subdomain_discovery")
    def subdomain_discovery_tool(domain: str, project_id: str, scope: dict) -> dict:
        return subdomain_discovery(domain, project_id, scope)

    @mcp.tool(name="recon_reverse_dns_lookup")
    def reverse_dns_lookup_tool(ip: str, project_id: str, scope: dict) -> dict:
        return reverse_dns_lookup(ip, project_id, scope)

    @mcp.tool(name="recon_dns_records")
    def dns_records_tool(domain: str, project_id: str, scope: dict) -> dict:
        return dns_records(domain, project_id, scope)

    @mcp.tool(name="recon_whois_lookup")
    def whois_lookup_tool(domain: str, project_id: str, scope: dict) -> dict:
        return whois_lookup(domain, project_id, scope)
