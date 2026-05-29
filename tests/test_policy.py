"""Policy MCP tests."""

from app.mcp_servers import policy_mcp


def test_orchestrator_wildcard_allowed():
    result = policy_mcp.check_agent_permission("orchestrator_agent", "any_tool")
    assert result["allowed"] is True


def test_planning_agent_blocked_vm_executor():
    result = policy_mcp.check_agent_permission("planning_agent", "vm_executor_mcp.run_command")
    assert result["allowed"] is False


def test_recon_agent_allowed_recon_tools():
    result = policy_mcp.check_agent_permission("recon_agent", "recon_mcp.domain_lookup")
    assert result["allowed"] is True


def test_nmap_agent_blocked_secrets():
    result = policy_mcp.check_agent_permission("nmap_agent", "secrets_mcp.read_secret")
    assert result["allowed"] is False


def test_explain_denial():
    result = policy_mcp.explain_denial("planning_agent", "vm_executor_mcp.run_command")
    assert result["denied"] is True
    assert "reason" in result
