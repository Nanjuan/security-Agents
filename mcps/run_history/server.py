"""Run History MCP — append-only audit log."""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from mcps.shared.paths import project_history_path, reports_dir
from mcps.shared.hashing import sha256_data
from mcps.shared.json_store import append_jsonl, read_jsonl, write_json
from mcps.shared.time import new_id, utc_now_iso


def record_event(
    project_id: str,
    actor: str,
    action: str,
    mcp_server: str = "",
    tool: str = "",
    status: str = "success",
    cost: dict[str, Any] | None = None,
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    event = {
        "event_id": new_id("event"),
        "project_id": project_id,
        "timestamp": utc_now_iso(),
        "actor": actor,
        "action": action,
        "mcp_server": mcp_server,
        "tool": tool,
        "status": status,
        "cost": cost or {"tokens_used": 0, "estimated_usd": 0.0},
        "metadata": metadata or {},
    }
    append_jsonl(project_history_path(project_id), event)
    return event


def record_tool_call(
    project_id: str,
    actor: str,
    mcp_server: str,
    tool: str,
    tool_input: Any,
    tool_output: Any,
    status: str = "success",
    cost: dict[str, Any] | None = None,
) -> dict[str, Any]:
    event = {
        "event_id": new_id("event"),
        "project_id": project_id,
        "timestamp": utc_now_iso(),
        "actor": actor,
        "action": "called_tool",
        "mcp_server": mcp_server,
        "tool": tool,
        "input_hash": sha256_data(tool_input),
        "output_hash": sha256_data(tool_output),
        "status": status,
        "cost": cost or {"tokens_used": 0, "estimated_usd": 0.0},
    }
    append_jsonl(project_history_path(project_id), event)
    return event


def record_approval(project_id: str, approval_id: str, status: str, actor: str) -> dict[str, Any]:
    return record_event(
        project_id=project_id,
        actor=actor,
        action="approval_decision",
        mcp_server="approval_mcp",
        tool=approval_id,
        status=status,
        metadata={"approval_id": approval_id},
    )


def record_error(project_id: str, actor: str, error: str, context: dict | None = None) -> dict[str, Any]:
    return record_event(
        project_id=project_id,
        actor=actor,
        action="error",
        status="error",
        metadata={"error": error, "context": context or {}},
    )


def get_project_history(project_id: str) -> dict[str, Any]:
    events = read_jsonl(project_history_path(project_id))
    return {"project_id": project_id, "events": events, "count": len(events)}


def get_cumulative_cost(project_id: str) -> dict[str, float]:
    events = read_jsonl(project_history_path(project_id))
    total_usd = 0.0
    total_tokens = 0
    for event in events:
        cost = event.get("cost", {})
        total_usd += float(cost.get("estimated_usd", 0.0))
        total_tokens += int(cost.get("tokens_used", 0))
    return {"estimated_usd": total_usd, "tokens_used": total_tokens}


def export_history(project_id: str, format: str = "json") -> dict[str, Any]:
    history = get_project_history(project_id)
    if format == "json":
        out_path = reports_dir(project_id) / "history_export.json"
        write_json(out_path, history)
        return {"status": "exported", "path": str(out_path), "format": format}
    return {"status": "unsupported_format", "format": format}


def register(mcp: FastMCP) -> None:
    @mcp.tool(name="run_history_record_event")
    def record_event_tool(
        project_id: str,
        actor: str,
        action: str,
        mcp_server: str = "",
        tool: str = "",
        status: str = "success",
    ) -> dict:
        return record_event(project_id, actor, action, mcp_server, tool, status)

    @mcp.tool(name="run_history_record_tool_call")
    def record_tool_call_tool(
        project_id: str,
        actor: str,
        mcp_server: str,
        tool: str,
        tool_input: dict,
        tool_output: dict,
        status: str = "success",
    ) -> dict:
        return record_tool_call(project_id, actor, mcp_server, tool, tool_input, tool_output, status)

    @mcp.tool(name="run_history_record_approval")
    def record_approval_tool(project_id: str, approval_id: str, status: str, actor: str) -> dict:
        return record_approval(project_id, approval_id, status, actor)

    @mcp.tool(name="run_history_record_error")
    def record_error_tool(project_id: str, actor: str, error: str) -> dict:
        return record_error(project_id, actor, error)

    @mcp.tool(name="run_history_get_project_history")
    def get_project_history_tool(project_id: str) -> dict:
        return get_project_history(project_id)

    @mcp.tool(name="run_history_export_history")
    def export_history_tool(project_id: str, format: str = "json") -> dict:
        return export_history(project_id, format)
