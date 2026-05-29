"""Tool Registry MCP — dynamic tool discovery and metadata."""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

import mcps.config.server as config_mcp


def _registry() -> dict[str, Any]:
    return config_mcp.load_config("tool_registry").get("data", {"tools": [], "command_profiles": {}})


def _save_registry(data: dict[str, Any]) -> None:
    config_mcp.save_config("tool_registry", data)


def register_tool(tool_entry: dict[str, Any]) -> dict[str, Any]:
    data = _registry()
    tools = data.setdefault("tools", [])
    tools = [t for t in tools if t.get("tool_name") != tool_entry.get("tool_name")]
    tools.append(tool_entry)
    data["tools"] = tools
    _save_registry(data)
    return {"status": "registered", "tool_name": tool_entry.get("tool_name")}


def list_tools(enabled_only: bool = True) -> dict[str, Any]:
    data = _registry()
    tools = data.get("tools", [])
    if enabled_only:
        tools = [t for t in tools if t.get("enabled", True)]
    return {"tools": tools, "count": len(tools)}


def get_tool_metadata(tool_name: str) -> dict[str, Any]:
    for tool in _registry().get("tools", []):
        if tool.get("tool_name") == tool_name:
            return tool
    return {"error": "not_found", "tool_name": tool_name}


def get_command_profile(profile_name: str) -> dict[str, Any]:
    profiles = _registry().get("command_profiles", {})
    profile = profiles.get(profile_name)
    if not profile:
        return {"error": "not_found", "profile_name": profile_name}
    return profile


def check_tool_available(tool_name: str) -> dict[str, Any]:
    meta = get_tool_metadata(tool_name)
    if "error" in meta:
        return {"available": False, "tool_name": tool_name}
    return {"available": meta.get("enabled", True), "tool_name": tool_name, "metadata": meta}


def disable_tool(tool_name: str) -> dict[str, Any]:
    data = _registry()
    for tool in data.get("tools", []):
        if tool.get("tool_name") == tool_name:
            tool["enabled"] = False
            _save_registry(data)
            return {"status": "disabled", "tool_name": tool_name}
    return {"status": "not_found", "tool_name": tool_name}


def enable_tool(tool_name: str) -> dict[str, Any]:
    data = _registry()
    for tool in data.get("tools", []):
        if tool.get("tool_name") == tool_name:
            tool["enabled"] = True
            _save_registry(data)
            return {"status": "enabled", "tool_name": tool_name}
    return {"status": "not_found", "tool_name": tool_name}


def register(mcp: FastMCP) -> None:
    @mcp.tool(name="tool_registry_register_tool")
    def register_tool_tool(tool_entry: dict) -> dict:
        return register_tool(tool_entry)

    @mcp.tool(name="tool_registry_list_tools")
    def list_tools_tool(enabled_only: bool = True) -> dict:
        return list_tools(enabled_only)

    @mcp.tool(name="tool_registry_get_tool_metadata")
    def get_tool_metadata_tool(tool_name: str) -> dict:
        return get_tool_metadata(tool_name)

    @mcp.tool(name="tool_registry_check_tool_available")
    def check_tool_available_tool(tool_name: str) -> dict:
        return check_tool_available(tool_name)

    @mcp.tool(name="tool_registry_disable_tool")
    def disable_tool_tool(tool_name: str) -> dict:
        return disable_tool(tool_name)

    @mcp.tool(name="tool_registry_enable_tool")
    def enable_tool_tool(tool_name: str) -> dict:
        return enable_tool(tool_name)
