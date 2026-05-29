"""Workflow state tracking for orchestrator MCP tools."""

from __future__ import annotations

from typing import Any

_workflows: dict[str, dict[str, Any]] = {}


def get_workflow(project_id: str) -> dict[str, Any]:
    return _workflows.get(project_id, {"project_id": project_id, "status": "not_started"})


def set_workflow(project_id: str, state: dict[str, Any]) -> None:
    _workflows[project_id] = state


def stop_workflow(project_id: str) -> dict[str, Any]:
    state = get_workflow(project_id)
    state["status"] = "stopped"
    set_workflow(project_id, state)
    return state
