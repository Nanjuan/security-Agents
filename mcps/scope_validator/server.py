"""Scope Validator MCP — hard gate before recon/scan execution."""

from __future__ import annotations

import ipaddress
from typing import Any
from urllib.parse import urlparse

from mcp.server.fastmcp import FastMCP

from mcps.shared.output import format_response


def _domain_allowed(domain: str, allowed_domains: list[str]) -> bool:
    domain = domain.lower().strip(".")
    for allowed in allowed_domains:
        allowed = allowed.lower().strip(".")
        if domain == allowed or domain.endswith(f".{allowed}"):
            return True
    return False


def _ip_allowed(ip_str: str, allowed_cidrs: list[str]) -> bool:
    try:
        ip = ipaddress.ip_address(ip_str)
    except ValueError:
        return False
    for cidr in allowed_cidrs:
        try:
            network = ipaddress.ip_network(cidr, strict=False)
            if ip in network:
                return True
        except ValueError:
            continue
    return False


def validate_domain(domain: str, scope: dict[str, Any]) -> dict[str, Any]:
    allowed = scope.get("allowed_domains", [])
    blacklisted = set(scope.get("blacklisted_ips", []))
    if domain in blacklisted:
        return {"status": "blocked", "target": domain, "reason": "Domain blacklisted"}
    if _domain_allowed(domain, allowed):
        return {"status": "allowed", "target": domain, "reason": "Domain in allowed_domains"}
    return {"status": "blocked", "target": domain, "reason": "Domain not in allowed_domains"}


def validate_ip(ip: str, scope: dict[str, Any]) -> dict[str, Any]:
    blacklisted = set(scope.get("blacklisted_ips", []))
    if ip in blacklisted:
        return {"status": "blocked", "target": ip, "reason": "IP blacklisted"}
    if _ip_allowed(ip, scope.get("allowed_cidrs", [])):
        return {"status": "allowed", "target": ip, "reason": "IP within allowed CIDR"}
    return {"status": "blocked", "target": ip, "reason": "IP not in allowed_cidrs"}


def validate_url(url: str, scope: dict[str, Any]) -> dict[str, Any]:
    blacklisted_urls = set(scope.get("blacklisted_urls", []))
    if url in blacklisted_urls:
        return {"status": "blocked", "target": url, "reason": "URL blacklisted"}
    parsed = urlparse(url)
    host = parsed.hostname or ""
    if not host:
        return {"status": "blocked", "target": url, "reason": "Invalid URL"}
    try:
        ipaddress.ip_address(host)
        return validate_ip(host, scope)
    except ValueError:
        return validate_domain(host, scope)


def check_blacklist(target: str, scope: dict[str, Any]) -> dict[str, Any]:
    blocked = target in scope.get("blacklisted_urls", []) or target in scope.get("blacklisted_ips", [])
    return {"target": target, "blocked": blocked}


def check_scope_rules(scope: dict[str, Any]) -> dict[str, Any]:
    required = ["allowed_domains", "allowed_cidrs"]
    missing = [k for k in required if k not in scope]
    return {"valid": len(missing) == 0, "missing_fields": missing}


def validate_target_list(
    project_id: str,
    targets: dict[str, list[str]],
    scope: dict[str, Any],
) -> dict[str, Any]:
    allowed_targets: dict[str, list[str]] = {"domains": [], "ips": [], "urls": []}
    blocked_targets: list[dict[str, str]] = []

    for domain in targets.get("domains", []):
        result = validate_domain(domain, scope)
        if result["status"] == "allowed":
            allowed_targets["domains"].append(domain)
        else:
            blocked_targets.append({"type": "domain", "value": domain, "reason": result["reason"]})

    for ip in targets.get("ips", []):
        result = validate_ip(ip, scope)
        if result["status"] == "allowed":
            allowed_targets["ips"].append(ip)
        else:
            blocked_targets.append({"type": "ip", "value": ip, "reason": result["reason"]})

    for url in targets.get("urls", []):
        result = validate_url(url, scope)
        if result["status"] == "allowed":
            allowed_targets["urls"].append(url)
        else:
            blocked_targets.append({"type": "url", "value": url, "reason": result["reason"]})

    if blocked_targets:
        return {
            "status": "denied",
            "project_id": project_id,
            "allowed_targets": allowed_targets,
            "blocked_targets": blocked_targets,
            "reason": "One or more targets are outside approved scope.",
        }

    return {
        "status": "allowed",
        "project_id": project_id,
        "allowed_targets": allowed_targets,
        "blocked_targets": [],
        "reason": "All targets are within approved scope.",
    }


def register(mcp: FastMCP) -> None:
    @mcp.tool(name="scope_validator_validate_domain")
    def validate_domain_tool(domain: str, scope: dict) -> dict:
        return validate_domain(domain, scope)

    @mcp.tool(name="scope_validator_validate_ip")
    def validate_ip_tool(ip: str, scope: dict) -> dict:
        return validate_ip(ip, scope)

    @mcp.tool(name="scope_validator_validate_url")
    def validate_url_tool(url: str, scope: dict) -> dict:
        return validate_url(url, scope)

    @mcp.tool(name="scope_validator_validate_target_list")
    def validate_target_list_tool(project_id: str, targets: dict, scope: dict) -> dict:
        result = validate_target_list(project_id, targets, scope)
        return format_response("scope_validator", "validate_target_list", result)

    @mcp.tool(name="scope_validator_check_blacklist")
    def check_blacklist_tool(target: str, scope: dict) -> dict:
        return check_blacklist(target, scope)

    @mcp.tool(name="scope_validator_check_scope_rules")
    def check_scope_rules_tool(scope: dict) -> dict:
        return check_scope_rules(scope)
