"""Tool registry tests."""

from app.mcp_servers import tool_registry_mcp


def test_list_tools():
    result = tool_registry_mcp.list_tools()
    assert result["count"] >= 1
    names = [t["tool_name"] for t in result["tools"]]
    assert "nmap.scan" in names


def test_get_tool_metadata():
    meta = tool_registry_mcp.get_tool_metadata("nmap.scan")
    assert meta["server"] == "nmap_mcp"
    assert meta["requires_scope_validation"] is True


def test_check_tool_available():
    result = tool_registry_mcp.check_tool_available("nmap.scan")
    assert result["available"] is True


def test_disable_enable_tool():
    tool_registry_mcp.disable_tool("nmap.scan")
    assert tool_registry_mcp.check_tool_available("nmap.scan")["available"] is False
    tool_registry_mcp.enable_tool("nmap.scan")
    assert tool_registry_mcp.check_tool_available("nmap.scan")["available"] is True


def test_get_command_profile():
    profile = tool_registry_mcp.get_command_profile("nmap_safe_service_detection")
    assert "nmap" in profile["command_template"]
    assert profile["requires_scope_validation"] is True
