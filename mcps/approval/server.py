"""Approval MCP — manual approval gate for risky actions."""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from mcps.shared.paths import approvals_path
from mcps.shared.json_store import read_json, write_json
from mcps.shared.time import new_id, utc_now_iso

RISKY_ACTIONS = {
    "nmap_aggressive_scan",
    "nmap_all_ports",
    "nuclei_templates_high_severity",
    "nikto_scan",
    "testssl_full_scan",
    "httpx_probing_large_target_list",
    "nmap_aggressive",
    "testssl_full",
    "nikto_safe",
    "nuclei_safe",
}


def _load_approvals(project_id: str) -> dict[str, Any]:
    return read_json(approvals_path(project_id), default={"approvals": []})


def _save_approvals(project_id: str, data: dict[str, Any]) -> None:
    write_json(approvals_path(project_id), data)


def request_approval(
    project_id: str,
    requested_by: str,
    action: str,
    risk_level: str,
    reason: str,
    targets: list[str],
    proposed_command: str,
) -> dict[str, Any]:
    approval_id = new_id("approval")
    record = {
        "approval_id": approval_id,
        "project_id": project_id,
        "requested_by": requested_by,
        "action": action,
        "risk_level": risk_level,
        "reason": reason,
        "targets": targets,
        "proposed_command": proposed_command,
        "status": "pending",
        "message": "Manual approval is required before this action can run.",
        "created_at": utc_now_iso(),
    }
    store = _load_approvals(project_id)
    store.setdefault("approvals", []).append(record)
    _save_approvals(project_id, store)
    return {
        "approval_id": approval_id,
        "status": "pending",
        "message": record["message"],
    }


def get_approval_status(approval_id: str, project_id: str) -> dict[str, Any]:
    store = _load_approvals(project_id)
    for item in store.get("approvals", []):
        if item["approval_id"] == approval_id:
            return item
    return {"approval_id": approval_id, "status": "not_found"}


def record_approval_decision(
    approval_id: str,
    project_id: str,
    decision: str,
    decided_by: str = "human_reviewer",
) -> dict[str, Any]:
    store = _load_approvals(project_id)
    for item in store.get("approvals", []):
        if item["approval_id"] == approval_id:
            item["status"] = decision
            item["decided_at"] = utc_now_iso()
            item["decided_by"] = decided_by
            _save_approvals(project_id, store)
            return item
    return {"approval_id": approval_id, "status": "not_found"}


def list_pending_approvals(project_id: str) -> dict[str, Any]:
    store = _load_approvals(project_id)
    pending = [a for a in store.get("approvals", []) if a.get("status") == "pending"]
    return {"project_id": project_id, "pending": pending}


def requires_approval(action: str, profile: dict[str, Any] | None = None) -> bool:
    if profile and profile.get("requires_approval"):
        return True
    return action in RISKY_ACTIONS


def is_approved(approval_id: str, project_id: str) -> bool:
    status = get_approval_status(approval_id, project_id)
    return status.get("status") == "approved"


def register(mcp: FastMCP) -> None:
    @mcp.tool(name="approval_request_approval")
    def request_approval_tool(
        project_id: str,
        requested_by: str,
        action: str,
        risk_level: str,
        reason: str,
        targets: list,
        proposed_command: str,
    ) -> dict:
        return request_approval(
            project_id, requested_by, action, risk_level, reason, targets, proposed_command
        )

    @mcp.tool(name="approval_get_approval_status")
    def get_approval_status_tool(approval_id: str, project_id: str) -> dict:
        return get_approval_status(approval_id, project_id)

    @mcp.tool(name="approval_record_approval_decision")
    def record_approval_decision_tool(
        approval_id: str, project_id: str, decision: str, decided_by: str = "human_reviewer"
    ) -> dict:
        return record_approval_decision(approval_id, project_id, decision, decided_by)

    @mcp.tool(name="approval_list_pending_approvals")
    def list_pending_approvals_tool(project_id: str) -> dict:
        return list_pending_approvals(project_id)
