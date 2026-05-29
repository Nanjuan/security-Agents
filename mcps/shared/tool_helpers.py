"""Shared helpers for security tool MCP servers."""

from __future__ import annotations

from typing import Any

import mcps.approval.server as approval_mcp
import mcps.policy.server as policy_mcp
import mcps.result_normalizer.server as result_normalizer_mcp
import mcps.run_history.server as run_history_mcp
import mcps.scope_validator.server as scope_validator_mcp
import mcps.tool_registry.server as tool_registry_mcp
import mcps.vm_executor.server as vm_executor_mcp
from mcps.shared.docker_runner import build_command_from_template


def enforce_tool_gates(
    agent_id: str,
    tool_name: str,
    project_id: str,
    targets: dict[str, list[str]],
    scope: dict[str, Any],
    profile_name: str,
    action: str,
    proposed_command: str,
    auto_approve: bool = False,
) -> dict[str, Any]:
    """Run scope, policy, and approval gates before tool execution."""
    scope_result = scope_validator_mcp.validate_target_list(project_id, targets, scope)
    if scope_result["status"] != "allowed":
        run_history_mcp.record_error(project_id, agent_id, "Scope validation failed", scope_result)
        return {"status": "denied", "gate": "scope", "details": scope_result}

    policy_tool = f"{tool_name.split('.')[0]}_mcp.*"
    policy_result = policy_mcp.check_tool_permission(agent_id, policy_tool)
    if not policy_result["allowed"]:
        policy_result = policy_mcp.check_tool_permission(agent_id, tool_name)
    if not policy_result["allowed"]:
        run_history_mcp.record_error(project_id, agent_id, "Policy denied", policy_result)
        return {"status": "denied", "gate": "policy", "details": policy_result}

    profile = tool_registry_mcp.get_command_profile(profile_name)
    if profile.get("requires_approval") or approval_mcp.requires_approval(action, profile):
        approval = approval_mcp.request_approval(
            project_id=project_id,
            requested_by=agent_id,
            action=action,
            risk_level=profile.get("risk_level", "medium"),
            reason=f"Action {action} requires manual approval.",
            targets=[t for vals in targets.values() for t in vals],
            proposed_command=proposed_command,
        )
        if auto_approve:
            approval_mcp.record_approval_decision(
                approval["approval_id"], project_id, "approved", "auto_test"
            )
            approval["status"] = "approved"
        elif approval["status"] != "approved":
            run_history_mcp.record_event(
                project_id, agent_id, "approval_pending", "approval_mcp", action, "pending"
            )
            return {"status": "pending_approval", "gate": "approval", "details": approval}

    return {"status": "allowed", "profile": profile}


def execute_profile(
    project_id: str,
    profile_name: str,
    target: str,
    agent_id: str,
    mcp_server: str,
    tool: str,
) -> dict[str, Any]:
    profile = tool_registry_mcp.get_command_profile(profile_name)
    command = build_command_from_template(
        profile["command_template"],
        project_id=project_id,
        target=target,
    )
    result = vm_executor_mcp.run_container_command(command)
    run_history_mcp.record_tool_call(
        project_id, agent_id, mcp_server, tool, {"target": target}, result
    )
    return {"command": command, "execution": result, "profile": profile_name}


def artifact_path(project_id: str, tool: str, target: str, suffix: str = "") -> str:
    safe_target = target.replace("/", "_").replace(":", "_")
    name = f"{safe_target}{suffix}"
    return f"storage/artifacts/{project_id}/{tool}/{name}"
