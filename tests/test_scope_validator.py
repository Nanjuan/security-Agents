"""Scope validator tests."""

import pytest

from app.mcp_servers import scope_validator_mcp

SCOPE = {
    "allowed_domains": ["example.com"],
    "allowed_cidrs": ["192.168.1.0/24"],
    "blacklisted_urls": ["https://admin.example.com"],
    "blacklisted_ips": ["192.168.1.1"],
}


def test_validate_domain_allowed():
    result = scope_validator_mcp.validate_domain("example.com", SCOPE)
    assert result["status"] == "allowed"


def test_validate_domain_blocked():
    result = scope_validator_mcp.validate_domain("evil.com", SCOPE)
    assert result["status"] == "blocked"


def test_validate_ip_allowed():
    result = scope_validator_mcp.validate_ip("192.168.1.10", SCOPE)
    assert result["status"] == "allowed"


def test_validate_ip_blacklisted():
    result = scope_validator_mcp.validate_ip("192.168.1.1", SCOPE)
    assert result["status"] == "blocked"


def test_validate_ip_out_of_cidr():
    result = scope_validator_mcp.validate_ip("10.0.0.1", SCOPE)
    assert result["status"] == "blocked"


def test_validate_url_blacklisted():
    result = scope_validator_mcp.validate_url("https://admin.example.com", SCOPE)
    assert result["status"] == "blocked"


def test_validate_target_list_all_allowed():
    targets = {
        "domains": ["example.com"],
        "ips": ["192.168.1.10"],
        "urls": ["https://example.com"],
    }
    result = scope_validator_mcp.validate_target_list("tech_org", targets, SCOPE)
    assert result["status"] == "allowed"
    assert result["blocked_targets"] == []


def test_validate_target_list_denied():
    targets = {
        "domains": ["evil.com"],
        "ips": [],
        "urls": [],
    }
    result = scope_validator_mcp.validate_target_list("tech_org", targets, SCOPE)
    assert result["status"] == "denied"
    assert len(result["blocked_targets"]) == 1
