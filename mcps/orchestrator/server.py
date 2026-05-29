"""Orchestrator MCP — workflow coordination tools."""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from app import orchestrator as orch
from app.workflow_state import stop_workflow


def register(mcp: FastMCP) -> None:
    @mcp.tool(name="orchestrator_create_project")
    def create_project_tool(project_request: dict) -> dict:
        """Create a project from a project request payload."""
        import mcps.project.server as project_mcp

        project_id = project_request.get("project_id") or project_request.get("project", {}).get("name", "tech_org")
        return project_mcp.create_project(project_id, project_request)

    @mcp.tool(name="orchestrator_start_workflow")
    def start_workflow_tool(project_request: dict, auto_approve: bool = False) -> dict:
        """Start the full recon/scan workflow for a project."""
        return orch.run_workflow(project_request, auto_approve=auto_approve)

    @mcp.tool(name="orchestrator_run_phase")
    def run_phase_tool(project_id: str, phase: str, context: dict | None = None) -> dict:
        return orch.run_phase(project_id, phase, context)

    @mcp.tool(name="orchestrator_dispatch_agent_task")
    def dispatch_agent_task_tool(project_id: str, agent_id: str, task: str, payload: dict) -> dict:
        return orch.dispatch_agent_task(project_id, agent_id, task, payload)

    @mcp.tool(name="orchestrator_get_workflow_status")
    def get_workflow_status_tool(project_id: str) -> dict:
        return orch.get_workflow_status(project_id)

    @mcp.tool(name="orchestrator_stop_workflow")
    def stop_workflow_tool(project_id: str) -> dict:
        return stop_workflow(project_id)
