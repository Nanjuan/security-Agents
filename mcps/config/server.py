"""Config MCP — load and save project configuration."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

from mcps.shared.paths import CONFIG_ROOT
from mcps.shared.json_store import read_json, write_json

CONFIG_FILES = {
    "project": "project.config.json",
    "scope": "scope.config.json",
    "blacklist": "blacklist.config.json",
    "cost_limits": "cost-limits.config.json",
    "policy": "policy.config.json",
    "tool_registry": "tool-registry.config.json",
}


def _config_path(name: str) -> Path:
    filename = CONFIG_FILES.get(name, name)
    return CONFIG_ROOT / filename


def load_config(config_name: str = "project") -> dict[str, Any]:
    data = read_json(_config_path(config_name), default={})
    return {"config_name": config_name, "data": data}


def save_config(config_name: str, data: dict[str, Any]) -> dict[str, Any]:
    write_json(_config_path(config_name), data)
    return {"status": "saved", "config_name": config_name}


def get_blacklist() -> dict[str, Any]:
    return read_json(_config_path("blacklist"), default={})


def get_allowed_scope(project_id: str | None = None) -> dict[str, Any]:
    scope = read_json(_config_path("scope"), default={})
    if project_id:
        scope["project_id"] = project_id
    return scope


def get_cost_limits() -> dict[str, Any]:
    return read_json(_config_path("cost_limits"), default={})


def register(mcp: FastMCP) -> None:
    @mcp.tool(name="config_load_config")
    def load_config_tool(config_name: str = "project") -> dict:
        """Load a named configuration file."""
        return load_config(config_name)

    @mcp.tool(name="config_save_config")
    def save_config_tool(config_name: str, data: dict) -> dict:
        """Save configuration data to a named config file."""
        return save_config(config_name, data)

    @mcp.tool(name="config_get_blacklist")
    def get_blacklist_tool() -> dict:
        """Return global blacklist configuration."""
        return get_blacklist()

    @mcp.tool(name="config_get_allowed_scope")
    def get_allowed_scope_tool(project_id: str = "") -> dict:
        """Return allowed scope rules for a project."""
        return get_allowed_scope(project_id or None)

    @mcp.tool(name="config_get_cost_limits")
    def get_cost_limits_tool() -> dict:
        """Return cost and token budget limits."""
        return get_cost_limits()
