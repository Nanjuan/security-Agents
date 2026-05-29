"""Policy MCP — agent and tool permission enforcement."""

from __future__ import annotations

import fnmatch
from typing import Any

from mcp.server.fastmcp import FastMCP

import mcps.config.server as config_mcp


def load_policy() -> dict[str, Any]:
    result = config_mcp.load_config("policy")
    return result.get("data", {})


def _match_tool(pattern: str, tool: str) -> bool:
    return fnmatch.fnmatch(tool, pattern)


def check_agent_permission(agent_id: str, tool: str) -> dict[str, Any]:
    policy = load_policy()
    agents = policy.get("agents", {})
    if agent_id not in agents:
        return {"allowed": False, "reason": f"Unknown agent: {agent_id}"}

    agent_policy = agents[agent_id]
    blocked = agent_policy.get("blocked_tools", [])
    for pattern in blocked:
        if _match_tool(pattern, tool):
            return {"allowed": False, "reason": f"Tool blocked for agent: {tool}"}

    allowed = agent_policy.get("allowed_tools", [])
    if "*" in allowed:
        return {"allowed": True, "reason": "Wildcard allowed"}

    for pattern in allowed:
        if _match_tool(pattern, tool):
            return {"allowed": True, "reason": f"Matched pattern: {pattern}"}

    return {"allowed": False, "reason": f"Tool not in allowed list: {tool}"}


def check_tool_permission(agent_id: str, tool: str) -> dict[str, Any]:
    return check_agent_permission(agent_id, tool)


def check_action_policy(agent_id: str, action: str) -> dict[str, Any]:
    tool = f"action.{action}"
    return check_agent_permission(agent_id, tool)


def explain_denial(agent_id: str, tool: str) -> dict[str, Any]:
    result = check_agent_permission(agent_id, tool)
    if result["allowed"]:
        return {"denied": False, "message": "Action is permitted"}
    policy = load_policy()
    agent_policy = policy.get("agents", {}).get(agent_id, {})
    return {
        "denied": True,
        "agent_id": agent_id,
        "tool": tool,
        "reason": result["reason"],
        "allowed_tools": agent_policy.get("allowed_tools", []),
        "blocked_tools": agent_policy.get("blocked_tools", []),
    }


def register(mcp: FastMCP) -> None:
    @mcp.tool(name="policy_load_policy")
    def load_policy_tool() -> dict:
        return load_policy()

    @mcp.tool(name="policy_check_agent_permission")
    def check_agent_permission_tool(agent_id: str, tool: str) -> dict:
        return check_agent_permission(agent_id, tool)

    @mcp.tool(name="policy_check_tool_permission")
    def check_tool_permission_tool(agent_id: str, tool: str) -> dict:
        return check_tool_permission(agent_id, tool)

    @mcp.tool(name="policy_check_action_policy")
    def check_action_policy_tool(agent_id: str, action: str) -> dict:
        return check_action_policy(agent_id, action)

    @mcp.tool(name="policy_explain_denial")
    def explain_denial_tool(agent_id: str, tool: str) -> dict:
        return explain_denial(agent_id, tool)
